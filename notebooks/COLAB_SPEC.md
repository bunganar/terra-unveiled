# Colab spec (from the user, 2026-12-11; source of truth for notebooks A and B)

PROMPT — Pindahkan semua render ke Google Colab GRATIS (salin semua ke Claude Code)
Laptop saya (Windows, GTX 1650) tidak boleh lagi menjalankan render apa pun. Semua pekerjaan berat dipindahkan ke Google Colab versi GRATIS. Laptop hanya dipakai untuk menulis kode, naskah, preview ringan, dan sinkronisasi Google Drive.
ROOT Drive: `/content/drive/MyDrive/TerraUnveiled/`. Isinya sama persis dengan folder project di laptop, disinkronkan lewat Google Drive for desktop.
1. Aturan biaya (wajib, tulis ke CLAUDE.md)

* Hanya layanan GRATIS. Jangan memakai atau menyarankan Colab Pro, RunPod, Vast.ai, render farm, API berbayar, atau Google service account.
* GPU yang dipakai hanya T4 gratis, dan hanya untuk tahap yang butuh GPU (Chatterbox, Blender).
* Tahap tanpa GPU (download footage, render Remotion) dijalankan di runtime CPU supaya kuota GPU tidak terpakai.
* Jangan mengandalkan background execution (fitur Pro). Saya akan membiarkan tab terbuka.
* Musik, footage, dan font hanya dari sumber gratis, public domain, atau CC.

2. Notebook A: `notebooks/A_gpu_tts.ipynb` (runtime: T4 GPU)
Cell 1, parameter (satu-satunya yang saya edit):

```python
EPISODE = "ep001"
TTS_ONLY = []      # contoh [3, 7] untuk regenerate paragraf tertentu
RUN_3D = False     # True hanya jika episode punya shot Blender
```

Isi notebook:

1. Cek awal: GPU CUDA aktif dan Drive ter-mount. Cek file wajib: `voice/voice_reference.wav`, `episodes/EPISODE/tts.txt`. Kalau GPU tidak ada, berhenti dengan pesan: "GPU T4 tidak tersedia, coba lagi beberapa jam lagi." Jangan fallback ke CPU.
2. TTS Chatterbox:
   * `pip install chatterbox-tts`, dengan wheel di-cache di `Drive/_cache/pip/`. Model juga di-cache di Drive.
   * Baca `tts.txt` (satu paragraf = satu chunk). Render ke `episodes/EPISODE/vo/NNN.wav`.
   * Gunakan exaggeration 0.4 dan cfg_weight 0.5.
   * Resume: lewati chunk yang sudah ada. `TTS_ONLY` hanya me-regenerate chunk yang disebut.
   * Simpan durasi tiap chunk ke `vo/durations.json` (dipakai Remotion untuk timing).
   * Tampilkan progres dan perkiraan sisa waktu.
3. Blender 3D (hanya jika `RUN_3D = True`):
   * Download Blender 5.3 Linux, di-cache di `Drive/_cache/blender/`.
   * Render headless lewat `render_shot.py` dengan CUDA, output PNG sequence ke Drive.
   * Resume: lewati frame yang sudah ada.

3. Notebook B: `notebooks/B_cpu_video.ipynb` (runtime: CPU, tanpa GPU)
Cell 1, parameter:

```python
EPISODE = "ep001"
RUN_FOOTAGE = True
RUN_VIDEO = True
REVISI = []        # contoh ["01:20", "03:05"]
```

Isi notebook:

1. Cek awal: Drive ter-mount. Cek file wajib: `shots.md`, `sources.md`, `vo/durations.json`. Kalau VO belum ada, berhenti dengan pesan: "Jalankan notebook A dulu."
2. Footage: jalankan `tools/download_footage.py`. Script membaca `sources.md`, menyimpan ke `library/footage/<kategori>/` di Drive, melewati file yang sudah ada, dan melaporkan yang gagal.
3. Video Remotion:
   * Install Node 20, Chrome headless shell, dan dependencies dari `remotion/package.json`. Cache `node_modules` di `Drive/_cache/node/`.
   * Copy footage, `vo/`, dan `music/` milik episode ke `/content/work`, karena disk lokal Colab lebih cepat dari Drive.
   * Render 1080p 30 fps dengan `--concurrency` sesuai jumlah CPU.
   * Render per potongan 1 menit ke `episodes/EPISODE/chunks/` di Drive. Resume: lewati potongan yang sudah ada.
   * Gabungkan dengan ffmpeg concat, normalisasi loudness ke -14 LUFS, lalu simpan ke `renders/EPISODE_final.mp4` di Drive.
   * `REVISI`: render ulang hanya potongan yang mencakup waktu tersebut, lalu gabungkan ulang.
4. QC otomatis: simpan still per beat ke `qc/`. Cek black frame, klip statis lebih dari 8 detik, dan audio clipping. Tulis hasilnya ke `qc/report.md`.

4. Berlaku untuk kedua notebook

* "Run all" harus berjalan tanpa edit apa pun selain Cell 1. Path tidak boleh di-hardcode, kecuali ROOT dan EPISODE.
* Semua output disimpan ke Drive, jangan ke `/content`, karena isi `/content` hilang saat sesi berakhir.
* Penanganan error:
   * Bungkus setiap tahap dengan try/except.
   * Kalau gagal, tulis `logs/colab_error.md` di Drive. Isinya: waktu, notebook, EPISODE, tahap, traceback lengkap, output `nvidia-smi`, versi Python/Node/Blender, dan daftar file wajib yang hilang.
   * Lalu berhenti dengan pesan: "Error di tahap X. Ketik 'cek error colab' di Claude Code." Jangan putuskan runtime.
* Jika semua sukses:
   * Hapus `colab_error.md` yang lama dan tulis `logs/colab_ok.md`.
   * Update `episodes/EPISODE/STATUS.md`.
   * Cell terakhir:

```python
from google.colab import drive, runtime
drive.flush_and_unmount()
runtime.unassign()
```

5. Update CLAUDE.md

* Semua render dijalankan di COLAB GRATIS. Laptop hanya untuk kode, naskah, dan preview ringan di Remotion Studio.
* Urutan per episode: naskah dan shot list (Claude Code) → notebook A (GPU) → notebook B (CPU) → review MP4 → revisi lewat `REVISI` di notebook B.
* Setelah naskah dan shot list selesai, selalu akhiri dengan instruksi: "Buka A_gpu_tts.ipynb, set EPISODE = ..., Run all. Setelah selesai, buka B_cpu_video.ipynb, Run all."
* Perintah "cek error colab": baca `logs/colab_error.md`, cari akar masalahnya pakai `systematic-debugging`, perbaiki notebook atau kode, jelaskan singkat dalam bahasa Indonesia, lalu suruh saya Run all lagi.
* Instruksi render lokal (`render_queue.bat`, `tools/tts.py` lokal, render Blender lokal) ditandai usang. Pindahkan filenya ke `_archive/`, jangan dihapus.

6. Selesai
Tampilkan ringkasan file yang dibuat, diubah, dan dipindah, lalu STOP. Jangan jalankan render apa pun di laptop.
