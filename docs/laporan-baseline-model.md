# Laporan Evaluasi Baseline Model Regresi dan Error Analysis TobaKost

## 1. Tujuan

Laporan ini mendokumentasikan perbandingan empat model regresi yang digunakan untuk memprediksi harga sewa kos bulanan di Kabupaten Toba.

Dokumentasi ini mendukung Issue #29 dan Issue #38, khususnya evaluasi performa model dan analisis kesalahan prediksi.

## 2. Dataset dan Pembagian Data

Dataset berasal dari SQLite Star Schema Data Warehouse.

| Keterangan | Jumlah |
|---|---:|
| Total data warehouse | 581 |
| Data model_ready | 509 |
| Data training | 407 |
| Data testing | 102 |
| Jumlah fitur | 21 |

Target prediksi adalah `harga_bulanan_norm`, yaitu harga sewa kos dalam Rupiah per bulan.

Pembagian data menggunakan `data/split_ids.csv` dengan random state 42.

## 3. Perbandingan Empat Model Regresi

| Model | R² | MAE (Rp) | RMSE (Rp) | MAPE |
|---|---:|---:|---:|---:|
| Linear Regression | 0.6140 | 86.670,81 | 110.851,73 | 13,74% |
| Ridge Regression | 0.6300 | 85.547,01 | 108.525,51 | 13,59% |
| Random Forest | 0.7151 | 72.358,38 | 95.234,57 | 11,32% |
| Gradient Boosting / XGBoost | 0.7096 | 76.033,58 | 96.137,54 | 11,96% |

## 4. Model Terbaik

Model terbaik ditentukan berdasarkan nilai MAE terendah pada data testing.

Random Forest Regressor (Tuned) memperoleh hasil terbaik:

- R²: 0.7151
- MAE: Rp72.358,38
- RMSE: Rp95.234,57
- MAPE: 11,32%

Hasil ini menunjukkan bahwa Random Forest memiliki kesalahan prediksi absolut rata-rata paling rendah dibandingkan ketiga model lainnya.

## 5. Error Analysis

Error Analysis dilakukan terhadap 102 data testing menggunakan hasil prediksi Random Forest.

Residual dihitung dengan rumus:

**Residual = Harga Aktual - Harga Prediksi**

Absolute Error merupakan nilai absolut dari residual.

Sepuluh unit kos dengan kesalahan prediksi terbesar:

| ID Kos | Aktual (Rp) | Prediksi (Rp) | Residual (Rp) | Absolute Error (Rp) |
|---|---:|---:|---:|---:|
| KOST_0334 | 350.000 | 689.995 | -339.995 | 339.995 |
| KOST_0309 | 975.000 | 656.350 | 318.650 | 318.650 |
| KOST_0549 | 750.000 | 501.988 | 248.012 | 248.012 |
| KOST_0294 | 800.000 | 609.627 | 190.373 | 190.373 |
| KOST_0270 | 875.000 | 686.942 | 188.058 | 188.058 |
| KOST_0383 | 725.000 | 539.980 | 185.020 | 185.020 |
| KOST_0361 | 800.000 | 620.336 | 179.664 | 179.664 |
| KOST_0572 | 500.000 | 676.279 | -176.279 | 176.279 |
| KOST_0400 | 675.000 | 818.768 | -143.768 | 143.768 |
| KOST_0237 | 1.000.000 | 856.820 | 143.180 | 143.180 |

## 6. Interpretasi Error Analysis

Dari sepuluh kesalahan prediksi terbesar:

- Tujuh kasus mengalami underprediction, yaitu prediksi lebih rendah daripada harga aktual.
- Tiga kasus mengalami overprediction, yaitu prediksi lebih tinggi daripada harga aktual.
- Kesalahan absolut terbesar ditemukan pada KOST_0334, sekitar Rp339.995.

Temuan tersebut menunjukkan bahwa model masih mengalami kesulitan dalam memprediksi beberapa unit kos dengan karakteristik harga tertentu.

Analisis ini dapat digunakan sebagai bahan evaluasi dan pengembangan model berikutnya.

## 7. Model Card dan Lingkungan Pengembangan

| Informasi | Keterangan |
|---|---|
| Target | harga_bulanan_norm |
| Model terbaik | Random Forest Regressor (Tuned) |
| Data model_ready | 509 |
| Data training | 407 |
| Data testing | 102 |
| Jumlah fitur | 21 |
| Library | scikit-learn |
| Versi | 1.9.1 |
| Sumber data | SQLite Star Schema Data Warehouse |

Model ditujukan untuk memperkirakan harga sewa kos di Kabupaten Toba. Penggunaan di wilayah lain memerlukan evaluasi lebih lanjut karena karakteristik pasar dapat berbeda.

## 8. Kesimpulan

Berdasarkan evaluasi terhadap 102 data testing, Random Forest Regressor (Tuned) memperoleh performa terbaik dengan MAE Rp72.358,38, RMSE Rp95.234,57, dan R² sebesar 0.7151.

Error Analysis menunjukkan masih terdapat beberapa prediksi dengan kesalahan cukup besar. Hasil ini menjadi dasar untuk memahami keterbatasan model dan menentukan pengembangan selanjutnya.

## 9. Sumber Hasil Evaluasi

- `models/metrics_summary.json`
- `models/registry/model_manifest.json`
- `models/artifacts/test_predictions.csv`
- `models/artifacts/error_analysis_top10.csv`