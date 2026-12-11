# Laporan Mingguan - Kelompok 10 - Minggu ke-07
Periode : Fase Eksperimen Baseline & Model Pembanding  
Status  : Hijau  

## 1. Target vs capaian
| Target minggu ini | Status (selesai/sebagian/belum) | Bukti |
|---|---|---|
| Perancangan baseline Linear Regression & Ridge Regression (L2) | Selesai | `models/train_models.py`, `notebooks/04_baseline_regression.ipynb` |
| Perancangan evaluasi model ensemble (Random Forest & Gradient Boosting) | Selesai | `models/train_models.py` |

## 2. Kontribusi anggota
| Nama | Tugas | Tautan commit/PR/issue | Jam kerja |
|---|---|---|---|
| Esthefany Christin Sipahutar (`esthefanysipahutar`) | Eksperimen baseline Linear/Ridge & desain tuning | `models/train_models.py`, `notebooks/04_baseline_regression.ipynb` | `[rekap tim]` |
| Intan Sonia Siregar (`intansrg30`) | Sinkronisasi kontrak fitur & uji loader model | `models/features.py`, `tests/test_model_loader.py` | `[rekap tim]` |
| Samuel Bona Tua Hutagaol (`Samuga-14`) | Pembaruan normalisasi harga bulanan & skrip ETL | `etl/normalize_survey.py` | `[rekap tim]` |
| Epelina Oktavia Pangaribuan (`EpelinaPangaribuan`) | Pengumpulan lanjutan literatur jurnal pembanding | `referensi/` | `[rekap tim]` |
| Novsiana Silalahi (`NovsianaSilalahi`) | Persiapan layanan ringkasan analitik backend | `services/analytics_service.py` | `[rekap tim]` |

## 3. Metrik minggu ini
- Empat kandidat algoritma regresi (Linear, Ridge, Random Forest, Gradient Boosting) terdefinisikan dalam satu pipeline evaluasi.

## 4. Progres jurnal
| Bagian naskah | Penanggung jawab | % selesai |
|---|---|---:|
| Metodologi perbandingan 4 model regresi | Esthefany & Epelina | 65% |

## 5. Kendala dan bantuan yang dibutuhkan
- Memastikan seluruh metrik MAE, RMSE, MAPE, dan R² dievaluasi pada pembagian data (*split*) yang identik.

## 6. Rencana minggu depan
| Nama | Rencana tugas | Issue |
|---|---|---|
| Tim Kelompok 10 | Integrasi backend API dengan warehouse SQLite & penyusunan dashboard awal | `#19`, `#27`, `#31` |
