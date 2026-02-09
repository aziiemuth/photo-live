# Motion Photo Creator for Tecno

**Create Motion Photos (Live Photos) that work on both Android Gallery and TikTok!**

Khusus untuk HP **Tecno** (Transsion)

By **Athiief**

---

## ✨ Features

- ✅ Motion Photo works in Android Gallery (15+ detik)
- ✅ TikTok mendeteksi sebagai Live Photo
- ✅ Foto sampul/thumbnail dari video input
- ✅ Kualitas tinggi (CRF 18, preset slow)
- ✅ Interactive menu untuk memilih video
- ✅ Custom nama output

---

## 📋 Requirements

### Python

- **Python 3.8** atau lebih baru
- Download: https://www.python.org/downloads/

Tidak perlu install library tambahan (hanya menggunakan library bawaan Python).

### FFmpeg

FFmpeg diperlukan untuk memproses video.

**Cara Install (Windows):**

**Opsi 1: Winget (Recommended)**

```powershell
winget install FFmpeg
```

**Opsi 2: Chocolatey**

```powershell
choco install ffmpeg
```

**Opsi 3: Manual Download**

1. Download dari https://ffmpeg.org/download.html
2. Extract ke folder (misal: `C:\ffmpeg`)
3. Tambahkan `C:\ffmpeg\bin` ke Environment Variable PATH

**Verifikasi instalasi:**

```powershell
ffmpeg -version
ffprobe -version
```

Jika muncul versi FFmpeg, berarti sudah terinstall dengan benar.

---

## 🚀 Cara Pakai

### 1. Taruh Video Input

Taruh video yang ingin dijadikan Motion Photo ke folder `input_videos/`

Format yang didukung: `.mp4`, `.mov`, `.avi`, `.mkv`

### 2. Jalankan Script

```bash
python main.py
```

### 3. Pilih Video

```
============================================================
         MOTION PHOTO CREATOR FOR TECNO
           Compatible with TikTok
                 by Athiief
============================================================

📹 Video tersedia:
----------------------------------------
  [1] video1.mp4 (5.2 MB)
  [2] video2.mp4 (3.8 MB)
----------------------------------------
  [A] Proses semua video
  [Q] Keluar

Pilih nomor video atau opsi: 1
```

### 4. Beri Nama Output (Opsional)

```
Nama output [video1]: foto_keren
```

Hasil akan disimpan sebagai `MVIMG_foto_keren.jpg`

### 5. Transfer ke HP

Transfer file dari folder `output_motionphotos/` ke HP Tecno.

---

## 📁 Struktur Folder

```
Live Photo/
├── main.py              # Script utama
├── README.md            # Dokumentasi
├── input_videos/        # Taruh video di sini
│   ├── video1.mp4
│   └── video2.mov
└── output_motionphotos/ # Hasil Motion Photo
    └── MVIMG_*.jpg
```

---

## ⚙️ Konfigurasi

Edit variabel di `main.py`:

| Variable         | Default             | Keterangan                       |
| ---------------- | ------------------- | -------------------------------- |
| `VIDEO_DURATION` | 15                  | Durasi video dalam detik         |
| `FRAME_POSITION` | 0.5                 | Posisi frame foto (0.5 = tengah) |
| `INPUT_DIR`      | input_videos        | Folder input                     |
| `OUTPUT_DIR`     | output_motionphotos | Folder output                    |

---

## ❓ FAQ

**Q: Apakah bisa untuk HP selain Tecno?**

A: Script ini dioptimalkan untuk HP Tecno (Transsion). Untuk HP brand lain mungkin perlu modifikasi metadata XMP.

**Q: Galeri tidak mendeteksi Motion Photo?**

A: Pastikan video input valid dan tidak corrupt.

**Q: TikTok tidak menampilkan ikon Live?**

A: Fitur ini hanya bekerja di HP Tecno. Untuk HP brand lain, format metadata berbeda.

**Q: Berapa durasi maksimal?**

A: Tidak ada batas teknis, tapi untuk TikTok sebaiknya 3-15 detik.

---

## 📝 License

MIT License - Free to use and modify.

---

Made with ❤️ by **Athiief**
