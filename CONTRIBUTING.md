# Kontribusi

Terima kasih sudah mau bantu! Pad Link sengaja dibuat kecil: HTML/CSS/JS polos di HP dan
aplikasi Python kecil di PC. Jadi tolong hindari menambah dependensi baru kalau tidak perlu.

1. Jalankan `start.bat` untuk menyiapkan `.venv` dan membuka aplikasi.
   - Untuk mengerjakan UI tanpa driver, jalankan `.venv\Scripts\python server\main.py --sim --no-auth`.
   - Lalu buka `http://<ip-pc>:8080` di HP, atau di browser desktop dengan emulasi perangkat 844×390.
2. Kalau mengubah input atau getaran, tes di HP sungguhan. Timing sentuhan jari beda jauh dengan mouse.
3. Teks UI pakai Bahasa Indonesia.
4. Buka pull request yang menjelaskan apa yang diubah dan bagaimana kamu mengetesnya.

**Rilis:**
1. Naikkan `VERSION` di `server/paths.py`.
2. Tambahkan catatan di `CHANGELOG.md`.
3. Push tag `vX.Y.Z`.
