<div align="center">

<img src="docs/hero.png" alt="Pad Link: HP jadi controller Xbox lewat Wi-Fi" width="100%">

# Pad Link

**Ubah HP jadi controller Xbox untuk PC Windows, lewat Wi‑Fi.**
HP tidak perlu install aplikasi apa pun dan tidak ada yang lewat cloud. Game membacanya sebagai controller Xbox 360 biasa.

[![Unduh](https://img.shields.io/github/v/release/NixxyHorwitz/padlink?color=8b6cff&label=unduh)](https://github.com/NixxyHorwitz/padlink/releases/latest)
[![PC](https://img.shields.io/badge/PC-Windows%2010%20%2F%2011-3b8cff)](#kebutuhan)
[![HP](https://img.shields.io/badge/HP-Android%20%7C%20iPhone-2ee68a)](#kebutuhan)
[![Lisensi](https://img.shields.io/github/license/NixxyHorwitz/padlink?color=ffc53d&label=lisensi)](LICENSE)

[Unduh](#cara-install) · [Cara pakai](#cara-pakai) · [Fitur](#fitur) · [Masalah umum](#kalau-ada-masalah) · [English](docs/README.en.md)

</div>

---

## Kenapa Pad Link?

Mau main co‑op split‑screen bareng teman tapi controller-nya cuma satu? Pakai HP saja.
Buka Pad Link di PC, scan QR pakai HP, tekan **Mulai**. Browser di HP langsung jadi gamepad, dan input dikirim **langsung dari HP ke PC** lewat jaringan rumah.

<div align="center">
<img src="docs/screenshots/real-setup.webp" width="560" alt="Main co-op split-screen pakai Pad Link di HP">
<br><sub>Main co-op split-screen: satu pemain pakai HP dengan Pad Link</sub>
</div>

- **Jalan di semua game yang mendukung controller Xbox** (XInput), karena Windows melihatnya sebagai controller Xbox 360 sungguhan (virtual).
- **Cepat.** Input berjalan langsung dari HP ke PC di jaringan lokal, dengan paket berukuran 14 byte. Di Wi‑Fi yang wajar, jedanya sekitar 1–5 ms.
- **Ringan.** Jendela kecil bawaan Windows yang memakai sekitar 35 MB RAM, tanpa console atau browser yang terbuka di PC.
- **Sampai 4 pemain**, masing-masing pakai HP sendiri.

## Tampilan

| Saat main | Layout ringkas + touchpad kamera |
|---|---|
| ![Gamepad](docs/screenshots/pad.png) | ![Layout ringkas dengan area lihat](docs/screenshots/pad-compact-look.png) |

| Aplikasi di PC | Pengaturan di HP |
|---|---|
| <img src="docs/screenshots/desktop-app.png" width="300" alt="Jendela Pad Link di PC"> | ![Pengaturan stik](docs/screenshots/settings-stik.png) ![Pengaturan gyro](docs/screenshots/settings-gyro.png) |

## Fitur

**Controller**
- **Layout Xbox lengkap:** 2 stik analog, D‑pad 8 arah, A/B/X/Y, LB/RB, **LT/RT analog**, View/Guide/Menu, dan L3/R3.
- **Multi‑touch di semua tombol.**
  - Jempol bisa digeser dari satu tombol A/B/X/Y ke tombol lain.
  - Menekan di celah dua tombol akan menekan keduanya sekaligus (chord A+B).
- **Stik melayang (floating):**
  - Cukup digeser pendek untuk mentok.
  - Kalau jempol melewati tepi stik, titik tengahnya ikut bergeser, jadi waktu balik arah responsnya langsung.
- **Kompensasi deadzone game:** gerakan jempol yang kecil sudah langsung terbaca di game.
- **Penolakan telapak tangan** dan area sentuh D‑pad yang lebih lebar, supaya jari tidak saling mengganggu.

**Kamera & gerak**
- **Touchpad kamera:**
  - Usap area kosong di setengah kanan layar untuk melihat sekitar. Kecepatan usapan menjadi gerakan stik kanan.
  - Stik kanan bisa disembunyikan.
- **Gyro** bisa dipasang ke stik kiri atau kanan:
  - **Mode Bidik:** putar HP untuk menggerakkan kamera, seperti gyro aim di Switch atau Steam Deck.
  - **Mode Setir:** miringkan HP untuk menyetir, cocok untuk game balap.
  - Bisa atur sensitivitas, balik arah, kalibrasi, dan "aktif hanya saat jempol menyentuh layar".

**Rasa**
- **Rumble dari game diteruskan ke getaran HP.**
  - Kekuatan rumble ditiru dengan getaran berdenyut.
  - Motor besar terasa sebagai denyut berat yang lambat, motor kecil sebagai dengung cepat.
- **Getaran klik** setiap tombol ditekan, dan klik "mentok" saat trigger ditekan penuh.
- **Ambient light vignette** untuk event tertentu:

  | Event | Efek |
  |---|---|
  | Terhubung | Ledakan cahaya warna pemain (P1 hijau, P2 biru, P3 oranye, P4 pink) |
  | Rumble | Cahaya merah atau amber, dan layar sedikit bergetar |
  | Sinyal hilang | Cahaya merah berdenyut |
  | LT / RT | Sudut atas menyala sesuai seberapa dalam trigger ditekan |

**Layout & pengaturan**
- **Mode ringkas:** View/Guide/Menu pindah ke baris kecil di atas, jadi bagian tengah layar lega.
- **Pengaturan per tab** (Stik & Layar, Gyro, Efek).
  - Pengaturan baru tersimpan setelah tombol **Simpan** ditekan.
  - Setelah menyimpan, Pad Link mengecek ulang bahwa datanya benar-benar tersimpan.

**Aplikasi di PC**
- **Satu jendela berisi semuanya:** QR, daftar pemain yang terhubung, status driver, dan kode pairing.
- **Tombol sekali klik** untuk pasang driver, membuka firewall, dan menambahkan Pad Link ke Start Menu.
- **Hanya satu yang jalan.** Kalau dibuka lagi, jendela yang sudah ada akan muncul ke depan.

## Kebutuhan

| | |
|---|---|
| **PC** | Windows 10 / 11, 64‑bit |
| **Driver** | [ViGEmBus](https://github.com/nefarius/ViGEmBus). Bisa dipasang langsung dari installer atau dari aplikasi Pad Link |
| **HP** | Browser modern: Chrome di Android, atau Safari di iPhone |
| **Jaringan** | HP dan PC di **Wi‑Fi / LAN yang sama** |

## Cara install

### Pilihan A: Installer (disarankan)

1. Unduh **`PadLink-x.y.z-setup.exe`** dari [rilis terbaru](https://github.com/NixxyHorwitz/padlink/releases/latest).
2. Jalankan installer-nya. Tidak perlu izin admin karena Pad Link hanya dipasang untuk akun Windows kamu.
   - Saat pertama kali install, biarkan opsi **"Install the ViGEmBus driver"** tetap dicentang, lalu setujui installer driver yang muncul.
3. Buka Pad Link dari Start Menu: tekan <kbd>Win</kbd>, lalu ketik **Pad Link**.

### Pilihan B: Portable (zip)

1. Unduh **`PadLink-x.y.z-win64.zip`**, ekstrak di mana saja, lalu jalankan `PadLink.exe`.
2. Kalau tertulis **"ViGEmBus belum terpasang"**, klik **Pasang driver**.
3. Kalau mau, klik **Tambah ke Start Menu**.

> **Peringatan Windows SmartScreen.** Windows mungkin menampilkan *"Windows protected your PC"* karena aplikasi ini belum ditandatangani sertifikat berbayar. Klik **More info → Run anyway**. Keaslian file bisa dicek dengan `SHA256SUMS.txt` di halaman rilis.

## Cara pakai

1. **Buka Pad Link di PC.** Jendela berisi QR akan muncul.
2. **Sambungkan HP ke Wi‑Fi yang sama** dengan PC.
3. **Scan QR pakai kamera HP**, lalu tekan **TEKAN UNTUK MULAI**. Layar HP akan masuk mode penuh dan berputar ke landscape.
4. **Main.** Untuk mengecek, tekan <kbd>Win</kbd>+<kbd>R</kbd>, lalu ketik `joy.cpl`. Controller Xbox akan muncul di daftar.

**Main bareng?** Setiap HP cukup scan QR yang sama, sampai 4 pemain.

**Firewall.** Saat pertama kali jalan, izinkan Pad Link di jaringan **Private**. Kalau HP tidak bisa tersambung:
- Klik **Izinkan firewall** di jendela Pad Link.
- Pastikan jaringan Wi‑Fi di Windows diset **Private**.

**Layar penuh di iPhone.** iOS tidak mengizinkan halaman web masuk mode layar penuh. Caranya:
1. Tekan **Share → Add to Home Screen**.
2. Buka Pad Link dari home screen.

iPhone juga tidak mengizinkan halaman web membuat HP bergetar, jadi yang tetap jalan hanya efek cahayanya.

### Gyro (perlu HTTPS)

Browser hanya memberi data sensor gerak ke halaman HTTPS. Karena itu Pad Link juga membuka HTTPS di port **8081**, dengan sertifikat yang dibuat oleh PC kamu sendiri.

1. **Buka mode HTTPS.** Di HP, tekan ⚙ → tab **Gyro** → pilih stik → **Buka mode HTTPS**.
   - Atau di jendela PC, pilih **Gyro (HTTPS)** lalu scan QR-nya.
2. **Terima peringatan sertifikat.** Pilih **Advanced → Proceed** (Chrome) atau **Show Details → visit this website** (Safari). Ini aman karena sertifikatnya dibuat oleh PC kamu sendiri.
3. **Khusus iPhone:** tekan **Izinkan sensor gerak**.
4. **Kalibrasi.** Pegang HP seperti saat main, lalu tekan **Kalibrasi**.

### Pengaturan di HP (ikon ⚙)

| Tab | Isi |
|---|---|
| **Stik & Layar** | Sensitivitas stik, deadzone, kompensasi deadzone game, *Layar kanan untuk lihat*, *Sembunyikan stik kanan*, tombol tengah ringkas |
| **Gyro** | Stik yang dikontrol, mode Bidik/Setir, sumbu horizontal, sensitivitas, balik arah, kalibrasi |
| **Efek** | Getaran, kekuatan getar, ambient light, kilau tombol, goyang layar, tes rumble |

## Cara kerja

```
 HP (browser)                            PC (Pad Link.exe)
┌──────────────────┐  WebSocket, LAN   ┌──────────────────────────┐      ┌──────────┐
│ web UI (HTML/JS) │ ── state 14 byte ─►│ server aiohttp            │─────►│ ViGEmBus │──► game (XInput)
│ sentuh · gyro    │ ◄── rumble JSON ── │ Xbox 360 virtual per slot │◄─────│  driver  │◄── rumble
└──────────────────┘                    └──────────────────────────┘      └──────────┘
```

- **UI ada di PC.** Halaman gamepad di-host oleh PC sendiri, jadi HP cukup punya browser.
- **Paket state** (`<BBHBBhhhh`):
  - Isinya: tipe, nomor urut, bit tombol (XUSB), LT, RT, LX, LY, RX, RY.
  - Dikirim setiap ada perubahan (maksimal sekitar 120 Hz), plus keepalive setiap 100 ms.
- **Failsafe.** Kalau selama 500 ms tidak ada paket masuk, semua input di-reset ke netral, jadi karakter tidak "lari sendiri".
- **Pairing.** Kodenya 6 karakter, disimpan di PC dan ikut di dalam QR. Tombol **Ganti kode** membuat kode baru.

## Kalau ada masalah

| Masalah | Solusi |
|---|---|
| HP tidak bisa membuka halaman | Cek apakah HP dan PC di Wi‑Fi yang sama, dan Wi‑Fi di Windows diset *Private*. Klik **Izinkan firewall**. Beberapa router punya fitur "AP/client isolation"; matikan fitur itu atau pakai jaringan lain. |
| Sudah tersambung tapi game tidak merespons | Di jendela PC harus tertulis **ViGEmBus aktif**. Cek juga di `joy.cpl`. Beberapa game hanya membaca controller pertama, jadi tutup aplikasi controller lain. |
| IP di QR salah (karena VPN atau VirtualBox) | Buat environment variable `PADLINK_IP=192.168.x.y` berisi IP Wi‑Fi PC, lalu buka ulang Pad Link. |
| Muncul "KODE SALAH" di HP | Scan ulang QR, atau ketik kode yang tampil di jendela PC. |
| Gyro tidak bergerak | Pakai mode HTTPS (lihat [Gyro](#gyro-perlu-https)). Beberapa HP murah memang tidak punya gyroscope. |
| HP tidak bergetar | iPhone memang tidak mendukung getaran dari halaman web. Di Android, pastikan HP tidak dalam mode senyap atau hemat baterai. |

Log, kode pairing, dan sertifikat tersimpan di `%LOCALAPPDATA%\PadLink`. Folder ini bisa dibuka lewat tombol **Folder data** di aplikasi.

## Menjalankan dari source code

```bash
git clone https://github.com/NixxyHorwitz/padlink.git
cd padlink
start.bat            # membuat .venv, install dependensi, lalu membuka aplikasi
```

<details>
<summary>Setup manual, mode console, dan cara build rilis</summary>

```bash
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\pythonw PadLink.pyw              # aplikasi desktop
.venv\Scripts\python server\main.py --sim      # server console, tanpa driver
```

Opsi untuk mode console: `--port 8080`, `--sim`, `--no-auth`, `--no-browser`, `-v`.

Build folder aplikasi dan zip (installer dibuat oleh CI memakai Inno Setup):

```bash
.venv\Scripts\pip install -r requirements-dev.txt
.venv\Scripts\python tools\build.py            # -> dist\PadLink, dist\PadLink-x.y.z-win64.zip
```

Setiap tag `vX.Y.Z` yang di-push akan menjalankan [`.github/workflows/release.yml`](.github/workflows/release.yml). Workflow itu membuat zip dan installer, lalu menerbitkannya sebagai GitHub Release. Screenshot di README dibuat ulang dengan `tools/screenshots.py`.

</details>

```
PadLink.pyw            pintu masuk aplikasi desktop (tanpa console)
server/
  gui.py               jendela desktop (Tkinter)
  main.py              server HTTP/WebSocket, pairing, failsafe, HTTPS
  controller.py        wrapper ViGEmBus (fallback ke mode simulasi)
  protocol.py          format paket
  paths.py             lokasi file aplikasi/data, versi
web/                   UI di HP: HTML/CSS/JS polos, tanpa framework
  controls.js          multi-touch → stik/tombol, touchpad kamera
  gyro.js              sensor gerak → stik
  fx.js                getaran + ambient light
  net.js               koneksi WebSocket, paket biner
installer/             script Inno Setup
tools/                 script build, ikon, dan screenshot
```

## Keamanan & privasi

- **Semua tetap di jaringan lokal.** Tidak ada akun, tidak ada analitik, dan aplikasi tidak memakai internet.
- **HP butuh kode pairing untuk tersambung.** Halaman debug `/pair` hanya bisa dibuka dari PC itu sendiri.
- **Sertifikat HTTPS dibuat dan disimpan hanya di PC kamu.**

## Kontribusi

Laporan bug dan ide fitur ditunggu di [Issues](https://github.com/NixxyHorwitz/padlink/issues). Kalau mau kirim kode, baca [CONTRIBUTING.md](CONTRIBUTING.md) dulu.

## Kredit

- [ViGEmBus](https://github.com/nefarius/ViGEmBus) oleh Nefarius: driver controller virtual (BSD‑3‑Clause)
- [vgamepad](https://github.com/yannbouteiller/vgamepad): binding Python (MIT)
- [aiohttp](https://github.com/aio-libs/aiohttp), [qrcode](https://github.com/lincolnloop/python-qrcode), [cryptography](https://github.com/pyca/cryptography)

Pad Link adalah proyek independen dan tidak berafiliasi dengan Microsoft. "Xbox" adalah merek dagang Microsoft Corporation.

## Lisensi

[MIT](LICENSE)
