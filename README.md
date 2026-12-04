# RIKYPEE Auto Random Video Editor

Editor otomatis berbasis Python + FFmpeg untuk menyusun video panjang menjadi montage acak yang dibisukan.

## Konfigurasi default

| Parameter | Nilai |
|---|---:|
| Durasi setiap klip | 3 detik |
| Durasi hasil | 30 menit |
| Jumlah klip | 600 |
| Resolusi | 1920 × 1080 (1080p) |
| Frame rate | 30 FPS |
| Audio | Mute / tanpa audio |
| Pengacakan | Seimbang antar-sumber |

## Cara kerja

1. Setiap video sumber dinormalisasi ke 1080p, 30 FPS, H.264, dan tanpa audio.
2. Video dipecah menjadi segmen berdurasi 3 detik.
3. Segmen yang tidak utuh di bagian akhir sumber dibuang.
4. Sistem mengambil 600 klip dengan pola round-robin acak agar sumber video lebih merata.
5. FFmpeg menggabungkan klip menjadi satu MP4 berdurasi target 30 menit.
6. Laporan proses dibuat di `output/render-report.json`.

## Menjalankan melalui GitHub Actions

Workflow: **Actions → Render Random Montage → Run workflow**.

### 1. Siapkan video sumber

- Buat GitHub Release pada repository ini.
- Beri tag, misalnya `source-v1`.
- Lampirkan file video sebagai Release assets: MP4, MOV, MKV, AVI, WEBM, atau M4V.
- Untuk mode satu video, lampirkan satu file. Untuk mode banyak video, lampirkan beberapa file sekaligus.
- Jangan memasukkan video sumber ke Git commit.

### 2. Jalankan render

1. Buka tab **Actions**.
2. Pilih **Render Random Montage**.
3. Tekan **Run workflow**.
4. Isi `release_tag` sesuai tag Release, misalnya `source-v1`.
5. `shuffle_seed` boleh dikosongkan. Isi angka jika ingin pengacakan yang dapat diulang.
6. Jalankan workflow dan tunggu sampai selesai.

### 3. Ambil hasil

Jika workflow berhasil, buka ringkasan run dan unduh artifact bernama `rikypee-random-montage`. Di dalamnya terdapat MP4 dan laporan JSON.

## Menjalankan secara lokal

Persyaratan: Python 3.10+ serta FFmpeg dan FFprobe yang tersedia di PATH.

Letakkan video di folder `input/`, lalu jalankan:

```bash
python src/editor.py
```

Opsi seed:

```bash
python src/editor.py --seed 12345
```

## Catatan penting

- GitHub Actions memakai runner sementara yang disediakan GitHub. Ini bukan VPS atau penyimpanan cloud pihak ketiga, tetapi proses render tetap berjalan pada komputer runner GitHub, bukan langsung di HP.
- Batas waktu job dikonfigurasi 6 jam. Kuota Actions, kapasitas disk, batas ukuran artifact, dan retensi tetap mengikuti kebijakan serta paket akun GitHub.
- File video besar dapat membuat hasil MP4 terlalu besar untuk artifact. Periksa batas artifact GitHub sebelum render sumber berukuran besar.
- Video sumber harus memiliki total materi yang cukup untuk menghasilkan 600 segmen utuh. Jika tidak cukup, proses akan berhenti dengan pesan error.
- Render pertama belum dianggap tervalidasi sampai workflow dijalankan dengan video uji dan hasilnya diperiksa.

## Struktur proyek

- `src/editor.py` — mesin pemrosesan video.
- `.github/workflows/render.yml` — workflow render manual.
- `.gitignore` — mengecualikan input, file sementara, dan output dari Git.
