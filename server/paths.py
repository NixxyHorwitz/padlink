"""Where things live, both when running from source and from the packaged .exe."""

import os
import shutil
import sys
from pathlib import Path

APP_NAME = "Pad Link"
VERSION = "1.0.0"

FROZEN = getattr(sys, "frozen", False)

# Read-only bundle (web UI, icon). PyInstaller unpacks data next to the exe in _internal.
if FROZEN:
    BUNDLE = Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
else:
    BUNDLE = Path(__file__).resolve().parent.parent

WEB_DIR = BUNDLE / "web"
ICON = BUNDLE / "assets" / "padlink.ico"

# Writable per-user data: pairing code, TLS certificate, log.
DATA_DIR = Path(os.environ.get("LOCALAPPDATA") or Path.home()) / "PadLink"
DATA_DIR.mkdir(parents=True, exist_ok=True)

TOKEN_FILE = DATA_DIR / "token.txt"
TLS_DIR = DATA_DIR / "tls"
LOG_FILE = DATA_DIR / "padlink.log"

# Keep the pairing code from older source checkouts (server/.token) so phones stay paired.
_old_token = Path(__file__).resolve().parent / ".token"
if not FROZEN and _old_token.exists() and not TOKEN_FILE.exists():
    shutil.copyfile(_old_token, TOKEN_FILE)


def vigem_installer():
    """Path of the ViGEmBus driver installer shipped inside the vgamepad package."""
    try:
        import vgamepad

        base = Path(vgamepad.__file__).parent
    except Exception:
        base = BUNDLE / "vgamepad"
    arch = "x64" if sys.maxsize > 2**32 else "x86"
    msi = base / "win" / "vigem" / "install" / arch / f"ViGEmBusSetup_{arch}.msi"
    return msi if msi.exists() else None
