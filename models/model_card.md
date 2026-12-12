# Model Card — TobaKost Price Estimation (`#113`)

**Status & Versi Aktif:** Model produksi final terverifikasi (`Gradient Boosting (Tuned)`), diperbarui **12 Desember 2026** | Lingkungan: `scikit-learn 1.9.1`, `numpy 2.5.5`, `pandas 3.1.2` | Manifest aktif: `models/registry/model_manifest.json` (menunjuk folder rilis berversi `models/artifacts/releases/<release_id>/`) | Mirror ringkasan tracked: [`models/tuning_report.json`](tuning_report.json) | Laporan lengkap: [`reports/experiments/issue-112/README.md`](../reports/experiments/issue-112/README.md).

---

## 1. Tujuan Penggunaan (*Intended Use*)

- **Penggunaan yang didukung:** Estimasi indikatif tarif sewa bulanan kos (`harga_bulanan_norm`, Rp/bulan) di Kabupaten Toba berdasarkan spesifikasi kamar, kelengkapan fasilitas, aksesibilitas jarak, dan skema kontrak, serta simulasi skenario perubahan fasilitas pada aplikasi web TobaKost.
- **Di luar cakupan (*Out-of-Scope*):** Bukan penilaian harga pasar resmi/mengikat, tidak untuk menentukan tarif sewa secara paksa, tidak untuk penilaian di luar Kabupaten Toba tanpa kalibrasi ulang, dan koefisien/feature importance tidak boleh ditafsirkan sebagai hubungan sebab-akibat (*causal*).

---

## 2. Data, Protokol Split, dan Kontrak Fitur

- **Alur data survei (`data/raw/SurveyKosTobaNew.csv`, SHA-256 `618caa3c...`):** `594` baris mentah → `569` staging (`data/staging/survey_clean_v1.csv`, 0 duplikat eksak/logis) → `557` baris `accepted_for_analysis = 1` (cakupan **16 kecamatan** Kabupaten Toba, satu periode survei) → **`523` baris `model_ready = 1`** (kohort primer, disaring ambang IQR survei historis) dan **`544` baris** (kohort sensitivitas tanpa filter IQR harga global).
- **Split property-disjoint (`data/split_ids_ablation.csv`, SHA-256 `85aac09c...`, keputusan `#132`):**
  - Kohort primer **523**: `418` data latih (`236` grup properti) / `105` holdout (`59` grup properti), **0 irisan grup**. Proksi grup memakai nama kos ternormalisasi + kecamatan + desa/kelurahan.
  - Kohort sensitivitas **544**: `435` data latih / `109` holdout (dilaporkan terpisah, tidak dipublikasikan sebagai model produksi).
- **Cross-validation & preprocessing train-fold-only (`models/grouped_evaluation.py`):** 5-Fold `GroupKFold` pada data latih (`84, 84, 84, 83, 83`). Imputasi jarak menggunakan median kecamatan pada fold latih lalu fallback median global fold latih; `indeks_aksesibilitas_lokasi` dihitung ulang pascaimputasi; `StandardScaler` pada Ridge di-fit khusus per fold latih.
- **Pemisahan Kontrak Fitur:**
  - **Produksi (21 fitur — `models/features.py:FEATURE_COLS`):** dipakai oleh model aktif, API (`/api/predict`, `/api/simulate`, `/api/data`), dan Tab 9 (`#111`).
  - **Eksperimen Hedonik MLR (40 fitur — `models/mlr_grouped_candidate.py`):** menambahkan 15 dummy kecamatan (referensi `Balige`) dan indikator fasilitas/penghuni rinci untuk interpretasi slope Rupiah (`#29`/`#38`); **terpisah** dari pipeline produksi.

| Kelompok Fitur Produksi (21 Fitur) | Daftar Fitur & Satuan | Jumlah |
|---|---|---:|
| Ukuran fisik | `luas_kamar_m2` (m²), `jumlah_lantai` (lantai) | 2 |
| Fasilitas, utilitas & keamanan (biner `0/1`) | `km_dalam`, `is_ac`, `is_wifi`, `ada_tv`, `ada_meja_belajar`, `parkir_mobil`, `dapur_pribadi`, `dapur_bersama`, `keamanan_penjaga`, `keamanan_cctv`, `bebas_24jam`, `listrik_termasuk` | 12 |
| Aksesibilitas | `jarak_ke_kampus_kantor_sekolah_terdekat_km` (km), `jarak_ke_pasar_km` (km), `jarak_krusial_km` (km), `jarak_ke_jalan_raya_m` (meter) | 4 |
| Kontrak sewa | `is_tahunan` (`0` bulanan, `1` tahunan) | 1 |
| Fitur turunan (`add_derived_features()`) | `skor_kelengkapan_fasilitas`, `indeks_aksesibilitas_lokasi` | 2 |
| **Total Fitur Produksi** | | **21** |

- **Fitur yang dikeluarkan:** `harga_sewa` (kebocoran target), kolom identitas/koordinat/URL (`id_kost`, `kode_unit_kos`, `nama_kost`, `latitude`, `longitude`, `source_url`), dan kolom keluaran model (`pred_*`, `selisih_*`, `abs_error`).

---

## 3. Evaluasi Model, Feature Importance, dan Ablation

### 3.1 Kohort Primer 523 (21 Fitur Produksi, Grouped Split 418/105 — `#112` & `#111`)

Model dipilih **sebelum menyentuh holdout** berdasarkan minimum mean 5-Fold Training CV MAE (`minimum_mean_training_cv_mae`): **`Gradient Boosting (Tuned)`**.

| Model | Parameter Terbaik (5-Fold CV) | CV MAE (Mean ± SD) | Holdout MAE | Holdout RMSE | Holdout MAPE | Holdout $R^2$ |
|---|---|---:|---:|---:|---:|---:|
| Linear Regression (Baseline) | Default | Rp88.253 ± Rp7.181 | Rp84.659 | Rp110.174 | 13,08% | 0,5400 |
| Ridge Regression (L2 Tuned) | `ridge__alpha=5.0` (`StandardScaler`) | Rp88.225 ± Rp7.096 | Rp84.626 | Rp110.057 | 13,06% | 0,5409 |
| Random Forest Regressor (Tuned) | `n_estimators=250`, `max_depth=10`, `min_samples_split=8`, `min_samples_leaf=2` | Rp81.915 ± Rp3.987 | Rp71.504 | Rp89.193 | 10,63% | 0,6985 |
| **Gradient Boosting (Tuned)** *(Aktif)* | `n_estimators=100`, `learning_rate=0.05`, `max_depth=3`, `subsample=0.8` | **Rp80.621 ± Rp4.781** | **Rp74.756** | **Rp92.338** | **11,22%** | **0,6769** |

### 3.2 Sensitivitas Kohort 544 (Tanpa Filter IQR Global — 435 Train / 109 Holdout)

| Model | CV MAE | Holdout MAE | Holdout RMSE | Holdout MAPE | Holdout $R^2$ |
|---|---:|---:|---:|---:|---:|
| Linear Regression (Baseline) | Rp90.403 | Rp94.788 | Rp123.841 | 17,70% | 0,5593 |
| Ridge Regression (L2 Tuned) | Rp90.234 | Rp94.960 | Rp123.720 | 17,73% | 0,5602 |
| Random Forest Regressor (Tuned) | Rp86.491 | Rp93.039 | Rp132.418 | 17,98% | 0,4962 |
| **Gradient Boosting (Tuned)** *(CV Winner)* | **Rp83.408** | **Rp93.683** | **Rp134.393** | **17,91%** | **0,4810** |

> **Arsip Historis:** Eksperimen lama 509 baris random split (`#36`, pemilihan lama berbasis Test MAE) dipertahankan terlabel di [`docs/hasil-tuning-rf-gb.md`](../docs/hasil-tuning-rf-gb.md). Eksperimen hedonik 40 fitur grouped split (`#29`/`#38`: OLS Holdout MAE `Rp74.557`, Ridge `alpha=50,0` Holdout MAE `Rp73.676`, CV MAE `Rp77.974`) didokumentasikan terpisah di [`docs/laporan-multiple-linear-regression.md`](../docs/laporan-multiple-linear-regression.md).

### 3.3 Feature Importance, Ablation (`#133`), dan Residual Holdout (`#38` & `#111`)

- **Feature Importance (`/api/data` & Tab 9):** dihitung dengan metode *mean decrease in impurity* (Gini importance) dari estimator `Random Forest Regressor (Tuned)` pada 21 fitur produksi. Tiga kontributor teratas: `skor_kelengkapan_fasilitas` (**57,04%**), `luas_kamar_m2` (**16,56%**), dan `indeks_aksesibilitas_lokasi` (**4,39%**).
- **Ablation & Error Wilayah (`#133`):** Menghapus blok fasilitas & skor menaikkan CV MAE secara konsisten (`+Rp16.032` pada kohort 523; `+Rp32.771` pada 544), sedangkan menghapus blok jarak sedikit menurunkan CV MAE (`−Rp1.615` pada 523; `−Rp2.939` pada 544). Validasi *leave-one-district-out* (16 kecamatan) menghasilkan MAE berbobot **`Rp85.997`** (kohort 523; tertinggi di Borbor `Rp132.481`, terendah di Bonatua Lunasi `Rp35.392`) dan **`Rp90.106`** (kohort 544).
- **Residual Holdout (`e = aktual - prediksi`, n = 105):** Untuk `Gradient Boosting (Tuned)`, rata-rata residual `+Rp16.769` (SD `Rp90.803`, rentang `−Rp159.785` s.d. `+Rp239.381`, `54` positif / `51` negatif). Pada tampilan publik Tab 9 (`#111`), evaluasi holdout disajikan dalam **10 kelompok agregat (`n = 10–11`, dibulatkan ke Rp5.000)** tanpa data unit individual; akses audit individual dibatasi melalui `GET /api/evaluation/holdout` dengan `X-API-Key`.

---

## 4. Interpretasi Harga Wajar (`#22`) & Keterbatasan Operasional

- **Keputusan Kebijakan Harga Wajar (`#22`):**
  - Rumus selisih persentase: `((harga_aktual - harga_prediksi) / harga_prediksi) * 100`.
  - Ambang toleransi **±6% inklusif**: `< -6%` → `Underpriced (Sangat Hemat)`; `-6%` s.d. `+6%` (inklusif) → `Fair Price (Harga Wajar)`; `> +6%` → `Overpriced (Kemahalan)`.
  - **Model referensi target (`#22`):** **model produksi aktif dari manifest** (`Gradient Boosting (Tuned)`).
  - **Catatan transisi runtime:** Kalkulator API (`POST /api/predict` & `POST /api/simulate`) sudah menggunakan model aktif dari manifest (`Gradient Boosting (Tuned)`), sementara kolom `pred_rf` historis pada tabel daftar kos (`services/analytics_service.py`) disinkronkan penuh ke kontrak `#22` pada tindak lanjut `#28/#33/#39`.
- **Keterbatasan utama:** (1) Asosiasi prediktif, bukan kausal; (2) distribusi sampel tidak merata antar-kecamatan (Balige 221 & Laguboti 143 vs 7 kecamatan dengan `< 10` unit); (3) identitas fisik properti ambigu memakai proksi nama + kecamatan + desa; (4) data berasal dari satu periode survei sehingga belum teruji pada pergeseran waktu (*temporal drift*) atau wilayah luar Toba; (5) kohort 523 menyaring outlier IQR harga global (lihat sensitivitas 544 untuk rentang penuh).
- **Kondisi gagal, privasi, dan prosedur retraining:**
  - *Fail-closed runtime:* Loader memverifikasi kecocokan 21 fitur, eksistensi artefak di dalam `models/`, dan integritas SHA-256 terhadap `models/registry/model_manifest.json`. Jika evaluasi holdout rusak/hilang, Tab 9 menampilkan *empty state* tanpa fallback fiktif.
  - *Privasi publik:* Mode default `ALLOW_PUBLIC_ROW_DATA=False` menyajikan respons agregat tanpa baris unit di `/api/data` (termasuk `survey_eda`), `/api/issue44/data`, dan `/api/warehouse`.
  - *Retraining & publikasi aman:* Jalankan `python models/train_models.py` (mendelegasikan ke `models/grouped_release.py` dengan rilis berversi atomik) hanya jika terjadi pembaruan data survei, revisi pengelompokan, atau drift signifikan; verifikasi dengan `python -m unittest discover -s tests -p "test_*.py"` dan `node --test tests/*.js` sebelum restart server.
- **Penanggung jawab:** Pemodelan & evaluasi: `@esthefanysipahutar`; review protokol & integrasi: `@Samuga-14` / `@intansrg30`.
