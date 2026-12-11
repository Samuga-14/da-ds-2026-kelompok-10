# Laporan Mingguan - Kelompok 10 - Minggu ke-08
Periode : Fase Integrasi Backend Warehouse & Dashboard Awal  
Status  : Hijau  

## 1. Target vs capaian
| Target minggu ini | Status (selesai/sebagian/belum) | Bukti |
|---|---|---|
| Integrasi endpoint REST API (`/api/data`, `/api/warehouse`, `/api/health`) | Selesai | `backend/api/http.py`, `services/database.py` |
| Integrasi frontend dashboard dengan API backend | Selesai | `frontend/js/services/api.js`, `frontend/js/app.js` |

## 2. Kontribusi anggota
| Nama | Tugas | Tautan commit/PR/issue | Jam kerja |
|---|---|---|---|
| Novsiana Silalahi (`NovsianaSilalahi`) | Implementasi endpoint ringkasan & tampilan dashboard | `services/analytics_service.py`, `frontend/js/app.js` | `[rekap tim]` |
| Intan Sonia Siregar (`intansrg30`) | Implementasi loader model registry & endpoint prediksi | `backend/api/http.py` | `[rekap tim]` |
| Samuel Bona Tua Hutagaol (`Samuga-14`) | Konfigurasi server, keamanan path statis, & ETL star schema | `server_config.py`, `etl/run_etl_star_schema.py` | `[rekap tim]` |
| Epelina Oktavia Pangaribuan (`EpelinaPangaribuan`) | Perancangan visualisasi faktor harga & peta lokasi | `frontend/js/app.js`, `reports/` | `[rekap tim]` |
| Esthefany Christin Sipahutar (`esthefanysipahutar`) | Evaluasi awal model & dokumentasi batasan model | `models/model_card.md` | `[rekap tim]` |

## 3. Metrik minggu ini
- API backend terhubung ke warehouse SQLite dengan pembatasan nama tabel (*whitelist*) dan pemeriksaan integritas.

## 4. Progres jurnal
| Bagian naskah | Penanggung jawab | % selesai |
|---|---|---:|
| Arsitektur sistem & implementasi prototipe | Tim Kelompok 10 | 70% |

## 5. Kendala dan bantuan yang dibutuhkan
- Menyelaraskan data dummy awal dengan respons survei primer terbaru yang terus masuk dari Google Form.

## 6. Rencana minggu depan
| Nama | Rencana tugas | Issue |
|---|---|---|
| Tim Kelompok 10 | Penyiapan visualisasi interaktif lanjutan & hyperparameter tuning 5-fold CV | `#30`, `#36`, `#43` |
