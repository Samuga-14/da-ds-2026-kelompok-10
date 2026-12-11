# Laporan Mingguan - Kelompok 10 - Minggu ke-09
Periode : Fase Visualisasi Advance & Persiapan Tuning Model  
Status  : Hijau  

## 1. Target vs capaian
| Target minggu ini | Status (selesai/sebagian/belum) | Bukti |
|---|---|---|
| Rancangan visualisasi advance (Plotly & Leaflet) lintas 5 domain analitik | Selesai | `frontend/index.html`, `frontend/js/app.js` |
| Penambahan skema 5-Fold Cross-Validation pada pipeline tuning | Selesai | `models/train_models.py` |

## 2. Kontribusi anggota
| Nama | Tugas | Tautan commit/PR/issue | Jam kerja |
|---|---|---|---|
| Epelina Oktavia Pangaribuan (`EpelinaPangaribuan`) | Skrip & visualisasi hubungan jarak & fasilitas | `reports/analisis_jarak_meter.py`, `reports/analisis_pengaruh_fasilitas.py` | `[rekap tim]` |
| Novsiana Silalahi (`NovsianaSilalahi`) | Penyempurnaan grafik distribusi & filter global | `frontend/js/app.js` | `[rekap tim]` |
| Esthefany Christin Sipahutar (`esthefanysipahutar`) | Konfigurasi `GridSearchCV` untuk Ridge, RF, dan Gradient Boosting | `models/train_models.py` | `[rekap tim]` |
| Intan Sonia Siregar (`intansrg30`) | Validasi input endpoint `/api/predict` | `backend/api/http.py`, `tests/test_prediction_api.py` | `[rekap tim]` |
| Samuel Bona Tua Hutagaol (`Samuga-14`) | Desain fitur klasifikasi harga wajar & simulasi upgrade fasilitas | `services/analytics_service.py` | `[rekap tim]` |

## 3. Metrik minggu ini
- Grid pencarian hyperparameter 5-fold CV dan modul simulasi kenaikan fasilitas terimplementasi.

## 4. Progres jurnal
| Bagian naskah | Penanggung jawab | % selesai |
|---|---|---:|
| Penyusunan visualisasi & analisis awal | Epelina Pangaribuan | 75% |

## 5. Kendala dan bantuan yang dibutuhkan
- Penyelarasan final antara data survei lapangan dan pembaruan kode di repositori bersama.

## 6. Rencana minggu depan
| Nama | Rencana tugas | Issue |
|---|---|---|
| Tim Kelompok 10 | Finalisasi error analysis, model card, dan persiapan inisialisasi repositori GitHub | `#38`, `models/model_card.md` |
