# Model Card

## Status

Model aktif menggunakan empat algoritma regresi yang dilatih menggunakan data
model-ready dari Data Warehouse Survei Kabupaten Toba (`data/tobakost_survey_warehouse.db`, view `vw_mart_kos_lengkap`). Evaluasi menggunakan
pembagian data training dan testing sebesar 80:20 dengan `random_state=42`.
Metrik performa yang dicantumkan merupakan hasil evaluasi pada test set,
bukan jaminan performa untuk seluruh pasar kos di Kabupaten Toba.

## Ringkasan

- Target prediksi: `harga_bulanan_norm` (tarif sewa kos bulanan ekuivalen dalam Rupiah; kontrak tahunan dibagi 12).
- Algoritma: Linear Regression, Ridge Regression, Random Forest, dan Gradient Boosting.
- Dataset: 523 observasi `model_ready` dari Data Warehouse Survei Kabupaten Toba.
- Pembagian data: 418 data training dan 105 data testing (80:20, `random_state=42`, tercatat di `data/split_ids.csv`).
- Cross-validation: 5-Fold dengan `random_state=42`.
- Jumlah fitur: 21 fitur prediktor (`models/features.py`).
- Algoritma terbaik berdasarkan MAE test set: **Random Forest Regressor (Tuned)** (`MAE = Rp69.786`, `RMSE = Rp103.846`, `MAPE = 12,52%`, `R2 = 0,6749`; `5-Fold CV MAE = Rp78.390`).
- Algoritma dengan 5-Fold CV MAE terendah: **Gradient Boosting / XGBoost (Tuned)** (`CV MAE = Rp74.413`, `Test MAE = Rp70.935`, `RMSE = Rp105.331`, `MAPE = 12,18%`, `R2 = 0,6655`).
- Artifact model: `models/best_rf_model.pkl`.
- Feature engineering: `models/features.py`.
- Metrik evaluasi: `models/metrics_summary.json`.
- Laporan tuning: `models/tuning_report.json`.
- Registry manifest: `models/registry/model_manifest.json`.
- Versi scikit-learn: `1.9.1`.


## Batasan Model

- Model dilatih menggunakan 523 observasi yang memenuhi kriteria `model_ready`.
- Hasil evaluasi menggunakan 105 observasi pada test set dan tidak menjamin performa yang sama pada seluruh populasi kos.
- Model dikalibrasi berdasarkan karakteristik pasar kos di Kabupaten Toba. Penggunaan pada wilayah lain memerlukan validasi dan kemungkinan pelatihan ulang.
- Sebaran sampel survei tidak merata antarkecamatan (terkonsentrasi di Balige dan Laguboti), sehingga akurasi pada kecamatan berjumlah sampel kecil lebih terbatas.
- Prediksi merupakan estimasi tarif sewa, bukan penetapan harga mutlak.
- Model sensitif terhadap kualitas, kelengkapan, dan representativitas data masukan.
- Versi scikit-learn saat runtime harus sesuai dengan versi yang digunakan ketika model dilatih (`1.9.1`).
- Evaluasi lanjutan perlu mempertimbangkan performa pada kelompok data (subgroup), pemilihan model berbasis metrik validasi silang (CV MAE), perubahan distribusi data, dan kualitas data terbaru.

## Fitur dan Dataset Model Aktif

**Target:** `harga_bulanan_norm` (Rupiah/bulan; harga tahunan dinormalisasi menjadi harga bulanan).

**Sumber data:** Data Warehouse Survei Kabupaten Toba, menggunakan observasi yang memenuhi kriteria `model_ready = 1`.

**Jumlah data:**
- Total model-ready: 523 observasi.
- Data training: 418 observasi.
- Data testing: 105 observasi.
- Pembagian: 80% training dan 20% testing (`random_state=42`).

**Jumlah fitur:** 21 fitur prediktor.

| Kelompok | Fitur | Jumlah |
|---|---|---:|
| Ukuran fisik | `luas_kamar_m2`, `jumlah_lantai` | 2 |
| Fasilitas dan keamanan | `km_dalam`, `is_ac`, `is_wifi`, `ada_tv`, `ada_meja_belajar`, `parkir_mobil`, `dapur_pribadi`, `dapur_bersama`, `keamanan_penjaga`, `keamanan_cctv`, `bebas_24jam`, `listrik_termasuk` | 12 |
| Aksesibilitas | `jarak_ke_kampus_kantor_sekolah_terdekat_km`, `jarak_ke_pasar_km`, `jarak_krusial_km`, `jarak_ke_jalan_raya_m` | 4 |
| Kontrak sewa | `is_tahunan` | 1 |
| Fitur turunan | `skor_kelengkapan_fasilitas`, `indeks_aksesibilitas_lokasi` | 2 |
| **Total** | | **21** |

**Feature engineering:** Fitur kategorikal dan fasilitas diubah menjadi representasi numerik. Skor kelengkapan fasilitas dan indeks aksesibilitas lokasi dihitung melalui `add_derived_features()` pada `models/features.py`.

**Fitur yang tidak digunakan:** `harga_sewa` sebagai sumber kebocoran target, kolom prediksi dan residual seperti `pred_*`, `selisih_*`, `abs_error`, serta kolom identitas yang tidak menjadi prediktor model.

**Catatan pemisahan eksperimen:** Eksperimen ekonometrik Multiple Linear Regression (MLR) menggunakan `models/mlr_hedonic.py` dengan matriks desain 40 kolom (termasuk dummy kecamatan dengan referensi Balige) untuk interpretasi koefisien *ceteris paribus*, sedangkan endpoint `/api/predict` memakai 21 fitur `FEATURE_COLS` di atas.

**Catatan:** Evaluasi model dilakukan pada test set yang terdiri dari 105 observasi. Hasil evaluasi menggambarkan performa pada data pengujian tersebut dan tidak otomatis menjamin performa pada seluruh populasi kos di Kabupaten Toba.

## Interpretasi Analisis Kewajaran Harga

Dashboard analitik membandingkan `harga_bulanan_norm` dengan hasil prediksi Random Forest (`pred_rf`). Selisih persentase dihitung menggunakan rumus:

`((harga_bulanan_norm - pred_rf) / pred_rf) * 100`

Kategori kewajaran harga ditentukan menggunakan ambang 6%:
- Di bawah -6%: `Underpriced (Sangat Hemat)`.
- Dari -6% sampai +6%, termasuk batasnya: `Fair Price (Harga Wajar)`.
- Di atas +6%: `Overpriced (Kemahalan)`.

Kategori tersebut menunjukkan perbandingan harga aktual terhadap estimasi model, bukan bukti mutlak bahwa harga kos murah atau mahal di pasar. Interpretasi hasil tetap bergantung pada kualitas data, karakteristik kos, dan kemampuan model dalam memperkirakan tarif sewa.

**Perbedaan dengan kalkulator API:** analitik dashboard menggunakan prediksi Random Forest (`pred_rf`) untuk menentukan label kewajaran harga, sedangkan kalkulator API menggunakan model terpilih berdasarkan MAE pada test set. Oleh karena itu, label kewajaran harga pada analitik dashboard tidak selalu sama dengan hasil atau rentang estimasi kalkulator API.