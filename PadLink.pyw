"""Pad Link — start the desktop app (no console window).

Double-click this file, or run:  pythonw PadLink.pyw

Launchers call the *base* pythonw.exe rather than .venv\\Scripts\\pythonw.exe: on some
Python builds the venv's pythonw redirector starts the console python.exe, which pops
up a terminal window. The venv's packages are added to sys.path here instead.
"""
import site
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENV_SITE = ROOT / ".venv" / "Lib" / "site-packages"

if sys.prefix == sys.base_prefix and VENV_SITE.is_dir():
    site.addsitedir(str(VENV_SITE))


def _drop_console():
    """If a console window got attached anyway, close it (only when nothing else uses it)."""
    if sys.platform != "win32":
        return
    import ctypes
    k32 = ctypes.windll.kernel32
    if not k32.GetConsoleWindow():
        return
    procs = (ctypes.c_uint * 4)()
    if k32.GetConsoleProcessList(procs, 4) <= 1:
        k32.FreeConsole()


_drop_console()
sys.path.insert(0, str(ROOT / "server"))

from gui import main  # noqa: E402

if __name__ == "__main__":
    main()
