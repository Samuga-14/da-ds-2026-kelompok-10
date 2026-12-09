# Laporan Mingguan - Kelompok 10 - Minggu ke-13

## Catatan periode sebelumnya: CP2/W12 (Novsiana)

**Periode:** Belum dikonfirmasi

**Status:** Kuning

### 1. Target vs capaian

| Target | Status | Bukti |
|---|---|---|
| Integrasi dataset terbaru ke branch `develop` untuk persiapan Cek Progress W12 / CP2 Data Readiness | Selesai | PR #78 — dataset final; PR #81 |
| Menyelesaikan kontribusi PR #77 dan memasukkan commit Epelina ke `develop` | Selesai | PR #77; commit Epelina telah masuk ke `develop` |
| Melengkapi dokumen kelayakan fitur dan target `harga_bulanan_norm` untuk 509 baris `model_ready` | Belum dikonfirmasi; ditugaskan kepada Esthefany | `docs/kelayakan-fitur-cp2.md` — rencana branch `develop-4` |
| Menambahkan baseline regresi Linear dan Ridge untuk Issue #29 | Belum dikonfirmasi; ditugaskan kepada Esthefany | `notebooks/04_baseline_regression.ipynb`; Issue #29 |
| Melengkapi target jurnal sesuai template Lampiran B | Belum dikonfirmasi; ditugaskan kepada Epelina | `paper/jurnal-target.md`; PR direncanakan ke `develop` |
| Memutakhirkan angka model card dengan dataset terbaru | Belum dikonfirmasi; perlu diverifikasi sebelum merge | PR #80; Issue #16 |
| Menyiapkan tinjauan data dictionary | Belum dikonfirmasi; ditugaskan kepada Novsiana | Issue #17; `docs/data-dictionary.md` |
| Merapikan rekap PR, mengintegrasikan `develop` ke `main`, dan memasang tag CP2 | Belum dikonfirmasi; rencana Samuel | `reports/weekly/minggu-12.md`; tag `v0.2-cp2` |

### 2. Kontribusi anggota

| Nama | Tugas | Tautan commit/PR/issue | Jam kerja |
|---|---|---|---|
| Esthefany (@esthefanysipahutar) | Membantu review dan merge PR #81; ditugaskan menyiapkan dokumen kelayakan fitur dan notebook baseline regresi | PR #81; Issue #29 | Belum direkap |
| Epelina (@EpelinaPangaribuan) | Tiga commit minggu ini telah tercatat; commit masuk ke `develop`. Ditugaskan melengkapi target jurnal | PR #77; PR #79 (rencana); `paper/jurnal-target.md` | Belum direkap |
| Intan (@intansrg30) | Ditugaskan memeriksa dan memperbarui angka `model_card.md`, lalu membantu review PR Esthefany | PR #80; Issue #16; PR Esthefany (belum dibuat) | Belum direkap |
| Novsiana (@NovsianaSilalahi) | Ditugaskan membantu review PR target jurnal dan memeriksa data dictionary | PR #77; Issue #17 | Belum direkap |
| Samuel (@Samuga-14) | Ditugaskan merapikan rekap PR, mengintegrasikan `develop` ke `main`, dan memasang tag CP2 | `reports/weekly/minggu-12.md`; tag `v0.2-cp2` (rencana) | Belum direkap |

### 3. Metrik CP2/W12

- Epelina melaporkan 3 commit; jumlah total commit kelompok belum direkap.
- PR yang dilaporkan masuk ke `develop`: PR #78 dan #81; PR #77 juga dilaporkan telah masuk.
- Issue ditutup: belum dikonfirmasi.
- Metrik dataset yang dilaporkan untuk catatan CP2/W12: 594 raw, 581 baris di warehouse, dan 509 `model_ready` (407 train / 102 test). Angka ini merupakan catatan dataset pada periode tersebut dan tidak digabung dengan metrik CP3/W13 di bawah.

### 4. Progres jurnal dan dokumen CP2

| Bagian | Penanggung jawab | Progres |
|---|---|---|
| Target jurnal (penerbit, akreditasi SINTA, scope, batas kata, sitasi, dan contoh artikel) | Epelina | Belum dikonfirmasi |
| Draf pendahuluan | Epelina (opsional) | Belum dikonfirmasi |
| Dokumen kelayakan fitur CP2 | Esthefany | Belum dikonfirmasi |

### 5. Kendala dan bantuan CP2

- Sebagian item pada daftar tindak lanjut masih berupa penugasan; status penyelesaian dan tautan PR/commit final belum tersedia saat catatan ini dibuat.
- Angka 509 `model_ready` (407 train / 102 test) perlu disamakan pada dokumen kelayakan fitur dan model card sebelum Cek Progress.
- Periode, jam kerja per anggota, dan jumlah issue yang ditutup belum direkap.
- PR #79 masih memerlukan tindak lanjut PM; PR #80 perlu diverifikasi sebelum disetujui dan di-merge.

### 6. Rencana CP2/W12

| Nama | Rencana tugas | Issue |
|---|---|---|
| Esthefany | Selesaikan dokumen kelayakan fitur CP2 dan notebook baseline Linear/Ridge; ajukan PR ke `develop` dan minta review Intan | #29 |
| Epelina | Lengkapi `paper/jurnal-target.md`; bila memungkinkan mulai draf pendahuluan dan ajukan PR ke `develop` | — |
| Intan | Pastikan model card memakai 509 `model_ready` (407 train / 102 test); review PR Esthefany setelah tersedia | #16, #29 |
| Novsiana | Review PR target jurnal Epelina dan periksa kelengkapan data dictionary | #17 |
| Samuel | Rekap tautan PR, selesaikan tindak lanjut integrasi `develop` ke `main`, dan pasang tag `v0.2-cp2` setelah persetujuan tim | CP2 |

## Periode berikutnya: CP3/W13 (Epelina)

**Periode:** [isi tanggal mulai–selesai]

**Status:** Kuning — PR #85 sudah di-merge; progres issue CP3 lain perlu diperbarui berdasarkan pekerjaan aktual anggota.

**Catatan status:** Status issue diperiksa pada 04/12/2026. Issue yang masih terbuka di GitHub tidak otomatis berarti belum dikerjakan; tambahkan bukti progres sebelum laporan dikumpulkan.

### 1. Target vs capaian

| Target minggu ini | Status | Capaian dan bukti |
|---|---|---|
| Menyelesaikan analisis jarak dan tuning model pada PR #85 | Selesai | PR [#85](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/85) di-merge ke `develop` pada 03/12/2026. PR melaporkan analisis 581 baris valid, tuning 5-fold CV, dan 41/41 unit test lulus. |
| Preprocessing kategori, deduplikasi nama kos, dan fungsi dasar MLR | Perlu konfirmasi | Rincian target tercatat di issue [#87](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/87) dan [#29](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/29). Issue #87 masih terbuka; isi progres aktual dan tautan PR/commit. |
| Menyusun draf awal jurnal dan mengumpulkan referensi | Perlu konfirmasi | Target Introduction, Materials and Methods, dan 20 referensi ada di issue [#90](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/90). Isi jumlah referensi terkumpul serta tautan dokumen. |
| QA skala data dan analisis korelasi | Menunggu dependensi / konfirmasi | Issue [#16](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/16) dan [#88](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/88) dijadwalkan setelah preprocessing #87 tersedia. |
| Analisis deskriptif harga dan integrasi ke Dashboard v1 | Menunggu dependensi / konfirmasi | Target tercatat di issue [#89](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/89) dan [#19](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/19). |
| Analisis faktor harga serta eksperimen MLR | Menunggu dependensi / konfirmasi | Analisis faktor ada di issue [#20](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/20); eksperimen MLR dan residual ada di [#18](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/18), [#29](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/29), dan [#38](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/38). Pengerjaan utama #18 menunggu hasil preprocessing dan QA/korelasi. |

### 2. Kontribusi anggota

| Nama | Tugas / progres yang perlu dilaporkan | Tautan issue / PR | Jam kerja |
|---|---|---|---:|
| Samuel (@Samuga-14) | PR #85 telah di-merge; laporkan progres preprocessing dan fungsi dasar MLR | [PR #85](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/85), [#87](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/87), [#29](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/29) | [isi] |
| Intan (@intansrg30) | Laporkan QA skala data, kategori referensi, dan analisis matriks korelasi | [#16](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/16), [#88](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/88) | [isi] |
| Novsiana (@NovsianaSilalahi) | Laporkan analisis deskriptif harga dan progres visualisasi Dashboard | [#89](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/89), [#19](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/19) | [isi] |
| Epelina (@EpelinaPangaribuan) | Laporkan draf jurnal, referensi yang terkumpul, dan analisis faktor harga | [#90](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/90), [#20](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/20) | [isi] |
| Esthefany (@esthefanysipahutar) | Laporkan eksperimen MLR, interpretasi koefisien, grafik regresi, dan residual | [#18](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/18), [#29](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/29), [#38](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/38) | [isi] |

### 3. Metrik CP3/W13

- **PR di-merge:** 1 PR terverifikasi, yaitu [#85](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/85) (3 commits; menurut deskripsi PR, 13 file berubah).
- **Issue CP3 #87–#90 yang ditutup:** 0 saat pemeriksaan; issue masih terbuka.
- **Hasil model yang dilaporkan di PR #85:** Random Forest tuned, test R² = 0,7220 dan MAE = Rp71.459; baseline Linear Regression MAE = Rp87.697.
- **Pengujian:** 41/41 unit test lulus, sesuai laporan pada PR #85.
- Commit/PR/issue lain dan metrik model minggu ini: [tambahkan setelah konfirmasi anggota].

Metrik ini merujuk pada hasil yang dilaporkan di PR #85; jangan menggabungkannya dengan jumlah dataset CP2/W12 di bagian sebelumnya.

### 4. Progres jurnal

| Bagian naskah | Penanggung jawab | Target / progres minggu ini |
|---|---|---|
| Pengumpulan referensi | Semua anggota; kompilasi oleh Epelina | Target 4 referensi per anggota (20 total). Terkumpul: [isi] dari 20; tautan daftar: [isi]. |
| Introduction | Epelina | Target draf pertama; progres: [isi % atau ringkasan]; tautan: [isi]. |
| Materials and Methods | Epelina, dengan masukan anggota | Target draf pertama; progres: [isi % atau ringkasan]; tautan: [isi]. |
| Target jurnal dan gaya sitasi | Epelina | Progres: [isi]; tautan: [isi]. |

Rincian dan kriteria keluaran: issue [#90](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/90).

### 5. Kendala dan bantuan yang dibutuhkan

- **Dependensi data:** penyelesaian preprocessing #87 menjadi dasar QA/korelasi #16 dan #88, analisis deskriptif #89, serta analisis faktor harga #20.
- **Dependensi MLR:** eksperimen utama #18 memerlukan data siap-model dan hasil QA/korelasi; pastikan hasil preprocessing serta fitur kandidat tersedia sebelum modeling.
- **Kompilasi jurnal:** semua anggota perlu menyetor empat referensi lengkap agar target 20 referensi dapat dipenuhi.
- **Bukti progres:** tambahkan tautan commit/PR/dokumen dan jam kerja aktual pada tabel kontribusi sebelum laporan final.
- **Alur PR:** arahkan PR ke `develop`, pilih reviewer sesuai issue, dan gunakan **Create a merge commit**; jangan merge PR sendiri.

### 6. Rencana CP3/W13

| Nama | Rencana tugas | Issue |
|---|---|---|
| Samuel | Finalisasi preprocessing biner dan deduplikasi; siapkan fungsi dasar MLR setelah mengonfirmasi status #87 dan dependensinya | [#87](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/87), [#29](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/29) |
| Intan | Lanjut QA skala data, baseline `drop_first`, heatmap NxN, serta uji Chi-Square setelah data preprocessing tersedia | [#16](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/16), [#88](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/88) |
| Novsiana | Susun tabel/grafik harga menurut kecamatan, status penyewa, dan kategori penghuni; lanjutkan integrasi Dashboard | [#89](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/89), [#19](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/19) |
| Epelina | Kompilasi 20 referensi, lanjutkan Introduction dan Materials and Methods, serta analisis faktor yang memengaruhi harga | [#90](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/90), [#20](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/20) |
| Esthefany | Siapkan eksperimen MLR, interpretasi koefisien, visualisasi regresi, dan analisis residual setelah dependensi terpenuhi | [#18](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/18), [#29](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/29), [#38](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/38) |
