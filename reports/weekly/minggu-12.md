# Laporan Mingguan - Kelompok 10 - Minggu ke-12

**Fokus:** Cek Progress W12 / CP2 Data Readiness

**Periode:** [isi tanggal mulai–selesai]

**Status:** Kuning — dataset dan beberapa PR inti sudah masuk ke `develop`; dokumen kelayakan fitur, baseline regresi, jurnal target, dan rilis CP2 masih perlu dituntaskan sebelum cek dosen.

## 1. Target vs capaian

| Target minggu ini | Status | Capaian dan bukti |
|---|---|---|
| Menyelesaikan dataset final dan pipeline validasi CP2 | Selesai | [PR #78](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/78) merged ke `develop`: 594 baris raw, 581 baris warehouse, dan 509 baris `model_ready`. Pembagian data terbaru: 407 train / 102 test. PR melaporkan 22 unit test lulus. |
| Menambahkan pengujian endpoint prediksi | Selesai | [PR #81](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/81) merged; deskripsi PR melaporkan 7 tes endpoint berhasil. |
| Memperbaiki filter fasilitas dan visualisasi dashboard | Selesai | [PR #77](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/77) merged ke `main`; [PR #79](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/79) merged ke `develop`. PR #79 mencakup peningkatan visualisasi Faktor Harga Kos dan sinkronisasi fitur dashboard. |
| Memperbarui angka pada model card agar sesuai dataset final | Selesai | PR [#80](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/80) sempat berisi angka lama 485 baris (388 train / 97 test). Angka terbaru sudah diperbarui menjadi 509 (407 / 102) melalui [PR #82](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/82). |
| Menyusun kelayakan fitur dan baseline Linear/Ridge | Belum selesai | Esthefany menyiapkan `docs/kelayakan-fitur-cp2.md` dan `notebooks/04_baseline_regression.ipynb` di branch `develop-4`; target minimal dua commit biasa agar terlihat pada pemeriksaan `--no-merges`. |
| Melengkapi target jurnal | Belum selesai | Epelina melengkapi `paper/jurnal-target.md` sesuai Lampiran B, termasuk penerbit, tautan SINTA, scope, batas kata, gaya sitasi, dan dua contoh artikel. Draf pendahuluan bersifat tambahan bila sempat. |
| Menyiapkan rilis CP2 | Menunggu | Samuel merekap tautan PR di laporan ini, lalu meninjau merge `develop` ke `main` dan tag `v0.2-cp2` sebelum cek dosen. |

## 2. Kontribusi anggota

| Nama | Kontribusi / tindak lanjut | Tautan issue / PR | Jam kerja |
|---|---|---|---:|
| Samuel (@Samuga-14) | Mengirim dataset final dan pipeline CP2; menyiapkan rekap PR serta rilis `v0.2-cp2` | [PR #78](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/78) | [isi] |
| Esthefany (@esthefanysipahutar) | Membantu merge PR #81; lanjutkan dokumen kelayakan fitur dan notebook baseline dengan minimal dua commit biasa | [PR #81](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/81), `docs/kelayakan-fitur-cp2.md`, `notebooks/04_baseline_regression.ipynb` | [isi] |
| Epelina (@EpelinaPangaribuan) | Kontribusi visualisasi/dashboard masuk melalui PR #79; lengkapi target jurnal dan, bila sempat, draf pendahuluan | [PR #79](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/79), [PR #82](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/82), `paper/jurnal-target.md` | [isi] |
| Intan (@intansrg30) | Memperbarui model card dan menambahkan pengujian endpoint prediksi; pastikan angka terbaru tetap 509 / 407 / 102 | [PR #80](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/80), [PR #81](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/81), [PR #82](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/82) | [isi] |
| Novsiana (@NovsianaSilalahi) | Memperbaiki filter fasilitas; bantu review PR jurnal target dan cek data dictionary untuk #17 | [PR #77](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/77), `paper/jurnal-target.md`, [#17](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/17) | [isi] |

## 3. Metrik minggu ini

- **PR CP2 merged yang tercatat:** 6 — [#77](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/77), [#78](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/78), [#79](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/79), [#80](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/80), [#81](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/81), dan [#82](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/82). PR #77 ditargetkan ke `main`; pastikan perubahan tersebut juga tersedia di `develop`.
- **Dataset:** 594 raw → 581 warehouse → 509 `model_ready` (407 train / 102 test).
- **Pengujian yang dilaporkan:** 22 unit test pada PR #78; 7 tes endpoint prediksi pada PR #81.
- **Rilis `v0.2-cp2` dan merge `develop` → `main`:** [isi status dan tautan setelah dilakukan].
- **Commit biasa Esthefany minggu ini:** [isi jumlah; target minimal 2 untuk checklist `--no-merges`].

## 4. Progres jurnal

| Bagian | Penanggung jawab | Progres / keluaran |
|---|---|---|
| Target jurnal | Epelina | Lengkapi `paper/jurnal-target.md` sesuai Lampiran B: pilih jurnal SINTA 1–3 dan cantumkan penerbit, link SINTA, scope, batas kata, gaya sitasi, serta dua artikel contoh. Status: [isi]. |
| Draf pendahuluan | Epelina | Tambahan bila sempat; status dan tautan: [isi]. |
| Review target jurnal | Novsiana | Periksa kesesuaian isi dengan template dan beri review pada PR Epelina. Status: [isi]. |

## 5. Kendala dan bantuan yang dibutuhkan

- Pastikan semua dokumen dan notebook memakai angka dataset yang konsisten: **509 `model_ready`, 407 train, 102 test**. PR #80 sempat memakai split lama; versi yang dikoreksi tersedia pada PR #82.
- Agar terhitung pada pemeriksaan `--no-merges`, Esthefany perlu membuat minimal dua commit biasa dari akunnya sendiri sebelum membuka PR.
- Epelina perlu mengacu ke Lampiran B yang dibagikan dosen untuk melengkapi informasi jurnal; Novsiana membantu review.
- Status akhir merge `develop` ke `main` dan tag `v0.2-cp2` perlu dicatat dengan tautan commit/tag setelah dilakukan.
- PR #77 ditargetkan ke `main`, sedangkan target kerja yang disepakati adalah `develop`; pastikan perubahannya ikut terintegrasi pada branch `develop`.
- Semua PR diarahkan ke `develop`, reviewer ditetapkan sesuai pembagian, dan penggabungan dilakukan menggunakan **Create a merge commit**.

## 6. Rencana sebelum cek progress

| Nama | Tindakan berikutnya | Bukti yang dicantumkan |
|---|---|---|
| Esthefany | Tarik `develop` terbaru ke `develop-4`; buat dokumen kelayakan fitur dan notebook Linear/Ridge; buat minimal dua commit biasa; buka PR ke `develop` dan assign Intan sebagai reviewer | Tautan PR, dua commit, dokumen, notebook |
| Epelina | Lengkapi `paper/jurnal-target.md`; opsional mulai draf pendahuluan; push ke `develop-3` dan buka PR ke `develop` dengan Novsiana sebagai reviewer | Tautan PR dan file |
| Intan | Pastikan model card menunjukkan 509 / 407 / 102; bantu review dan merge PR Esthefany setelah siap | Tautan PR/review |
| Novsiana | Review dan bantu merge PR jurnal target; cek `docs/data-dictionary.md` untuk #17 | Tautan review atau commit |
| Samuel | Rekap PR minggu ini, verifikasi checklist CP2, merge `develop` ke `main`, dan pasang tag `v0.2-cp2` jika seluruh syarat siap | Tautan laporan, merge, dan tag |
