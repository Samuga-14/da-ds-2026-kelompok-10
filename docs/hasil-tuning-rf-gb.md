# Hasil Hyperparameter Tuning (5-Fold CV) Random Forest & Gradient Boosting (Issue #36 / #18-B — Arsip Historis 509 Data)

> **Status: Arsip Historis (Kohort 509, Random Split 80:20).**
> Dokumen ini menyimpan hasil eksperimen historis CP3 pada **509 baris** dengan random split (`data/split_ids.csv`) dan **bukan** acuan model produksi aktif.
> Untuk hasil pelatihan produksi terbaru pada **kohort grouped 523** (`418 train / 105 holdout`, `data/split_ids_ablation.csv`, seleksi berdasarkan **5-fold training CV MAE** dengan pemenang **`Gradient Boosting (Tuned)`**, serta laporan sensitivitas 544 terpisah), lihat **[`reports/experiments/issue-112/README.md`](../reports/experiments/issue-112/README.md)** dan **[`models/tuning_report.json`](../models/tuning_report.json)**.

- **Sumber Data (Historis):** `data/tobakost_survey_warehouse.db` (`vw_mart_kos_lengkap`, subset historis `model_ready = 1`)
- **Ukuran Dataset (Historis):** **509 baris** (`407 train` / `102 test`, rasio 80:20, `random_state=42` — tersimpan di `data/split_ids.csv`)
- **Skrip Reproducible Aktif:** `models/train_models.py` (mendelegasikan ke `models/grouped_release.py` dan `models/train_grouped_candidate.py`)
- **Artefak Output Rilis Aktif:** `models/artifacts/releases/<release_id>/` yang ditunjuk secara atomik oleh `models/registry/model_manifest.json`, serta ringkasan tracked di `models/tuning_report.json`

---

## 1. Perbandingan 4 Model Regresi (5-Fold Cross-Validation & Test Set)

| Model | Best Hyperparameters (5-Fold CV) | 5-Fold CV MAE | Test MAE | Test RMSE | Test MAPE | Test $R^2$ |
|---|---|---:|---:|---:|---:|---:|
| **Linear Regression (Baseline)** | Default | Rp87.642 | Rp87.697 | Rp112.731 | 13,90% | 0,6007 |
| **Ridge Regression (L2 Tuned)** | `alpha=10.0` | Rp86.983 | Rp87.284 | Rp110.130 | 13,81% | 0,6190 |
| **Random Forest Regressor (Tuned — Terbaik)** | `n_estimators=150`, `max_depth=10`, `min_samples_split=8`, `min_samples_leaf=2` | Rp80.177 | **Rp71.459** | **Rp94.067** | **11,20%** | **0,7220** |
| **Gradient Boosting Regressor (Tuned)** | `n_estimators=150`, `learning_rate=0.05`, `max_depth=3`, `subsample=0.8` | **Rp79.059** | Rp74.983 | Rp95.443 | 11,65% | 0,7138 |

**Temuan Utama Tuning (#36):**
- Dibanding baseline **Linear Regression** ($R^2 = 0,6007$, MAE = `Rp87.697`), **Random Forest Regressor (Tuned)** menurunkan kesalahan prediksi rata-rata (**MAE**) sebesar **Rp16.238/bulan (-18,5%)** menjadi **`Rp71.459`** dan meningkatkan daya jelas varians ($R^2$) menjadi **`0,7220`**!
- **Gradient Boosting Regressor (Tuned)** menempati posisi kedua sangat tipis ($R^2 = 0,7138$, MAE = `Rp74.983`, dengan CV MAE terbaik `Rp79.059`), membuktikan bahwa model *ensemble* berbasis pohon jauh lebih mampu menangkap interaksi non-linear antara fasilitas dan lokasi kecamatan dibanding model linear.

---

## 2. Top-10 Feature Importance (Random Forest Tuned)

| Peringkat | Fitur | Importance | Kontribusi (%) |
|:---:|---|---:|---:|
| 1 | `skor_kelengkapan_fasilitas` | 0,5628 | **56,28%** |
| 2 | `luas_kamar_m2` | 0,1818 | **18,18%** |
| 3 | `indeks_aksesibilitas_lokasi` | 0,0411 | 4,11% |
| 4 | `jarak_krusial_km` | 0,0342 | 3,42% |
| 5 | `jarak_ke_jalan_raya_m` | 0,0322 | 3,22% |
| 6 | `jarak_ke_kampus_kantor_sekolah_terdekat_km` | 0,0304 | 3,04% |
| 7 | `jarak_ke_pasar_km` | 0,0234 | 2,34% |
| 8 | `is_tahunan` | 0,0217 | 2,17% |
| 9 | `parkir_mobil` | 0,0118 | 1,18% |
| 10 | `ada_tv` | 0,0102 | 1,02% |

---

## 3. Verifikasi Teknis

```powershell
python models/train_models.py
python -m unittest discover -s tests -v
# Ran 41 tests in 1.837s - OK
```
