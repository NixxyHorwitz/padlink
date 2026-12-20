"""Build the Windows release: dist/PadLink/ (app folder) and dist/PadLink-<version>-win64.zip.

    python -m pip install -r requirements.txt -r requirements-dev.txt
    python tools/build.py

The installer (PadLink-<version>-setup.exe) is made from dist/PadLink by Inno Setup,
see installer/padlink.iss (CI does this automatically on every version tag).
"""

import os
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
APP = DIST / "PadLink"


def version():
    text = (ROOT / "server" / "paths.py").read_text(encoding="utf-8")
    return re.search(r'VERSION = "([^"]+)"', text).group(1)


def tcl_env():
    """Point Tcl/Tk at their libraries (some Python builds don't), so PyInstaller can bundle them."""
    env = dict(os.environ)
    tcl = Path(sys.base_prefix) / "tcl"
    if "TCL_LIBRARY" not in env and (tcl / "tcl8.6" / "init.tcl").exists():
        env["TCL_LIBRARY"] = str(tcl / "tcl8.6")
        env["TK_LIBRARY"] = str(tcl / "tk8.6")
    return env


def main():
    ver = version()
    sep = os.pathsep
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--noconfirm", "--clean", "--windowed",
        "--name", "PadLink",
        "--icon", str(ROOT / "assets" / "padlink.ico"),
        "--paths", str(ROOT / "server"),
        "--add-data", f"{ROOT / 'web'}{sep}web",
        "--add-data", f"{ROOT / 'assets' / 'padlink.ico'}{sep}assets",
        "--collect-all", "vgamepad",
        "--hidden-import", "qrcode.image.svg",
        # not used at runtime; keeps the app small
        "--exclude-module", "PIL",
        "--exclude-module", "numpy",
        "--exclude-module", "unittest",
        "--exclude-module", "pydoc",
        "--distpath", str(DIST),
        "--workpath", str(ROOT / "build"),
        "--specpath", str(ROOT / "build"),
        str(ROOT / "PadLink.pyw"),
    ]
    subprocess.run(cmd, check=True, cwd=ROOT, env=tcl_env())

    # Tcl time-zone database and translations are never used by the window
    for junk in ("_tcl_data/tzdata", "_tcl_data/msgs", "_tk_data/msgs", "_tk_data/images", "_tk_data/demos"):
        shutil.rmtree(APP / "_internal" / junk, ignore_errors=True)

    for doc in ("LICENSE", "README.md"):
        if (ROOT / doc).exists():
            shutil.copy(ROOT / doc, APP / doc)

    zpath = DIST / f"PadLink-{ver}-win64.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in APP.rglob("*"):
            z.write(f, Path("PadLink") / f.relative_to(APP))
    size = sum(f.stat().st_size for f in APP.rglob("*") if f.is_file())
    print(f"\nApp folder : {APP}  ({size / 1e6:.1f} MB)")
    print(f"Zip        : {zpath}  ({zpath.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
