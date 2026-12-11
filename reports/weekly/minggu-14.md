# Laporan Mingguan — Kelompok 10 — Minggu ke-14

- **Proyek:** TobaKost Analytics & ML
- **Periode:** 5–11 Desember 2026 (WIB)
- **Status:** Kuning. Prototipe berjalan secara lokal. URL publik, uji pengguna, dan sinkronisasi evaluasi model masih menunggu finalisasi.

## 1. Target vs capaian

| Target | Status | Capaian dan bukti |
|---|---|---|
| Satukan ETL survei dan pencatatan kualitas | Selesai untuk pipeline lokal | Perbaikan kategori lantai dan entrypoint ETL masuk ke `develop`. [PR #110](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/110), [PR #120](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/120) |
| Lengkapi analisis deskriptif dan diagnostik | Sebagian | Analisis harga, jarak, keamanan, dan korelasi sudah tersedia. Tambahan integrasi analitik masih ditinjau. [PR #102](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/102), [#104](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/104), [#107](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/107), [#109](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/109), [#122](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/122) |
| Finalisasi model dan prototipe untuk rilis | Sebagian | Eksperimen empat model dan residual sudah masuk. Evaluasi Tab 9, model card, URL publik, dan UAT masih perlu diselesaikan. [PR #106](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/106), [#111](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/111), [#113](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/113), [#58](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/58), [#115](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/115) |
| Kompilasi paket pengumpulan | Sebagian | Draf laporan akhir sudah diajukan. Naskah jurnal dan rilis final masih dikerjakan. [PR #121](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/121), [#59](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/59), [#119](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/119) |

## 2. Kontribusi anggota

| Anggota | Kontribusi | Bukti |
|---|---|---|
| Samuel Bona Tua Hutagaol | Menyelaraskan kategori lantai, log ETL, dan Tab Warehouse. | [PR #110](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/110), [#120](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/120) |
| Intan Sonia Siregar | Menyiapkan Render dan health check, serta mengerjakan matriks korelasi dan uji Chi-kuadrat. | [PR #100](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/100), [#105](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/105), [#107](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/107) |
| Epelina Pangaribuan | Membuat grafik interaktif jarak dan analisis keamanan serta parkir, menyeleksi referensi, dan mengajukan draf laporan akhir. | [PR #102](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/102), [#104](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/104), [#108](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/108), [#121](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/121) |
| Esthefany Christin Sipahutar | Memperbaiki fitur CCTV serta menyiapkan eksperimen MLR, perbandingan empat model, dan analisis residual. | [PR #103](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/103), [#106](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/106) |
| Novsiana Silalahi | Menggabungkan analisis deskriptif tarif dan mengajukan integrasi analitik status penyewa dan kecamatan. | [PR #109](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/109), [#122](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/122) |

Estimasi jam kerja per anggota menunggu rekap logbook.

## 3. Metrik minggu ini

- **Aktivitas:** 24 commit non-merge terintegrasi ke `develop`; di tingkat repo, 19 PR digabung dan 10 issue ditutup selama periode laporan. [Riwayat commit](https://github.com/Samuga-14/da-ds-2026-kelompok-10/commits/develop/) · [PR digabung](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pulls?q=is%3Apr+is%3Amerged+merged%3A2026-12-04T17%3A00%3A00Z..2026-12-11T16%3A59%3A59Z) · [Issue ditutup](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues?q=is%3Aissue+is%3Aclosed+closed%3A2026-12-04T17%3A00%3A00Z..2026-12-11T16%3A59%3A59Z)
- **Data:** 594 baris mentah, 569 staging, 557 lolos analisis, dan 523 siap model (418 latih, 105 uji). Verifikasi lokal untuk versi integrasi mencatat **88/88 tes Python** dan **29/29 tes frontend** lulus. [Laporan kualitas](../../docs/laporan-kualitas-data.md) · [PR #120](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/120)
- **Model produksi:** Random Forest 21 fitur memperoleh MAE uji **Rp69.786/bulan** dan R² **0,6749**. Eksperimen penelitian 40 fitur memperoleh MAE uji Random Forest **Rp63.046/bulan**. [Metrik produksi](../../models/tuning_report.json) · [Laporan eksperimen](../../docs/laporan-multiple-linear-regression.md)

## 4. Progres jurnal

Tabel evaluasi dan grafik residual tersedia sebagai bahan bagian Hasil dan Pembahasan. Daftar pustaka memuat 14 entri, termasuk satu artikel yang ditarik dan dikeluarkan dari sitasi. Lembar target serta persentase penyelesaian naskah masih perlu dikonfirmasi. [Daftar referensi](../../referensi/README.md) · [Lembar target](../../paper/jurnal-target.md) · [#90](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/90) · [#114](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/114)

## 5. Kendala dan rencana finalisasi

| Anggota | Tindak lanjut sebelum pengumpulan |
|---|---|
| Samuel | Selaraskan laporan akhir dengan bukti terbaru dan koordinasikan QA, review, serta rilis. [#118](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/118), [#119](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/119) |
| Intan | Verifikasi URL publik, health check, dan prediksi Render. URL menjadi syarat memulai UAT. [#58](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/58) |
| Epelina | Finalisasi draf laporan dan verifikasi jurnal target beserta sumber ilmiah. [PR #121](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/121), [#59](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/59) |
| Esthefany | Gunakan data uji yang benar di Tab 9, sinkronkan model card, dan rekap UAT setelah URL aktif. [#111](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/111), [#113](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/113), [#115](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/115) |
| Novsiana | Ganti snapshot 600 baris, periksa pembanding KPI, dan uji visual desktop serta mobile sebelum UI freeze. [#116](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/116), [#117](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/117) |
