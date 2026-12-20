<div align="center">

<img src="hero.png" alt="Pad Link: phone as an Xbox controller over Wi-Fi" width="100%">

# Pad Link

**Turn any phone into an Xbox controller for your Windows PC over Wi‑Fi.**
Nothing to install on the phone. No cloud. Games see a normal Xbox 360 controller.

[![Release](https://img.shields.io/github/v/release/NixxyHorwitz/padlink?color=8b6cff&label=download)](https://github.com/NixxyHorwitz/padlink/releases/latest)
[![Platform](https://img.shields.io/badge/PC-Windows%2010%20%2F%2011-3b8cff)](#requirements)
[![Phone](https://img.shields.io/badge/phone-Android%20%7C%20iPhone-2ee68a)](#requirements)
[![License](https://img.shields.io/github/license/NixxyHorwitz/padlink?color=ffc53d)](../LICENSE)

[Download](#install) · [How it works](#how-it-works) · [Features](#features) · [Bahasa Indonesia](../README.md)

</div>

---

## Why

Want to play split‑screen co‑op with a friend but only have one controller? Pad Link lets your phone act as one. Open the Pad Link window on the PC, scan the QR code with your phone, and tap **Start**. Your phone's browser becomes the gamepad and the input goes straight to your PC over your home network.

- **Works with any game that supports an Xbox controller** (XInput), because Windows sees a real virtual Xbox 360 controller.
- **Fast.** Input travels phone → PC directly over your local network, in 14‑byte packets. It is usually 1–5 ms on a decent Wi‑Fi.
- **Light.** A small native window, about 35 MB of RAM, with no browser or console left open on the PC.
- **Up to 4 players**, each with their own phone.

## Screenshots

| Real setup |
|---|
| ![Split-screen co-op with Pad Link](screenshots/real-setup.webp) |

| Playing | Compact layout + touchpad camera |
|---|---|
| ![Gamepad](screenshots/pad.png) | ![Compact layout with look pad](screenshots/pad-compact-look.png) |

| PC app | Settings |
|---|---|
| <img src="screenshots/desktop-app.png" width="300" alt="Pad Link desktop window"> | ![Stick settings](screenshots/settings-stik.png) ![Gyro settings](screenshots/settings-gyro.png) |

## Features

**Controller**
- Full Xbox layout: two analog sticks, 8‑way D‑pad, A/B/X/Y, LB/RB, **analog LT/RT**, View/Guide/Menu, and L3/R3.
- Multi‑touch on every control. You can roll your thumb across A/B/X/Y, and pressing between two buttons presses both (A+B chord).
- **Floating sticks** with short travel. If your thumb runs past the edge, the stick center follows it, so changing direction is instant.
- **Game deadzone compensation**, so small thumb movements already register in games.
- Palm rejection and a larger D‑pad hit area, so fingers don't get in each other's way.

**Camera & motion**
- **Touchpad camera.** Swipe anywhere empty on the right half of the screen to look around. Swipe speed maps to the right stick. The right stick itself can be hidden.
- **Gyro** on the left or right stick:
  - *Aim* mode: rotating the phone moves the camera, like gyro aim on Switch or Steam Deck.
  - *Steer* mode: tilting the phone steers, for racing games.
  - Adjustable sensitivity, axis inversion, calibration, and "only while my thumb is on the screen".

**Feel**
- **Rumble from the game is sent to your phone's vibration motor.** Strength is emulated with pulse width modulation: the heavy motor pulses slowly, the light motor buzzes quickly.
- Short haptic "clicks" on presses and a bottom‑out click on the triggers.
- **Ambient light vignette** for game events:

  | Event | Effect |
  |---|---|
  | Connected | Burst of your player color (green, blue, orange, pink) |
  | Rumble | Red or amber glow and a small screen shake |
  | Signal lost | Pulsing red glow |
  | LT / RT pressed | The matching corner glows |

**Layout & settings**
- Compact layout option: View/Guide/Menu move to a small row at the top, leaving the middle of the screen free.
- Settings are grouped in tabs and saved only when you press **Save**. Pad Link reads them back to confirm they were stored.

**PC app**
- Shows the QR code, connected players, driver status and pairing code.
- One‑click buttons to install the driver, allow the app through the firewall, and add it to the Start Menu.
- Only one copy runs at a time. Opening it again brings the existing window to the front.

## Requirements

| | |
|---|---|
| **PC** | Windows 10 or 11, 64‑bit |
| **Driver** | [ViGEmBus](https://github.com/nefarius/ViGEmBus). The installer and the app can install it for you |
| **Phone** | Any modern browser: Chrome on Android, or Safari on iPhone |
| **Network** | Phone and PC on the **same Wi‑Fi / LAN** |

## Install

### Option A: Installer (recommended)

1. Download **`PadLink-x.y.z-setup.exe`** from the [latest release](https://github.com/NixxyHorwitz/padlink/releases/latest).
2. Run it. It installs for your user only, so it doesn't need admin rights. Leave **"Install the ViGEmBus driver"** ticked the first time.
3. Open **Pad Link** from the Start Menu (press <kbd>Win</kbd> and type "Pad Link").

### Option B: Portable zip

1. Download **`PadLink-x.y.z-win64.zip`**, extract it anywhere, and run `PadLink.exe`.
2. If the window shows **"ViGEmBus belum terpasang"**, click **Pasang driver** (Install driver).
3. Optional: click **Tambah ke Start Menu** (Add to Start Menu).

> **Windows SmartScreen** may warn about an unknown publisher, because the app isn't code‑signed. Click **More info → Run anyway**. You can check the file against `SHA256SUMS.txt` in the release.

## Usage

1. Start **Pad Link** on the PC. A window with a QR code appears.
2. Connect the phone to the **same Wi‑Fi** as the PC.
3. Scan the QR code with the phone camera, then tap **TEKAN UNTUK MULAI** (Start). The page goes fullscreen and switches to landscape.
4. Play. To check that it works, press <kbd>Win</kbd>+<kbd>R</kbd> → `joy.cpl`.

**Windows Firewall:** the first time, allow Pad Link on **Private** networks. If your phone can't connect, click **Izinkan firewall** (Allow firewall) in the app and make sure your Wi‑Fi network is set to *Private* in Windows.

**iPhone fullscreen:** iOS doesn't let web pages go fullscreen. Tap **Share → Add to Home Screen** and open Pad Link from the home screen instead. iOS also doesn't allow web pages to vibrate, so you get the light effects without vibration.

### Gyro (needs HTTPS)

Browsers only give motion sensor data to HTTPS pages. Pad Link also serves HTTPS on port **8081** with a certificate generated on your own PC.

1. On the phone: ⚙ → **Gyro** → pick a stick → **Buka mode HTTPS** (Open HTTPS mode). You can also switch the PC app to **Gyro (HTTPS)** and scan that QR code.
2. Accept the certificate warning: *Advanced → Proceed* in Chrome, or *Show Details → visit this website* in Safari. The certificate was made by your own PC, so this is expected.
3. On iPhone, tap **Izinkan sensor gerak** (Allow motion sensors).

## How it works

```
 Phone (browser)                         PC (Pad Link.exe)
┌──────────────────┐  WebSocket, LAN   ┌──────────────────────────┐      ┌──────────┐
│ web UI (HTML/JS) │ ── 14‑byte state ─►│ aiohttp server            │─────►│ ViGEmBus │──► game (XInput)
│ touch · gyro     │ ◄── rumble JSON ── │ virtual Xbox 360 per slot │◄─────│  driver  │◄── rumble
└──────────────────┘                    └──────────────────────────┘      └──────────┘
```

- The PC hosts the web UI itself, so the phone only needs a browser.
- **State packet** (`<BBHBBhhhh`): type, sequence number, button bits (XUSB), LT, RT, LX, LY, RX, RY. It is sent on change at up to about 120 Hz, plus a keepalive every 100 ms.
- **Failsafe:** if no packet arrives for 500 ms, all inputs reset to neutral, so your character doesn't keep running.
- **Pairing:** a 6‑character code stored on the PC and included in the QR code. **Ganti kode** (Change code) in the app makes a new one.

## Troubleshooting

| Problem | Fix |
|---|---|
| Phone can't open the page | Same Wi‑Fi? Wi‑Fi set to *Private*? Click **Izinkan firewall**. Some routers have "AP/client isolation" turned on; turn it off or use another network. |
| Connected but the game doesn't react | The driver must show **ViGEmBus aktif**. Check `joy.cpl`. Some games only read the first controller, so close other controller tools. |
| Wrong IP in the QR code (VPN / virtual adapters) | Set the environment variable `PADLINK_IP=192.168.x.y` and restart Pad Link. |
| "Kode salah" (wrong code) on the phone | Scan the QR code again, or type the code shown in the app. |
| Gyro does nothing | Use HTTPS mode (see above). Some cheap phones have no gyroscope. |
| No vibration | iPhone doesn't support web vibration. On Android, check the phone isn't in silent or battery‑saver mode. |

Logs, the pairing code and the certificate are stored in `%LOCALAPPDATA%\PadLink` (the **Folder data** link in the app).

## Build from source

```bash
git clone https://github.com/NixxyHorwitz/padlink.git
cd padlink
start.bat            # creates .venv, installs dependencies, opens the app
```

<details>
<summary>Manual setup, console mode, and building the release</summary>

```bash
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\pythonw PadLink.pyw              # desktop app
.venv\Scripts\python server\main.py --sim      # console server, no driver needed
```

Console options: `--port 8080`, `--sim`, `--no-auth`, `--no-browser`, `-v`.

Build the app folder and zip (the installer is built by CI with Inno Setup):

```bash
.venv\Scripts\pip install -r requirements-dev.txt
.venv\Scripts\python tools\build.py            # -> dist\PadLink, dist\PadLink-x.y.z-win64.zip
```

Pushing a tag `vX.Y.Z` runs [`.github/workflows/release.yml`](../.github/workflows/release.yml), which builds the zip and installer and publishes a GitHub Release. Screenshots are regenerated with `tools/screenshots.py`.

</details>

```
PadLink.pyw            desktop app entry (no console)
server/
  gui.py               desktop window (Tkinter)
  main.py              HTTP/WebSocket server, pairing, failsafe, HTTPS
  controller.py        ViGEmBus wrapper (falls back to simulation)
  protocol.py          packet format
  paths.py             app/data locations, version
web/                   phone UI: plain HTML/CSS/JS, no framework
  controls.js          multi-touch → stick/button state, touchpad camera
  gyro.js              motion sensors → stick
  fx.js                haptics + ambient light
  net.js               WebSocket link, binary packets
installer/             Inno Setup script
tools/                 build, icon and screenshot scripts
```

## Security & privacy

- Everything stays on your local network. There is no account, analytics, or internet connection.
- A phone needs the pairing code to connect. The `/pair` debug page only opens on the PC itself.
- The HTTPS certificate is created and stored on your PC only.

## Credits

- [ViGEmBus](https://github.com/nefarius/ViGEmBus) by Nefarius (virtual controller driver, BSD‑3‑Clause)
- [vgamepad](https://github.com/yannbouteiller/vgamepad) (Python bindings, MIT)
- [aiohttp](https://github.com/aio-libs/aiohttp), [qrcode](https://github.com/lincolnloop/python-qrcode), [cryptography](https://github.com/pyca/cryptography)

Pad Link is an independent project and is not affiliated with or endorsed by Microsoft. "Xbox" is a trademark of Microsoft Corporation.

## License

[MIT](../LICENSE)
