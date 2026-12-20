"""Pad Link — start the desktop app (no console window).

Double-click this file, or run:  pythonw PadLink.pyw
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "server"))

from gui import main  # noqa: E402

if __name__ == "__main__":
    main()
