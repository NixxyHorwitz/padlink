# Panduan Pad Link (Bahasa Indonesia)

Pad Link mengubah HP jadi **controller Xbox** untuk PC Windows lewat Wi‑Fi. Di HP tidak perlu install aplikasi apa pun, cukup browser. Game di PC akan membacanya sebagai controller Xbox 360 asli.

![Pad Link](screenshots/pad.png)

## 1. Pasang di PC (sekali saja)

1. Buka halaman [Releases](https://github.com/NixxyHorwitz/padlink/releases/latest) dan unduh **`PadLink-…-setup.exe`**.
2. Jalankan installer-nya.
   - Tidak perlu admin karena Pad Link hanya dipasang untuk akun Windows kamu.
   - Biarkan **"Pasang driver ViGEmBus"** tetap dicentang, lalu setujui installer driver yang muncul.
3. Kalau Windows menampilkan *"Windows protected your PC"*, klik **More info → Run anyway**. Peringatan ini muncul karena aplikasi belum ditandatangani sertifikat berbayar.

Mau versi tanpa install? Unduh **`PadLink-…-win64.zip`**, ekstrak, lalu jalankan `PadLink.exe`. Kalau tertulis *ViGEmBus belum terpasang*, klik **Pasang driver**.

## 2. Main

1. Tekan <kbd>Win</kbd>, ketik **Pad Link**, lalu Enter. Jendela berisi QR akan muncul.

   <img src="screenshots/desktop-app.png" width="280" alt="Jendela Pad Link">

2. Sambungkan HP ke **Wi‑Fi yang sama** dengan PC.
3. Scan QR pakai kamera HP, lalu tekan **TEKAN UNTUK MULAI**.
4. Selesai. Kotak pemain di jendela PC akan menyala (P1, P2, dan seterusnya).

Untuk mengecek, tekan <kbd>Win</kbd>+<kbd>R</kbd>, ketik `joy.cpl`, lalu Enter. Controller Xbox akan muncul di daftar.

**Main berdua atau lebih?** Setiap HP cukup scan QR yang sama. Maksimal 4 pemain.

## 3. Pengaturan di HP (ikon ⚙)

![Pengaturan](screenshots/settings-stik.png)

| Tab | Isi |
|---|---|
| **Stik & Layar** | Sensitivitas stik, deadzone, kompensasi deadzone game, *Layar kanan untuk lihat* (touchpad kamera), *Sembunyikan stik kanan*, tata letak ringkas |
| **Gyro** | Gyro ke stik kiri atau kanan, mode Bidik/Setir, sensitivitas, balik arah, kalibrasi |
| **Efek** | Getaran, kekuatan getar, ambient light, kilau tombol, goyang layar, tes rumble |

Setelah mengubah pengaturan, tekan **Simpan**. Kalau panel ditutup tanpa menyimpan, perubahan akan dibatalkan.

### Gyro

Browser hanya mau memberi data sensor gerak ke halaman **HTTPS**:

1. Di tab **Gyro**, pilih stik yang mau dikontrol, lalu tekan **Buka mode HTTPS**.
2. Akan muncul peringatan sertifikat. Pilih **Advanced → Proceed** (Chrome) atau **Show Details → visit this website** (Safari). Ini aman karena sertifikatnya dibuat oleh PC kamu sendiri.
3. Pegang HP seperti saat main, lalu tekan **Kalibrasi**.

## 4. Kalau ada masalah

| Masalah | Solusi |
|---|---|
| HP tidak bisa membuka halaman | Pastikan HP dan PC di Wi‑Fi yang sama. Klik **Izinkan firewall** di jendela Pad Link, lalu pastikan jaringan Wi‑Fi di Windows diset **Private**. |
| Sudah tersambung tapi game tidak merespons | Di jendela PC harus tertulis **ViGEmBus aktif**. Kalau belum, klik **Pasang driver** lalu restart PC kalau diminta. |
| IP di QR salah (karena VPN atau VirtualBox) | Buat environment variable `PADLINK_IP` berisi IP Wi‑Fi PC, lalu buka ulang Pad Link. |
| Tulisan "KODE SALAH" di HP | Scan ulang QR, atau ketik kode yang tampil di jendela PC. |
| iPhone tidak bergetar | iPhone memang tidak mengizinkan halaman web bergetar. Efek cahaya tetap jalan. |
| iPhone tidak bisa layar penuh | Tekan **Share → Add to Home Screen**, lalu buka Pad Link dari home screen. |
