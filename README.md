# RIKYPEE AI Drama Studio

Repository ini dialihkan dari **RIKYPEE Auto Random Video Editor** menjadi fondasi produksi **drama AI realistis**.

## Konfigurasi studio

| Parameter | Target |
|---|---|
| Visual | Photorealistic cinematic |
| Metode | Full-AI pipeline |
| Durasi episode | 60–90 detik |
| Format | Vertical 9:16 |
| Resolusi | 1080 × 1920 |
| Frame rate | 30 FPS |
| Output | MP4 / H.264 |
| Bahasa utama | Indonesia |
| Orkestrasi | GitHub Actions |

## Status implementasi

- [x] Konfigurasi studio v1.0
- [x] Workflow GitHub Actions untuk produksi/render episode
- [x] Renderer FFmpeg 9:16 dengan validasi durasi
- [x] Dukungan voice track, musik, dan subtitle sidecar
- [ ] Story/script generation provider
- [ ] Character reference & image generation provider
- [ ] AI video generation provider
- [ ] Voice generation dan lip-sync provider
- [ ] Automated visual continuity review

**Catatan:** GitHub Actions adalah orkestrator dan mesin rendering, bukan model generatif. Full-AI generation membutuhkan API provider eksternal dan GitHub Secrets. Belum ada provider atau layanan berbayar yang diaktifkan.

## Menjalankan render

1. Buat GitHub Release pada repository ini.
2. Lampirkan aset episode: `scene-01.mp4`, `scene-02.mp4`, dan seterusnya. Urutan mengikuti nama file.
3. Opsional: lampirkan `voice.wav`, `music.mp3`, dan `subtitles.srt`.
4. Buka **Actions → RIKYPEE AI Drama Production → Run workflow**.
5. Masukkan tag Release, judul episode, durasi minimum 60 dan maksimum 90 detik.
6. Unduh artifact MP4 setelah workflow berhasil.

Detail pipeline: [docs/AI-PIPELINE.md](docs/AI-PIPELINE.md).

## Legacy
Mesin Auto Random Video Editor lama masih disimpan di `src/editor.py` dan workflow `render.yml` pada branch ini sebagai arsip kompatibilitas. Branch `main` tidak diubah.
