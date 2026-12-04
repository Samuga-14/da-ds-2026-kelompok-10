# Laporan Mingguan - Kelompok 10 - Minggu ke-13

**Periode:** [isi tanggal mulai–selesai]

**Status:** Kuning — PR #85 sudah di-merge; progres issue CP3 lain perlu diperbarui berdasarkan pekerjaan aktual anggota.

**Catatan status:** Status issue diperiksa pada 04/12/2026. Issue yang masih terbuka di GitHub tidak otomatis berarti belum dikerjakan; tambahkan bukti progres sebelum laporan dikumpulkan.

## 1. Target vs capaian

| Target minggu ini | Status | Capaian dan bukti |
|---|---|---|
| Menyelesaikan analisis jarak dan tuning model pada PR #85 | Selesai | PR [#85](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/85) di-merge ke `develop` pada 03/12/2026. PR melaporkan analisis 581 baris valid, tuning 5-fold CV, dan 41/41 unit test lulus. |
| Preprocessing kategori, deduplikasi nama kos, dan fungsi dasar MLR | Perlu konfirmasi | Rincian target tercatat di issue [#87](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/87) dan [#29](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/29). Issue #87 masih terbuka; isi progres aktual dan tautan PR/commit. |
| Menyusun draf awal jurnal dan mengumpulkan referensi | Perlu konfirmasi | Target Introduction, Materials and Methods, dan 20 referensi ada di issue [#90](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/90). Isi jumlah referensi terkumpul serta tautan dokumen. |
| QA skala data dan analisis korelasi | Menunggu dependensi / konfirmasi | Issue [#16](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/16) dan [#88](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/88) dijadwalkan setelah preprocessing #87 tersedia. |
| Analisis deskriptif harga dan integrasi ke Dashboard v1 | Menunggu dependensi / konfirmasi | Target tercatat di issue [#89](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/89) dan [#19](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/19). |
| Analisis faktor harga serta eksperimen MLR | Menunggu dependensi / konfirmasi | Analisis faktor ada di issue [#20](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/20); eksperimen MLR dan residual ada di [#18](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/18), [#29](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/29), dan [#38](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/38). Pengerjaan utama #18 menunggu hasil preprocessing dan QA/korelasi. |

## 2. Kontribusi anggota

| Nama | Tugas / progres yang perlu dilaporkan | Tautan issue / PR | Jam kerja |
|---|---|---|---:|
| Samuel (@Samuga-14) | PR #85 telah di-merge; laporkan progres preprocessing dan fungsi dasar MLR | [PR #85](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/85), [#87](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/87), [#29](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/29) | [isi] |
| Intan (@intansrg30) | Laporkan QA skala data, kategori referensi, dan analisis matriks korelasi | [#16](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/16), [#88](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/88) | [isi] |
| Novsiana (@NovsianaSilalahi) | Laporkan analisis deskriptif harga dan progres visualisasi Dashboard | [#89](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/89), [#19](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/19) | [isi] |
| Epelina (@EpelinaPangaribuan) | Laporkan draf jurnal, referensi yang terkumpul, dan analisis faktor harga | [#90](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/90), [#20](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/20) | [isi] |
| Esthefany (@esthefanysipahutar) | Laporkan eksperimen MLR, interpretasi koefisien, grafik regresi, dan residual | [#18](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/18), [#29](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/29), [#38](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/38) | [isi] |

## 3. Metrik minggu ini

- **PR di-merge:** 1 PR terverifikasi, yaitu [#85](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/85) (3 commits; menurut deskripsi PR, 13 file berubah).
- **Issue CP3 #87–#90 yang ditutup:** 0 saat pemeriksaan; issue masih terbuka.
- **Hasil model yang dilaporkan di PR #85:** Random Forest tuned, test R² = 0,7220 dan MAE = Rp71.459; baseline Linear Regression MAE = Rp87.697.
- **Pengujian:** 41/41 unit test lulus, sesuai laporan pada PR #85.
- **Commit/PR/issue lain dan metrik model minggu ini:** [tambahkan setelah konfirmasi anggota].

## 4. Progres jurnal

| Bagian naskah | Penanggung jawab | Target / progres minggu ini |
|---|---|---|
| Pengumpulan referensi | Semua anggota; kompilasi oleh Epelina | Target 4 referensi per anggota (20 total). Terkumpul: [isi] dari 20; tautan daftar: [isi]. |
| Introduction | Epelina | Target draf pertama; progres: [isi % atau ringkasan]; tautan: [isi]. |
| Materials and Methods | Epelina, dengan masukan anggota | Target draf pertama; progres: [isi % atau ringkasan]; tautan: [isi]. |
| Target jurnal dan gaya sitasi | Epelina | Progres: [isi]; tautan: [isi]. |

Rincian dan kriteria keluaran: issue [#90](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/90).

## 5. Kendala dan bantuan yang dibutuhkan

- **Dependensi data:** penyelesaian preprocessing #87 menjadi dasar QA/korelasi #16 dan #88, analisis deskriptif #89, serta analisis faktor harga #20.
- **Dependensi MLR:** eksperimen utama #18 memerlukan data siap-model dan hasil QA/korelasi; pastikan hasil preprocessing serta fitur kandidat tersedia sebelum modeling.
- **Kompilasi jurnal:** semua anggota perlu menyetor empat referensi lengkap agar target 20 referensi dapat dipenuhi.
- **Bukti progres:** tambahkan tautan commit/PR/dokumen dan jam kerja aktual pada tabel kontribusi sebelum laporan final.
- **Alur PR:** arahkan PR ke `develop`, pilih reviewer sesuai issue, dan gunakan **Create a merge commit**; jangan merge PR sendiri.

## 6. Rencana minggu depan

| Nama | Rencana tugas | Issue |
|---|---|---|
| Samuel | Finalisasi preprocessing biner dan deduplikasi; siapkan fungsi dasar MLR setelah mengonfirmasi status #87 dan dependensinya | [#87](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/87), [#29](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/29) |
| Intan | Lanjut QA skala data, baseline `drop_first`, heatmap NxN, serta uji Chi-Square setelah data preprocessing tersedia | [#16](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/16), [#88](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/88) |
| Novsiana | Susun tabel/grafik harga menurut kecamatan, status penyewa, dan kategori penghuni; lanjutkan integrasi Dashboard | [#89](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/89), [#19](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/19) |
| Epelina | Kompilasi 20 referensi, lanjutkan Introduction dan Materials and Methods, serta analisis faktor yang memengaruhi harga | [#90](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/90), [#20](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/20) |
| Esthefany | Siapkan eksperimen MLR, interpretasi koefisien, visualisasi regresi, dan analisis residual setelah dependensi terpenuhi | [#18](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/18), [#29](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/29), [#38](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/38) |
