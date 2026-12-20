"""Regenerate the phone UI screenshots in docs/screenshots with headless Chrome.

Start a server first (any mode), then:
    python tools/screenshots.py [--url http://localhost:8090/?t=CODE] [--chrome path]

Uses the Chrome DevTools Protocol directly (aiohttp only, no extra packages).
"""

import argparse
import asyncio
import base64
import itertools
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

import aiohttp

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "screenshots"
CHROMES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
]

# JS helpers injected into the page
HELPERS = r"""
window.__shot = {
  hideSplash() { document.querySelector('#splash').style.display = 'none'; document.querySelector('#toast').style.display = 'none'; },
  set(s) { localStorage.setItem('padlink.settings', JSON.stringify(s)); },
  touch(type, x, y, id) {
    const el = document.elementFromPoint(x, y);
    el.dispatchEvent(new PointerEvent(type, { bubbles: true, clientX: x, clientY: y, pointerId: id, pointerType: 'touch', isPrimary: id === 1 }));
  },
  center(sel) { const r = document.querySelector(sel).getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; },
};
"""


class CDP:
    def __init__(self, ws):
        self.ws = ws
        self.ids = itertools.count(1)

    async def send(self, method, **params):
        mid = next(self.ids)
        await self.ws.send_str(json.dumps({"id": mid, "method": method, "params": params}))
        while True:
            msg = json.loads((await self.ws.receive()).data)
            if msg.get("id") == mid:
                if "error" in msg:
                    raise RuntimeError(msg["error"])
                return msg.get("result", {})

    async def js(self, expr):
        r = await self.send("Runtime.evaluate", expression=expr, awaitPromise=True, returnByValue=True)
        return r.get("result", {}).get("value")

    async def shot(self, name):
        r = await self.send("Page.captureScreenshot", format="png")
        (OUT / name).write_bytes(base64.b64decode(r["data"]))
        print("saved", name)


async def run(url, chrome):
    OUT.mkdir(parents=True, exist_ok=True)
    profile = tempfile.mkdtemp(prefix="padlink-shots-")
    proc = subprocess.Popen([chrome, "--headless=new", "--remote-debugging-port=9333", f"--user-data-dir={profile}",
                             "--hide-scrollbars", "--force-dark-mode", "about:blank"])
    try:
        async with aiohttp.ClientSession() as http:
            for _ in range(50):
                try:
                    async with http.get("http://127.0.0.1:9333/json") as r:
                        targets = await r.json()
                    page = next(t for t in targets if t["type"] == "page")
                    break
                except Exception:
                    await asyncio.sleep(0.2)
            async with http.ws_connect(page["webSocketDebuggerUrl"], max_msg_size=0) as ws:
                c = CDP(ws)
                await c.send("Page.enable")
                await c.send("Emulation.setDeviceMetricsOverride", width=844, height=390, deviceScaleFactor=2,
                             mobile=True, screenOrientation={"type": "landscapePrimary", "angle": 90})
                await c.send("Emulation.setTouchEmulationEnabled", enabled=True)

                async def load(settings, wait=2.2):
                    await c.send("Page.navigate", url=url)
                    await asyncio.sleep(0.6)
                    await c.js(HELPERS + f"__shot.set({json.dumps(settings)})")
                    await c.send("Page.reload")
                    await asyncio.sleep(wait)
                    await c.js(HELPERS)

                # 1. splash
                await load({}, wait=1.5)
                await c.shot("splash.png")

                # 2. default layout, mid-play: left stick pushed, A pressed, RT half
                await c.js("__shot.hideSplash()")
                await asyncio.sleep(1.4)
                await c.js("""(() => { const S = __shot;
                    S.touch('pointerdown', 150, 215, 1); S.touch('pointermove', 178, 196, 1);
                    const [ax, ay] = S.center('.face.a'); S.touch('pointerdown', ax, ay, 2);
                    const r = document.querySelector('.c-tr').getBoundingClientRect();
                    S.touch('pointerdown', r.left + r.width / 2, r.top + r.height * 0.2, 3); })()""")
                await asyncio.sleep(0.25)
                await c.shot("pad.png")

                # 3. compact layout + look pad
                await load({"compact": True, "lookMode": True, "hideRStick": True})
                await c.js("__shot.hideSplash()")
                await asyncio.sleep(1.4)
                await c.js("""(() => { const S = __shot;
                    S.touch('pointerdown', 560, 200, 5); S.touch('pointermove', 600, 185, 5);
                    const [bx, by] = S.center('.face.b'); S.touch('pointerdown', bx, by, 6); })()""")
                await asyncio.sleep(0.2)
                await c.shot("pad-compact-look.png")

                # 4-6. settings tabs
                await load({"gyro": "R"})
                await c.js("__shot.hideSplash(); document.querySelector('.gear').click()")
                for tab in ("stik", "gyro", "efek"):
                    await c.js(f"document.querySelector('[data-tab={tab}]').click()")
                    await asyncio.sleep(0.4)
                    await c.shot(f"settings-{tab}.png")
    finally:
        proc.terminate()
        proc.wait(5)
        shutil.rmtree(profile, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://localhost:8090/")
    ap.add_argument("--chrome", default=next((p for p in CHROMES if Path(p).exists()), "chrome"))
    args = ap.parse_args()
    asyncio.run(run(args.url, args.chrome))


if __name__ == "__main__":
    main()
