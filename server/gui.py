"""Pad Link desktop window.

A small native window (Tkinter, ships with Python, no extra weight) that runs the server
in the background and shows the QR code to scan, connected players and driver status.
No console, no browser.
"""

import ctypes
import logging
import logging.handlers
import os
import subprocess
import sys
import threading

# Some Python distributions keep Tcl/Tk in <prefix>/tcl but don't tell Tcl where it is.
if not getattr(sys, "frozen", False) and "TCL_LIBRARY" not in os.environ:
    from pathlib import Path as _P
    _tcl = _P(sys.base_prefix) / "tcl"
    if (_tcl / "tcl8.6" / "init.tcl").exists():
        os.environ["TCL_LIBRARY"] = str(_tcl / "tcl8.6")
        os.environ["TK_LIBRARY"] = str(_tcl / "tk8.6")

import tkinter as tk  # noqa: E402
from pathlib import Path
from tkinter import messagebox  # noqa: E402

sys.path.insert(0, str(Path(__file__).parent))
import controller as ctl  # noqa: E402
import main as core  # noqa: E402
import paths  # noqa: E402

log = logging.getLogger("gamepad")

WIN_TITLE = "Pad Link"
NO_WINDOW = 0x08000000  # CREATE_NO_WINDOW

C = {
    "bg": "#0b0b14",
    "card": "#14141f",
    "line": "#23233a",
    "text": "#ecebff",
    "dim": "#8d8bab",
    "accent": "#8b6cff",
    "accent_hi": "#a48cff",
    "ok": "#2ee68a",
    "bad": "#ff4e64",
    "warn": "#ffc53d",
}
PLAYER = {1: "#2ee68a", 2: "#3b8cff", 3: "#ff9f2e", 4: "#ff4fd8"}


# ---------------------------------------------------------------- Windows helpers
def win_setup():
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("PadLink.App")
    except Exception:
        pass
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass


def dark_titlebar(root):
    try:
        hwnd = ctypes.windll.user32.GetParent(root.winfo_id())
        val = ctypes.c_int(1)
        for attr in (20, 19):  # DWMWA_USE_IMMERSIVE_DARK_MODE (new, old)
            if ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, attr, ctypes.byref(val), 4) == 0:
                break
    except Exception:
        pass


def focus_existing() -> bool:
    """Bring an already running Pad Link window to the front."""
    try:
        u = ctypes.windll.user32
        hwnd = u.FindWindowW("TkTopLevel", WIN_TITLE)
        if not hwnd:
            return False
        u.ShowWindow(hwnd, 9)  # SW_RESTORE
        u.SetForegroundWindow(hwnd)
        return True
    except Exception:
        return False


def start_menu_link() -> Path:
    return Path(os.environ.get("APPDATA", "")) / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Pad Link.lnk"


def launch_target():
    """(exe, args) that start this app without a console."""
    if paths.FROZEN:
        return sys.executable, ""
    # base pythonw, not the venv redirector (which may start console python.exe);
    # PadLink.pyw adds the venv's site-packages itself
    for pyw in (Path(sys.base_prefix) / "pythonw.exe", Path(sys.executable).with_name("pythonw.exe")):
        if pyw.exists():
            return str(pyw), f'"{paths.BUNDLE / "PadLink.pyw"}"'
    return sys.executable, f'"{paths.BUNDLE / "PadLink.pyw"}"'


def create_start_menu_link():
    exe, args = launch_target()
    lnk = start_menu_link()
    ps = (
        "$s=(New-Object -ComObject WScript.Shell).CreateShortcut($env:LNK);"
        "$s.TargetPath=$env:EXE;$s.Arguments=$env:ARGS;$s.WorkingDirectory=$env:WD;"
        "$s.IconLocation=$env:ICO+',0';$s.Description='Phone as an Xbox controller over Wi-Fi';$s.Save()"
    )
    env = dict(os.environ, LNK=str(lnk), EXE=exe, ARGS=args, WD=str(Path(exe).parent), ICO=str(paths.ICON))
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], env=env,
                   creationflags=NO_WINDOW, check=True, timeout=20)


def open_firewall(port):
    rule = "Pad Link"
    cmd = (f'/c netsh advfirewall firewall delete rule name="{rule}" & '
           f'netsh advfirewall firewall add rule name="{rule}" dir=in action=allow protocol=TCP '
           f'localport={port}-{port + 1} profile=private,domain')
    r = ctypes.windll.shell32.ShellExecuteW(None, "runas", "cmd.exe", cmd, None, 0)
    return r > 32


# ---------------------------------------------------------------- widgets
class Button(tk.Label):
    """Flat button that matches the dark theme."""

    def __init__(self, master, text, command, kind="ghost", **kw):
        self.kind = kind
        self.command = command
        styles = {
            "primary": (C["accent"], "#ffffff", C["accent_hi"]),
            "ghost": (C["card"], C["text"], C["line"]),
            "link": (master["bg"], C["dim"], master["bg"]),
        }
        self.bg, fg, self.hover = styles[kind]
        super().__init__(master, text=text, bg=self.bg, fg=fg, cursor="hand2",
                         padx=kw.pop("padx", 12), pady=kw.pop("pady", 5),
                         font=kw.pop("font", ("Segoe UI Semibold", 9)), **kw)
        self.bind("<Enter>", lambda e: self.config(bg=self.hover, fg=C["text"] if kind == "link" else self["fg"]))
        self.bind("<Leave>", lambda e: self.config(bg=self.bg, fg=fg))
        self.bind("<Button-1>", lambda e: self.command())


class Segmented(tk.Frame):
    def __init__(self, master, options, on_change):
        super().__init__(master, bg=C["line"], padx=2, pady=2)
        self.on_change = on_change
        self.btns = {}
        for key, label in options:
            b = tk.Label(self, text=label, font=("Segoe UI Semibold", 9), padx=12, pady=4, cursor="hand2")
            b.pack(side="left", padx=1)
            b.bind("<Button-1>", lambda e, k=key: self.select(k, notify=True))
            self.btns[key] = b
        self.value = options[0][0]
        self.select(self.value)

    def select(self, key, notify=False):
        self.value = key
        for k, b in self.btns.items():
            on = k == key
            b.config(bg=C["accent"] if on else C["line"], fg="#ffffff" if on else C["dim"])
        if notify:
            self.on_change(key)


# ---------------------------------------------------------------- app window
class App:
    def __init__(self, root, srv):
        self.root = root
        self.srv = srv
        self.mode = "http"
        self.msg_after = None
        self.driver_ok, self.driver_msg = ctl.driver_status()
        self.qr_px = int(216 * root.winfo_fpixels("1i") / 96)   # follow Windows display scaling

        root.title(WIN_TITLE)
        root.configure(bg=C["bg"])
        root.resizable(False, False)
        try:
            root.iconbitmap(str(paths.ICON))
        except Exception:
            pass

        wrap = tk.Frame(root, bg=C["bg"], padx=22, pady=18)
        wrap.pack(fill="both", expand=True)

        # header
        head = tk.Frame(wrap, bg=C["bg"])
        head.pack(fill="x")
        tk.Label(head, text="PAD", font=("Segoe UI Black", 18), fg=C["text"], bg=C["bg"]).pack(side="left")
        tk.Label(head, text="LINK", font=("Segoe UI Black", 18), fg=C["accent"], bg=C["bg"]).pack(side="left")
        self.status = tk.Label(head, font=("Segoe UI Semibold", 9), bg=C["card"], padx=10, pady=3)
        self.status.pack(side="right")
        tk.Label(wrap, text="HP jadi controller Xbox lewat Wi-Fi", font=("Segoe UI", 9),
                 fg=C["dim"], bg=C["bg"]).pack(anchor="w", pady=(0, 12))

        # QR card
        card = tk.Frame(wrap, bg=C["card"], padx=16, pady=16)
        card.pack(fill="x")
        self.qr = tk.Canvas(card, width=self.qr_px, height=self.qr_px, bg="#ffffff", highlightthickness=0)
        self.qr.pack()
        self.seg = Segmented(card, [("http", "Normal"), ("https", "Gyro (HTTPS)")], self.set_mode)
        self.seg.pack(pady=(12, 0))
        if not srv.https_url:
            self.seg.btns["https"].config(fg="#55546b", cursor="arrow")
            self.seg.btns["https"].unbind("<Button-1>")
        self.hint = tk.Label(card, font=("Segoe UI", 8), fg=C["dim"], bg=C["card"], justify="center")
        self.hint.pack(pady=(6, 0))

        urlrow = tk.Frame(card, bg=C["card"])
        urlrow.pack(fill="x", pady=(10, 0))
        self.url = tk.Label(urlrow, font=("Consolas", 9), fg=C["accent_hi"], bg=C["bg"], padx=8, pady=5, anchor="w")
        self.url.pack(side="left", fill="x", expand=True)
        Button(urlrow, "Salin", self.copy_url, "primary").pack(side="left", padx=(6, 0))

        # steps
        steps = tk.Frame(wrap, bg=C["bg"])
        steps.pack(fill="x", pady=(12, 4))
        for i, t in enumerate(("Sambungkan HP ke Wi-Fi yang sama dengan PC",
                               "Scan QR pakai kamera HP",
                               "Di HP tekan TEKAN UNTUK MULAI — selesai"), 1):
            row = tk.Frame(steps, bg=C["bg"])
            row.pack(fill="x", pady=1)
            tk.Label(row, text=str(i), font=("Segoe UI Black", 8), fg="#ffffff", bg=C["accent"],
                     width=2).pack(side="left")
            tk.Label(row, text=t, font=("Segoe UI", 9), fg=C["text"], bg=C["bg"]).pack(side="left", padx=8)

        self.divider(wrap)

        # players
        prow = self.row(wrap, "Pemain")
        self.chips = {}
        for slot in range(1, 5):
            ch = tk.Label(prow, text=f"P{slot}", font=("Segoe UI Black", 9), width=4, pady=3)
            ch.pack(side="left", padx=(0, 5))
            self.chips[slot] = ch

        # driver
        drow = self.row(wrap, "Driver")
        self.driver_lbl = tk.Label(drow, font=("Segoe UI Semibold", 9), bg=C["bg"])
        self.driver_lbl.pack(side="left")
        self.driver_btn = Button(drow, "Pasang driver", self.install_driver, "primary")

        # pairing code
        krow = self.row(wrap, "Kode")
        self.code_lbl = tk.Label(krow, font=("Consolas", 11, "bold"), fg=C["text"], bg=C["bg"])
        self.code_lbl.pack(side="left")
        if not srv.no_auth:
            Button(krow, "Ganti kode", self.new_code, "ghost").pack(side="left", padx=10)

        self.divider(wrap)

        # footer
        foot = tk.Frame(wrap, bg=C["bg"])
        foot.pack(fill="x")
        Button(foot, "Izinkan firewall", self.firewall, "link", padx=0).pack(side="left")
        tk.Label(foot, text="·", fg=C["line"], bg=C["bg"]).pack(side="left", padx=6)
        self.sm_btn = Button(foot, "", self.add_start_menu, "link", padx=0)
        self.sm_btn.pack(side="left")
        tk.Label(foot, text="·", fg=C["line"], bg=C["bg"]).pack(side="left", padx=6)
        Button(foot, "Folder data", lambda: os.startfile(paths.DATA_DIR), "link", padx=0).pack(side="left")
        tk.Label(foot, text=f"v{paths.VERSION}", font=("Segoe UI", 8), fg="#55546b", bg=C["bg"]).pack(side="right")

        self.msg = tk.Label(wrap, font=("Segoe UI", 9), fg=C["warn"], bg=C["bg"], anchor="w", justify="left",
                            wraplength=int(330 * root.winfo_fpixels('1i') / 96))
        self.msg.pack(fill="x", pady=(8, 0))

        root.protocol("WM_DELETE_WINDOW", self.close)
        self.render_qr()
        self.render_driver()
        self.render_start_menu()
        self.tick()
        if srv.ip == "127.0.0.1":
            self.flash("PC belum terhubung ke jaringan Wi-Fi/LAN. Sambungkan lalu buka ulang Pad Link.", 0)
        root.after(50, lambda: dark_titlebar(root))

    # ---- layout helpers
    def row(self, parent, label):
        r = tk.Frame(parent, bg=C["bg"])
        r.pack(fill="x", pady=4)
        tk.Label(r, text=label, width=7, anchor="w", font=("Segoe UI", 9), fg=C["dim"], bg=C["bg"]).pack(side="left")
        return r

    def divider(self, parent):
        tk.Frame(parent, bg=C["line"], height=1).pack(fill="x", pady=10)

    def flash(self, text, ms=3500, color=None):
        self.msg.config(text=text, fg=color or C["warn"])
        if self.msg_after:
            self.root.after_cancel(self.msg_after)
            self.msg_after = None
        if ms:
            self.msg_after = self.root.after(ms, lambda: self.msg.config(text=""))

    # ---- QR
    def current_url(self):
        return self.srv.https_url if self.mode == "https" and self.srv.https_url else self.srv.url

    def render_qr(self):
        import qrcode

        url = self.current_url()
        qr = qrcode.QRCode(border=0, error_correction=qrcode.constants.ERROR_CORRECT_M)
        qr.add_data(url)
        qr.make(fit=True)
        m = qr.get_matrix()
        n = len(m)
        size = self.qr_px
        cell = size // (n + 4)
        off = (size - cell * n) // 2
        self.qr.delete("all")
        for y, row in enumerate(m):
            x0 = None
            for x, on in enumerate(row + [False]):      # merge runs into one rectangle
                if on and x0 is None:
                    x0 = x
                elif not on and x0 is not None:
                    self.qr.create_rectangle(off + x0 * cell, off + y * cell, off + x * cell, off + (y + 1) * cell,
                                             fill="#0b0b14", width=0)
                    x0 = None
        self.url.config(text=url)
        self.code_lbl.config(text=self.srv.token or "— (tanpa kode)")
        self.hint.config(text=(
            "Untuk sensor gyro. Di HP pilih Advanced → Proceed\n"
            "saat muncul peringatan sertifikat (aman, dibuat PC ini)."
            if self.mode == "https" else "Mode biasa — paling cepat tersambung."))

    def set_mode(self, mode):
        self.mode = mode
        self.render_qr()

    def copy_url(self):
        self.root.clipboard_clear()
        self.root.clipboard_append(self.current_url())
        self.flash("Link disalin.", 2000, C["ok"])

    def new_code(self):
        if self.srv.players() and not messagebox.askyesno(
                WIN_TITLE, "HP yang sudah terhubung tetap tersambung, tapi butuh scan ulang lain kali.\nGanti kode?"):
            return
        self.srv.regenerate_token()
        self.render_qr()
        self.flash("Kode pairing baru dibuat.", 2500, C["ok"])

    # ---- status
    def tick(self):
        players = self.srv.players()
        for slot, ch in self.chips.items():
            on = slot in players
            ch.config(bg=PLAYER[slot] if on else C["card"], fg="#0b0b14" if on else "#55546b")
        n = len(players)
        if n:
            self.status.config(text=f"●  {n} pemain terhubung", fg=C["ok"])
        else:
            self.status.config(text="●  Menunggu HP", fg=C["warn"])
        self.root.after(700, self.tick)

    def render_driver(self):
        if self.srv.sim:
            self.driver_lbl.config(text="Mode simulasi (--sim)", fg=C["warn"])
            self.driver_btn.pack_forget()
        elif self.driver_ok:
            self.driver_lbl.config(text="✓  ViGEmBus aktif", fg=C["ok"])
            self.driver_btn.pack_forget()
        else:
            self.driver_lbl.config(text="✗  ViGEmBus belum terpasang", fg=C["bad"])
            self.driver_btn.pack(side="left", padx=10)

    def install_driver(self):
        msi = paths.vigem_installer()
        if not msi:
            self.flash("Installer driver tidak ditemukan. Unduh ViGEmBus dari GitHub (lihat README).")
            return
        self.flash("Ikuti installer ViGEmBus yang muncul (butuh izin admin)…", 0, C["dim"])

        def run():
            try:
                subprocess.run(["msiexec", "/i", str(msi)], check=False)
            finally:
                self.root.after(0, self.after_driver_install)

        threading.Thread(target=run, daemon=True).start()

    def after_driver_install(self):
        ctl.reset_driver_status()
        self.driver_ok, self.driver_msg = ctl.driver_status()
        self.render_driver()
        if self.driver_ok:
            self.flash("Driver terpasang. Sambungkan ulang HP (refresh halaman).", 5000, C["ok"])
        else:
            self.flash("Driver belum aktif. Jika installer meminta, restart PC.", 6000)

    def render_start_menu(self):
        if start_menu_link().exists():
            self.sm_btn.config(text="✓ Ada di Start Menu")
        else:
            self.sm_btn.config(text="Tambah ke Start Menu")

    def add_start_menu(self):
        try:
            create_start_menu_link()
            self.flash("Ditambahkan. Tekan Win lalu ketik “Pad Link”.", 3500, C["ok"])
        except Exception as e:  # noqa: BLE001
            self.flash(f"Gagal membuat shortcut: {e}")
        self.render_start_menu()

    def firewall(self):
        if open_firewall(self.srv.port):
            self.flash(f"Aturan firewall untuk port {self.srv.port}–{self.srv.port + 1} dibuat. "
                       "Pastikan jaringan Wi-Fi Windows diset Private.", 5000, C["ok"])
        else:
            self.flash("Dibatalkan.", 2000)

    def close(self):
        n = len(self.srv.players())
        if n and not messagebox.askyesno(WIN_TITLE, f"{n} HP masih terhubung. Tutup Pad Link?"):
            return
        self.srv.stop()
        self.root.destroy()


def setup_logging():
    h = logging.handlers.RotatingFileHandler(paths.LOG_FILE, maxBytes=256_000, backupCount=1, encoding="utf-8")
    h.setFormatter(logging.Formatter("%(asctime)s  %(levelname)s  %(message)s"))
    logging.basicConfig(level=logging.INFO, handlers=[h])


def main(argv=None):
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=core.DEFAULT_PORT)
    ap.add_argument("--sim", action="store_true")
    ap.add_argument("--no-auth", action="store_true")
    args = ap.parse_args(argv)

    setup_logging()
    win_setup()

    if not core.port_free(args.port):
        if focus_existing():
            return
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror(WIN_TITLE, f"Port {args.port} sedang dipakai aplikasi lain.")
        return

    srv = core.Server(args.port, no_auth=args.no_auth, sim=args.sim)
    try:
        srv.start_thread()
    except Exception as e:  # noqa: BLE001
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror(WIN_TITLE, f"Server gagal jalan:\n{e}")
        return
    log.info("Pad Link %s jalan di %s", paths.VERSION, srv.url)

    root = tk.Tk()
    App(root, srv)
    root.mainloop()
    srv.stop()


if __name__ == "__main__":
    main()
