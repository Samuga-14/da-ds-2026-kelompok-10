# Laporan Mingguan - Kelompok 10 - Minggu ke-06
Periode : Fase Desain Wireframe Dashboard & Feature Engineering  
Status  : Hijau  

## 1. Target vs capaian
| Target minggu ini | Status (selesai/sebagian/belum) | Bukti |
|---|---|---|
| Perancangan pembagian 5 section visualisasi & layout dashboard Paket A | Selesai | `README.md`, `TECH_STACK.md`, `frontend/index.html` |
| Spesifikasi fitur kandidat & pencegahan kebocoran target (*data leakage*) | Selesai | `models/features.py`, `models/features_candidate.py` |

## 2. Kontribusi anggota
| Nama | Tugas | Tautan commit/PR/issue | Jam kerja |
|---|---|---|---|
| Novsiana Silalahi (`NovsianaSilalahi`) | Desain wireframe 5 section analitik dashboard | `frontend/index.html` | `[rekap tim]` |
| Intan Sonia Siregar (`intansrg30`) | Spesifikasi fitur kandidat & validasi *no-leakage* | `models/features_candidate.py` | `[rekap tim]` |
| Samuel Bona Tua Hutagaol (`Samuga-14`) | Dokumentasi alur `WORKFLOW.md` & `TECH_STACK.md` | `TECH_STACK.md`, `WORKFLOW.md` | `[rekap tim]` |
| Epelina Oktavia Pangaribuan (`EpelinaPangaribuan`) | Penyusunan daftar visualisasi EDA & peta fasilitas | `notebooks/02_eda_survey.ipynb` | `[rekap tim]` |
| Esthefany Christin Sipahutar (`esthefanysipahutar`) | Perancangan skema perbandingan 4 model regresi | `models/train_models.py` | `[rekap tim]` |

## 3. Metrik minggu ini
- Spesifikasi arsitektur FE–BE (`frontend/` + Python REST API `backend/`) dan 21 fitur *serving* ditetapkan.

## 4. Progres jurnal
| Bagian naskah | Penanggung jawab | % selesai |
|---|---|---:|
| Rancangan arsitektur sistem & rekayasa fitur | Tim Kelompok 10 | 50% |

## 5. Kendala dan bantuan yang dibutuhkan
- Sinkronisasi daftar fitur antara modul *serving* (`models/features.py`) dan eksperimen MLR ekonometrik (`models/mlr_hedonic.py`).

## 6. Rencana minggu depan
| Nama | Rencana tugas | Issue |
|---|---|---|
| Tim Kelompok 10 | Implementasi model baseline, pembanding regresi, dan pengujian awal | `#18`, `#29` |
