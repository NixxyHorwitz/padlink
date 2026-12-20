"""Pad Link server: serves the web UI and turns phone input into a virtual Xbox 360
controller on this PC. Phone and PC talk directly over the LAN.

HTTP runs on --port, HTTPS (self-signed) on --port + 1. HTTPS is only needed for phone
motion sensors (gyro), which browsers hide from plain-HTTP pages.

The desktop window (gui.py) is the normal way to run it. This file also works on its own
as a console server:

    python server/main.py [--port 8080] [--no-auth] [--sim] [--no-browser] [-v]
"""

import argparse
import asyncio
import io
import json
import logging
import os
import secrets
import socket
import ssl
import sys
import threading
import time
import webbrowser
from pathlib import Path

from aiohttp import WSMsgType, web

sys.path.insert(0, str(Path(__file__).parent))
import controller as ctl  # noqa: E402
import paths  # noqa: E402
import protocol as proto  # noqa: E402

MAX_SLOTS = 4
FAILSAFE_SEC = 0.5
DEFAULT_PORT = 8080

log = logging.getLogger("gamepad")


# ---------------------------------------------------------------- helpers
def lan_ip() -> str:
    # PADLINK_IP picks the address by hand (PCs with VPN / virtual network adapters)
    forced = os.environ.get("PADLINK_IP", "").strip()
    if forced:
        return forced
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))  # no packet is sent
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


def new_token() -> str:
    tok = "".join(secrets.choice("ABCDEFGHJKLMNPQRSTUVWXYZ23456789") for _ in range(6))
    paths.TOKEN_FILE.write_text(tok)
    return tok


def load_token() -> str:
    if paths.TOKEN_FILE.exists():
        tok = paths.TOKEN_FILE.read_text().strip()
        if tok:
            return tok
    return new_token()


def port_free(port: int) -> bool:
    probe = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        probe.bind(("0.0.0.0", port))
        return True
    except OSError:
        return False
    finally:
        probe.close()


def tls_context(ip: str):
    """Self-signed certificate for this PC's LAN IP (regenerated when the IP changes)."""
    tls_dir = paths.TLS_DIR
    cert_f, key_f, ip_f = tls_dir / "cert.pem", tls_dir / "key.pem", tls_dir / "ip.txt"
    fresh = cert_f.exists() and key_f.exists() and ip_f.exists() and ip_f.read_text().strip() == ip
    if fresh:   # common case: no need to load the (large) cryptography package at all
        ctx = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
        ctx.load_cert_chain(cert_f, key_f)
        return ctx
    try:
        import datetime
        import ipaddress

        from cryptography import x509
        from cryptography.hazmat.primitives import hashes, serialization
        from cryptography.hazmat.primitives.asymmetric import ec
        from cryptography.x509.oid import NameOID
    except ImportError:
        return None
    if not fresh:
        key = ec.generate_private_key(ec.SECP256R1())
        name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "Pad Link")])
        now = datetime.datetime.now(datetime.timezone.utc)
        alt = [x509.DNSName("localhost"), x509.IPAddress(ipaddress.ip_address("127.0.0.1"))]
        try:
            alt.append(x509.IPAddress(ipaddress.ip_address(ip)))
        except ValueError:
            pass
        cert = (
            x509.CertificateBuilder()
            .subject_name(name)
            .issuer_name(name)
            .public_key(key.public_key())
            .serial_number(x509.random_serial_number())
            .not_valid_before(now - datetime.timedelta(days=1))
            .not_valid_after(now + datetime.timedelta(days=825))
            .add_extension(x509.SubjectAlternativeName(alt), critical=False)
            .add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
            .sign(key, hashes.SHA256())
        )
        tls_dir.mkdir(parents=True, exist_ok=True)
        key_f.write_bytes(key.private_bytes(
            serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
        cert_f.write_bytes(cert.public_bytes(serialization.Encoding.PEM))
        ip_f.write_text(ip)
    ctx = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
    ctx.load_cert_chain(cert_f, key_f)
    return ctx


def qr_ascii(data: str) -> str:
    try:
        import qrcode

        qr = qrcode.QRCode(border=1)
        qr.add_data(data)
        buf = io.StringIO()
        qr.print_ascii(out=buf, invert=True)
        return buf.getvalue()
    except Exception:
        return ""


def qr_svg(data: str) -> str:
    try:
        import qrcode
        import qrcode.image.svg

        img = qrcode.make(data, image_factory=qrcode.image.svg.SvgPathImage, border=2)
        buf = io.BytesIO()
        img.save(buf)
        return buf.getvalue().decode()
    except Exception:
        return ""


# ---------------------------------------------------------------- sessions
class Session:
    def __init__(self, slot, ws, pad, peer):
        self.slot = slot
        self.ws = ws
        self.pad = pad
        self.peer = peer
        self.last_seq = None
        self.last_seen = time.monotonic()
        self.neutral = True
        self.packets = 0


class Hub:
    def __init__(self, token, force_sim):
        self.token = token
        self.force_sim = force_sim
        self.slots: dict[int, Session] = {}

    def free_slot(self):
        for i in range(1, MAX_SLOTS + 1):
            if i not in self.slots:
                return i
        return None


# ---------------------------------------------------------------- handlers
async def ws_handler(request: web.Request):
    hub: Hub = request.app["hub"]
    if hub.token and request.query.get("t", "").upper() != hub.token:
        return web.Response(status=403, text="bad token")

    ws = web.WebSocketResponse(heartbeat=5, max_msg_size=1024)
    await ws.prepare(request)

    sock = request.transport.get_extra_info("socket") if request.transport else None
    if sock is not None:
        try:
            sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        except OSError:
            pass

    slot = hub.free_slot()
    if slot is None:
        await ws.send_str(json.dumps({"t": "full"}))
        await ws.close()
        return ws

    loop = asyncio.get_running_loop()

    def on_rumble(large, small):
        # ViGEm thread -> event loop
        loop.call_soon_threadsafe(
            lambda: asyncio.ensure_future(_safe_send(ws, {"t": "rumble", "l": large, "s": small}))
        )

    pad = ctl.create_controller(on_rumble, force_sim=hub.force_sim)
    peer = request.remote
    sess = Session(slot, ws, pad, peer)
    hub.slots[slot] = sess
    log.info("P%d terhubung dari %s%s", slot, peer, " (SIMULASI)" if pad.simulated else "")
    await ws.send_str(json.dumps({
        "t": "hello", "slot": slot, "sim": pad.simulated, "https": request.app["https_port"],
    }))

    try:
        async for msg in ws:
            if msg.type != WSMsgType.BINARY:
                continue
            data = msg.data
            if not data:
                continue
            kind = data[0]
            if kind == proto.TYPE_STATE:
                st = proto.parse_state(data)
                if st is None:
                    continue
                seq, buttons, lt, rt, lx, ly, rx, ry = st
                if sess.last_seq is not None and not proto.seq_is_newer(seq, sess.last_seq):
                    continue
                sess.last_seq = seq
                sess.last_seen = time.monotonic()
                sess.neutral = False
                sess.packets += 1
                pad.apply(buttons, lt, rt, lx, ly, rx, ry)
            elif kind == proto.TYPE_PING and len(data) >= 2:
                sess.last_seen = time.monotonic()
                await ws.send_bytes(bytes((proto.TYPE_PONG, data[1])))
    finally:
        pad.close()
        hub.slots.pop(slot, None)
        log.info("P%d terputus", slot)
    return ws


async def _safe_send(ws, obj):
    if not ws.closed:
        try:
            await ws.send_str(json.dumps(obj))
        except ConnectionError:
            pass


async def failsafe_loop(app):
    hub: Hub = app["hub"]
    while True:
        await asyncio.sleep(0.1)
        now = time.monotonic()
        for sess in list(hub.slots.values()):
            if not sess.neutral and now - sess.last_seen > FAILSAFE_SEC:
                sess.pad.neutral()
                sess.neutral = True
                sess.last_seq = None
                log.warning("P%d failsafe: input di-reset (sinyal hilang)", sess.slot)
                await _safe_send(sess.ws, {"t": "failsafe"})


async def index(request):
    return web.FileResponse(paths.WEB_DIR / "index.html")


async def pair_page(request: web.Request):
    # Only the PC itself may see the token.
    if request.remote not in ("127.0.0.1", "::1"):
        raise web.HTTPForbidden()
    srv: "Server" = request.app["server"]
    svg = qr_svg(srv.url)
    ok, msg = ctl.driver_status()
    players = ", ".join(f"P{s}" for s in sorted(srv.hub.slots)) or "belum ada"
    gyro_line = (f'<div class="s">Mode gyro (HTTPS): <code style="font-size:14px">{srv.https_url}</code></div>'
                 if srv.https_url else "")
    html = f"""<!doctype html><html><head><meta charset="utf-8"><title>Pad Link</title>
<meta http-equiv="refresh" content="3">
<style>
body{{margin:0;min-height:100vh;display:grid;place-items:center;background:#07070d;color:#e8e8ff;
font-family:system-ui,sans-serif;text-align:center}}
.card{{padding:32px 40px;border-radius:24px;background:#11111c;box-shadow:0 0 80px #6c4bff55}}
.qr{{background:#fff;padding:12px;border-radius:16px;width:260px;margin:16px auto}}
.qr svg{{width:100%;height:auto;display:block}}
code{{font-size:18px;color:#b9a8ff}} .s{{opacity:.7;font-size:14px;margin-top:8px}}
.bad{{color:#ff6b7a}} .ok{{color:#5dffa8}}
</style></head><body><div class="card">
<h2>Scan pakai HP</h2><div class="qr">{svg}</div><code>{srv.url}</code>
{gyro_line}
<div class="s">Driver: <span class="{'ok' if ok else 'bad'}">{msg}</span></div>
<div class="s">Pemain terhubung: {players}</div>
</div></body></html>"""
    return web.Response(text=html, content_type="text/html")


@web.middleware
async def no_cache(request, handler):
    resp = await handler(request)
    resp.headers["Cache-Control"] = "no-cache"
    return resp


async def on_startup(app):
    app["failsafe"] = asyncio.create_task(failsafe_loop(app))


async def on_cleanup(app):
    app["failsafe"].cancel()
    for sess in list(app["hub"].slots.values()):
        sess.pad.close()


# ---------------------------------------------------------------- server object
class Server:
    """The whole backend. Used by the desktop window (in a thread) and by the CLI."""

    def __init__(self, port=DEFAULT_PORT, no_auth=False, sim=False):
        self.port = port
        self.https_port = port + 1
        self.no_auth = no_auth
        self.sim = sim
        self.ip = lan_ip()
        token = "" if no_auth else load_token()
        try:
            self.tls = tls_context(self.ip)
        except Exception as e:  # noqa: BLE001
            log.warning("HTTPS tidak aktif: %s", e)
            self.tls = None
        self.hub = Hub(token, force_sim=sim)
        self.app = web.Application(middlewares=[no_cache])
        self.app["hub"] = self.hub
        self.app["server"] = self
        self.app["https_port"] = self.https_port if self.tls else 0
        self.app.router.add_get("/", index)
        self.app.router.add_get("/ws", ws_handler)
        self.app.router.add_get("/pair", pair_page)
        self.app.router.add_static("/", paths.WEB_DIR)
        self.app.on_startup.append(on_startup)
        self.app.on_cleanup.append(on_cleanup)
        self.loop = None
        self._stop = None
        self.error = None

    # URLs follow the current token (it can be regenerated while running)
    @property
    def token(self):
        return self.hub.token

    def _url(self, scheme, port):
        q = f"?t={self.token}" if self.token else ""
        return f"{scheme}://{self.ip}:{port}/{q}"

    @property
    def url(self):
        return self._url("http", self.port)

    @property
    def https_url(self):
        return self._url("https", self.https_port) if self.app["https_port"] else ""

    def regenerate_token(self):
        if not self.no_auth:
            self.hub.token = new_token()

    def players(self):
        return {slot: s.peer for slot, s in list(self.hub.slots.items())}

    async def serve(self, ready=None):
        self.loop = asyncio.get_running_loop()
        self._stop = asyncio.Event()
        runner = web.AppRunner(self.app, access_log=None)
        await runner.setup()
        try:
            await web.TCPSite(runner, "0.0.0.0", self.port).start()
            if self.tls:
                try:
                    await web.TCPSite(runner, "0.0.0.0", self.https_port, ssl_context=self.tls).start()
                except OSError as e:
                    log.warning("Port HTTPS %d tidak bisa dipakai: %s", self.https_port, e)
                    self.app["https_port"] = 0
            if ready:
                ready.set()
            await self._stop.wait()
        finally:
            await runner.cleanup()

    def start_thread(self, timeout=10):
        """Run the server on a background thread; returns once it is listening."""
        ready = threading.Event()

        def run():
            try:
                asyncio.run(self.serve(ready))
            except Exception as e:  # noqa: BLE001
                self.error = e
                log.exception("Server berhenti")
                ready.set()

        threading.Thread(target=run, name="padlink-server", daemon=True).start()
        ready.wait(timeout)
        if self.error:
            raise self.error

    def stop(self):
        if self.loop and self._stop:
            self.loop.call_soon_threadsafe(self._stop.set)


# ---------------------------------------------------------------- CLI
def main():
    ap = argparse.ArgumentParser(description="Pad Link server (console mode)")
    ap.add_argument("--port", type=int, default=DEFAULT_PORT)
    ap.add_argument("--no-auth", action="store_true", help="tanpa kode pairing (tidak disarankan)")
    ap.add_argument("--sim", action="store_true", help="paksa mode simulasi (tanpa driver)")
    ap.add_argument("--no-browser", action="store_true", help="jangan buka halaman QR di PC")
    ap.add_argument("-v", "--verbose", action="store_true")
    args = ap.parse_args()

    try:
        sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
    except Exception:
        pass
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s  %(message)s",
        datefmt="%H:%M:%S",
    )

    if not port_free(args.port):
        print(f"\n  Pad Link sudah berjalan di port {args.port}.\n")
        if not args.no_browser:
            webbrowser.open(f"http://localhost:{args.port}/pair")
        sys.exit(3)

    srv = Server(args.port, no_auth=args.no_auth, sim=args.sim)
    ok, msg = ctl.driver_status()
    if args.sim:
        ok, msg = False, "mode simulasi (--sim)"

    print()
    print(f"  PAD LINK {paths.VERSION}  —  LAN mode")
    print(qr_ascii(srv.url))
    print(f"  Buka di HP : {srv.url}")
    print(f"  Driver     : {'OK' if ok else 'TIDAK AKTIF'} — {msg}")
    if srv.tls:
        print(f"  Mode gyro  : {srv.https_url}  (sertifikat lokal, terima peringatannya)")
    print(f"  Halaman QR : http://localhost:{args.port}/pair")
    print("  Ctrl+C untuk berhenti\n")

    if not args.no_browser:
        webbrowser.open(f"http://localhost:{args.port}/pair")
    try:
        asyncio.run(srv.serve())
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
