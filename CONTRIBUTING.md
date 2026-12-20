# Contributing

Thanks for helping! Pad Link is small on purpose — plain HTML/CSS/JS on the phone and a
small Python app on the PC — so please keep new dependencies to a minimum.

1. `start.bat` sets up `.venv` and opens the app. For UI work without the driver:
   `.venv\Scripts\python server\main.py --sim --no-auth`, then open `http://<pc-ip>:8080` on a phone
   (or a desktop browser with device emulation at 844×390).
2. Test on a real phone when you touch input or haptics — touch timing differs a lot from a mouse.
3. Keep the UI text Indonesian-first (that's the main audience); README stays English.
4. Open a pull request describing what you changed and how you tested it.

Releases: bump `VERSION` in `server/paths.py`, add a `CHANGELOG.md` entry, then push a tag `vX.Y.Z`.
