# 🌌 NebulaHeart 3D

NebulaHeart 3D adalah aplikasi visualisasi 3D real-time yang menggabungkan webcam gesture, partikel dinamis, dan efek ruang kosmik. Proyek ini telah diadaptasi secara personal oleh Aii untuk Ade dengan identitas visual yang lebih unik dan nuansa neon yang berbeda dari versi aslinya.

## ✨ Fitur yang Disesuaikan

- Gestur tangan berbasis webcam melalui MediaPipe
- Mode visual unik:
  - Mode 1: nebula ungu-cyan yang berputar
  - Mode 2: formasi Saturnus 3D
  - Mode 3: teks custom AII ♥ ADE
  - Mode 4: hati crimson berdenyut
  - Mode 5: aurora swirl baru dengan gestur 3 jari
- Watermark sederhana di pojok kiri bawah: Made by Aii for Ade
- Judul jendela aplikasi: NEBULAHEART 3D - Crafted by Aii for Ade
- Jendela AI diperbesar menjadi 1280x800, sementara preview kamera diperkecil menjadi 360x270

## 🧰 Teknologi yang Digunakan

- Python 3.11
- Pygame
- PyOpenGL
- OpenCV
- MediaPipe
- NumPy 1.26.4

## 🛠️ Installasi di Windows

1. Buka Anaconda Prompt atau terminal Windows.
2. Buat environment baru:
   ```powershell
   conda create -n space_gesture python=3.11 -y
   conda activate space_gesture
   ```
3. Masuk ke folder proyek:
   ```powershell
   cd F:\Projects\Python\NebulaHeart-3D
   ```
4. Install dependency:
   ```powershell
   pip install -r requirement.txt
   ```
5. Jalankan aplikasi:
   ```powershell
   python index.py
   ```

## 🎛️ Kontrol Gestur

- Tangan terbuka: mode nebula
- 1 jari telunjuk: mode Saturnus 3D
- Peace sign (2 jari): mode teks AII ♥ ADE
- 3 jari (telunjuk + tengah + manis): mode aurora swirl
- Kepalan / genggaman: mode hati crimson

## 📝 Catatan

Proyek ini dibuat untuk pengalaman visual personal dan tidak dimaksudkan untuk menyalin identitas visual proyek asal secara mentah. Kode telah diadaptasi dengan struktur dan estetika baru yang lebih khas untuk Aii dan Ade.
