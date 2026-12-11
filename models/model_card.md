# Model Card

## Status

Model aktif saat ini dilatih dari warehouse survei aktif (`data/tobakost_survey_warehouse.db`, view `vw_mart_kos_lengkap`) pada subset `model_ready = 1` sebanyak **523 baris** (`418 train` / `105 test`). Evaluasi eksternal/validasi pasar langsung tetap diperlukan sebelum digunakan sebagai acuan penetapan harga resmi.

## Ringkasan

- Target: `harga_bulanan_norm` (Rp/bulan; tarif tahunan dibagi 12).
- Kandidat (4 model): Linear Regression (Baseline), Ridge Regression (L2 Tuned), Random Forest Regressor (Tuned), dan Gradient Boosting / XGBoost (Tuned).
- Model terbaik berdasarkan Test MAE: **Random Forest Regressor (Tuned)** (`MAE = Rp69.786`, `RMSE = Rp103.846`, `MAPE = 12,52%`, `R2 = 0,6749`; `5-Fold CV MAE = Rp78.390`).
- Model dengan 5-Fold CV MAE terendah: **Gradient Boosting / XGBoost (Tuned)** (`CV MAE = Rp74.413`, `Test MAE = Rp70.935`, `RMSE = Rp105.331`, `MAPE = 12,18%`, `R2 = 0,6655`).
- Artifact model dibuat oleh `python models/train_models.py` (`models/best_rf_model.pkl`, `models/metrics_summary.json`, `models/tuning_report.json`, `models/registry/model_manifest.json`).
- Feature engineering: `models/features.py` (21 fitur numerik & biner/turunan untuk serving).

## Batasan

- Model terikat pada versi scikit-learn yang tercatat di bundle (`1.9.1`).
- Pemilihan model di `models/train_models.py` saat ini memakai Test MAE terendah; secara metodologis, pemilihan model terbaik sebaiknya menggunakan metrik validasi silang (CV MAE) agar test set hanya dipakai untuk evaluasi akhir.
- Prediksi adalah estimasi statistik berbasis sampel survei Kabupaten Toba, bukan penetapan harga resmi.
- Sebaran sampel survei tidak merata antarkecamatan (terkonsentrasi di Balige dan Laguboti), sehingga akurasi pada kecamatan berjumlah sampel kecil lebih terbatas.

## Fitur dan dataset serving (`models/features.py`)

**Target:** `harga_bulanan_norm` (Rp/bulan; harga tahunan sudah dibagi 12).
**Data:** hanya baris `model_ready = 1` dari `vw_mart_kos_lengkap`. **Split:** 80/20, `random_state=42` (**523 baris -> 418 train / 105 test**, tercatat di `data/split_ids.csv`).

| Kelompok | Fitur (21 kolom `FEATURE_COLS`) | Keterangan |
|---|---|---|
| Ukuran & lantai | `luas_kamar_m2`, `jumlah_lantai` | Spesifikasi fisik utama kamar |
| Fasilitas & utilitas (12 biner) | `km_dalam`, `is_ac`, `is_wifi`, `ada_tv`, `ada_meja_belajar`, `parkir_mobil`, `dapur_pribadi`, `dapur_bersama`, `keamanan_penjaga`, `keamanan_cctv`, `bebas_24jam`, `listrik_termasuk` | Indikator ketersediaan fasilitas dan aturan |
| Aksesibilitas (4 jarak) | `jarak_ke_kampus_kantor_sekolah_terdekat_km`, `jarak_ke_pasar_km`, `jarak_krusial_km`, `jarak_ke_jalan_raya_m` | Jarak menuju tujuan aktivitas utama & jalan raya |
| Kontrol kontrak | `is_tahunan` | Pembeda kontrak tahunan vs bulanan |
| Fitur turunan | `skor_kelengkapan_fasilitas`, `indeks_aksesibilitas_lokasi` | Skor komposit kelengkapan fasilitas & aksesibilitas lokasi |

**Catatan pemisahan eksperimen:** Eksperimen ekonometrik Multiple Linear Regression (MLR) menggunakan `models/mlr_hedonic.py` dengan matriks desain 40 kolom (termasuk dummy kecamatan dengan referensi Balige dan tanpa skor komposit) untuk interpretasi koefisien *ceteris paribus*, sedangkan endpoint `/api/predict` memakai 21 fitur `FEATURE_COLS` di atas.

## Interpretasi Analisis Kewajaran Harga

Dashboard analitik membandingkan `harga_bulanan_norm` dengan prediksi Random Forest (`pred_rf`). Selisih persentase dihitung dengan rumus:

`((harga_bulanan_norm - pred_rf) / pred_rf) * 100`

Kategori ditentukan menggunakan ambang 6%:
- Di bawah -6%: `Underpriced (Sangat Hemat)`.
- Dari -6% sampai +6%, termasuk batasnya: `Fair Price (Harga Wajar)`.
- Di atas +6%: `Overpriced (Kemahalan)`.

Kategori tersebut menunjukkan perbandingan harga aktual terhadap prediksi model, bukan bukti mutlak bahwa harga kos murah atau mahal di pasar. Model masih berbasis data dummy, sehingga hasilnya bersifat ilustratif dan perlu divalidasi dengan data riil.

**Perbedaan dengan kalkulator API:** analitik dashboard menggunakan prediksi Random Forest untuk menentukan label kewajaran, sedangkan kalkulator API menggunakan model terpilih berdasarkan MAE pada test set. Label analitik tidak sama dengan hasil atau rentang estimasi kalkulator API.
