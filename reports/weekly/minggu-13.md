# Laporan Minggu 13

# Laporan Mingguan - Kelompok 10 - Minggu ke-13
Periode : Belum dikonfirmasi
Status  : Kuning

## 1. Target vs capaian
| Target minggu ini | Status (selesai/sebagian/belum) | Bukti |
|---|---|---|
| Integrasi dataset terbaru ke branch `develop` untuk persiapan Cek Progress W12 / CP2 Data Readiness | Selesai | PR #78 — dataset final; PR #81 |
| Menyelesaikan kontribusi PR #77 dan memasukkan commit Epelina ke `develop` | Selesai | PR #77; commit Epelina telah masuk ke `develop` |
| Melengkapi dokumen kelayakan fitur dan target `harga_bulanan_norm` untuk 509 baris `model_ready` | Belum dikonfirmasi; ditugaskan kepada Esthefany | `docs/kelayakan-fitur-cp2.md` — rencana branch `develop-4` |
| Menambahkan baseline regresi Linear dan Ridge untuk Issue #29 | Belum dikonfirmasi; ditugaskan kepada Esthefany | `notebooks/04_baseline_regression.ipynb`; Issue #29 |
| Melengkapi target jurnal sesuai template Lampiran B | Belum dikonfirmasi; ditugaskan kepada Epelina | `paper/jurnal-target.md`; PR direncanakan ke `develop` |
| Memutakhirkan angka model card dengan dataset terbaru | Belum dikonfirmasi; perlu diverifikasi sebelum merge | PR #80; Issue #16 |
| Menyiapkan tinjauan data dictionary | Belum dikonfirmasi; ditugaskan kepada Novsiana | Issue #17; `docs/data-dictionary.md` |
| Merapikan rekap PR, mengintegrasikan `develop` ke `main`, dan memasang tag CP2 | Belum dikonfirmasi; rencana Samuel | `reports/weekly/minggu-12.md`; tag `v0.2-cp2` |

## 2. Kontribusi anggota
| Nama | Tugas | Tautan commit/PR/issue | Jam kerja |
|---|---|---|---|
| Esthefany (@esthefanysipahutar) | Membantu review dan merge PR #81; ditugaskan menyiapkan dokumen kelayakan fitur dan notebook baseline regresi | PR #81; Issue #29 | Belum direkap |
| Epelina (@EpelinaPangaribuan) | Tiga commit minggu ini telah tercatat; commit masuk ke `develop`. Ditugaskan melengkapi target jurnal | PR #77; PR #79 (rencana); `paper/jurnal-target.md` | Belum direkap |
| Intan (@intansrg30) | Ditugaskan memeriksa dan memperbarui angka `model_card.md`, lalu membantu review PR Esthefany | PR #80; Issue #16; PR Esthefany (belum dibuat) | Belum direkap |
| Novsiana (@NovsianaSilalahi) | Ditugaskan membantu review PR target jurnal dan memeriksa data dictionary | PR #77; Issue #17 | Belum direkap |
| Samuel (@Samuga-14) | Ditugaskan merapikan rekap PR, mengintegrasikan `develop` ke `main`, dan memasang tag CP2 | `reports/weekly/minggu-12.md`; tag `v0.2-cp2` (rencana) | Belum direkap |

## 3. Metrik minggu ini
- Commit: Epelina melaporkan 3 commit; jumlah total commit kelompok belum direkap.
- PR di-merge ke `develop`: PR #78 dan #81; PR #77 juga dilaporkan telah masuk.
- Issue ditutup: belum dikonfirmasi.
- Metrik dataset/model terbaru yang dilaporkan: 594 raw, 581 baris di warehouse, 509 baris `model_ready` dengan pembagian 407 train dan 102 test. Angka ini perlu dipastikan konsisten pada seluruh artefak CP2.

## 4. Progres jurnal
| Bagian naskah | Penanggung jawab | % selesai |
|---|---|---|
| Target jurnal (penerbit, akreditasi SINTA, scope, batas kata, sitasi, dan contoh artikel) | Epelina | Belum dikonfirmasi |
| Draf pendahuluan | Epelina (opsional) | Belum dikonfirmasi |
| Dokumen kelayakan fitur CP2 | Esthefany | Belum dikonfirmasi |

## 5. Kendala dan bantuan yang dibutuhkan
- Sebagian item pada daftar tindak lanjut masih berupa penugasan; status penyelesaian dan tautan PR/commit final belum tersedia saat laporan ini disusun.
- Angka 509 `model_ready` (407 train / 102 test) perlu disamakan pada dokumen kelayakan fitur dan model card sebelum Cek Progress.
- Periode laporan, jam kerja per anggota, dan jumlah issue yang ditutup belum direkap.
- PR #79 masih memerlukan tindak lanjut PM; PR #80 perlu diverifikasi sebelum disetujui dan di-merge.

## 6. Rencana minggu depan
| Nama | Rencana tugas | Issue |
|---|---|---|
| Esthefany | Selesaikan dokumen kelayakan fitur CP2 dan notebook baseline Linear/Ridge; ajukan PR ke `develop` dan minta review Intan | #29 |
| Epelina | Lengkapi `paper/jurnal-target.md`; bila memungkinkan mulai draf pendahuluan dan ajukan PR ke `develop` | — |
| Intan | Pastikan model card memakai 509 `model_ready` (407 train / 102 test); review PR Esthefany setelah tersedia | #16, #29 |
| Novsiana | Review PR target jurnal Epelina dan periksa kelengkapan data dictionary | #17 |
| Samuel | Rekap tautan PR, selesaikan tindak lanjut integrasi `develop` ke `main`, dan pasang tag `v0.2-cp2` setelah persetujuan tim | CP2 |
