# Laporan Mingguan - Kelompok 10 - Minggu ke-04
Periode : Fase Eksplorasi Awal & Desain Cleaning (pra-inisialisasi GitHub)  
Status  : Hijau  

## 1. Target vs capaian
| Target minggu ini | Status (selesai/sebagian/belum) | Bukti |
|---|---|---|
| Perancangan aturan pembersihan & normalisasi harga bulanan | Selesai | `etl/normalize_survey.py` |
| Perancangan skema *star schema* untuk gudang data survei kos | Selesai | `warehouse/ddl/star_schema.sql`, `warehouse/erd/star_schema.mmd` |

## 2. Kontribusi anggota
| Nama | Tugas | Tautan commit/PR/issue | Jam kerja |
|---|---|---|---|
| Samuel Bona Tua Hutagaol (`Samuga-14`) | Desain aturan normalisasi 4 dimensi & konversi harga tahunan | `etl/` | `[rekap tim]` |
| Novsiana Silalahi (`NovsianaSilalahi`) | Desain ERD star schema (`fact_sewa_kos` & 4 tabel dimensi) | `warehouse/erd/star_schema.mmd` | `[rekap tim]` |
| Epelina Oktavia Pangaribuan (`EpelinaPangaribuan`) | Perancangan pertanyaan EDA & visualisasi kualitas data | `notebooks/` | `[rekap tim]` |
| Intan Sonia Siregar (`intansrg30`) | Desain kontrak fitur & endpoint REST API | `backend/` | `[rekap tim]` |
| Esthefany Christin Sipahutar (`esthefanysipahutar`) | Desain pipeline training & metrik pembanding regresi | `models/` | `[rekap tim]` |

## 3. Metrik minggu ini
- Skema 1 tabel fakta dan 4 tabel dimensi disepakati sebagai fondasi *single source of truth*.

## 4. Progres jurnal
| Bagian naskah | Penanggung jawab | % selesai |
|---|---|---:|
| Kerangka metode preprocessing & star schema | Tim Kelompok 10 | 40% |

## 5. Kendala dan bantuan yang dibutuhkan
- Perlu inisialisasi repositori GitHub bersama agar seluruh kode, data, dan dokumentasi terkelola terstruktur.

## 6. Rencana minggu depan
| Nama | Rencana tugas | Issue |
|---|---|---|
| Semua anggota | Menginisialisasi repository GitHub, struktur proyek akademik, dan prototipe awal | — |
