# Model Card

## Status

Model aktif menggunakan empat algoritma regresi yang dilatih menggunakan data
model-ready dari Data Warehouse Survei Kabupaten Toba dengan grouped split per
properti (`data/split_ids_ablation.csv`: 418 data latih 5-fold CV dan 105 data
uji holdout; lihat `reports/experiments/issue-112/README.md` untuk ringkasan
lengkap kohort primer 523 dan sensitivitas 544). Metrik performa yang dicantumkan
merupakan hasil evaluasi pada holdout set, bukan jaminan performa untuk seluruh
pasar kos di Kabupaten Toba.

## Ringkasan

Target prediksi: `harga_bulanan_norm` (tarif sewa kos bulanan ekuivalen dalam Rupiah).
- Algoritma: Linear Regression, Ridge Regression, Random Forest, dan Gradient Boosting.
- Dataset: 523 observasi model-ready dari Data Warehouse Survei Kabupaten Toba.
- Pembagian data: 418 data training dan 105 data holdout uji (grouped split per properti pada `data/split_ids_ablation.csv`).
- Cross-validation: 5-Fold GroupKFold pada data latih.
- Jumlah fitur: 21 fitur prediktor.
- Algoritma terbaik berdasarkan mean 5-fold training CV MAE: `Gradient Boosting (Tuned)`.
- Artifact model: rilis berversi di `models/artifacts/releases/<release_id>/best_rf_model.pkl` (ditunjuk oleh `models/registry/model_manifest.json`).
- Feature engineering: `models/features.py`.
- Metrik evaluasi: `models/metrics_summary.json`.
- Laporan tuning: `models/tuning_report.json`.
- Versi scikit-learn: `1.9.1`.


## Batasan Model

- Model dilatih menggunakan 523 observasi yang memenuhi kriteria `model_ready`.
- Hasil evaluasi menggunakan 105 observasi pada test set dan tidak menjamin performa yang sama pada seluruh populasi kos.
- Model dikalibrasi berdasarkan karakteristik pasar kos di Kabupaten Toba. Penggunaan pada wilayah lain memerlukan validasi dan kemungkinan pelatihan ulang.
- Prediksi merupakan estimasi tarif sewa, bukan penetapan harga mutlak.
- Model sensitif terhadap kualitas, kelengkapan, dan representativitas data masukan.
- Versi scikit-learn saat runtime harus sesuai dengan versi yang digunakan ketika model dilatih.
- Evaluasi lanjutan perlu mempertimbangkan performa pada kelompok data (subgroup), perubahan distribusi data, dan kualitas data terbaru.



## Fitur dan Dataset Model Aktif

**Target:** `harga_bulanan_norm` (Rupiah/bulan; harga tahunan dinormalisasi menjadi harga bulanan).

**Sumber data:** Data Warehouse Survei Kabupaten Toba, menggunakan observasi yang memenuhi kriteria `model_ready = 1`.

**Jumlah data:**
- Total model-ready: 523 observasi.
- Data training: 418 observasi.
- Data testing: 105 observasi.
- Pembagian: 80% training dan 20% testing.
- `random_state=42`.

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

**Catatan:** Evaluasi model dilakukan pada test set yang terdiri dari 105 observasi. Hasil evaluasi menggambarkan performa pada data pengujian tersebut dan tidak otomatis menjamin performa pada seluruh populasi kos di Kabupaten Toba.


## Interpretasi Analisis Kewajaran Harga

Dashboard analitik membandingkan `harga_bulanan_norm` dengan hasil prediksi Random Forest (`pred_rf`). Selisih persentase dihitung menggunakan rumus:

`((harga_bulanan_norm - pred_rf) / pred_rf) * 100`

Kategori kewajaran harga ditentukan menggunakan ambang 6%:
- Di bawah -6%: `Underpriced (Sangat Hemat)`.
- Dari -6% sampai +6%, termasuk batasnya: `Fair Price (Harga Wajar)`.
- Di atas +6%: `Overpriced (Kemahalan)`.

Kategori tersebut menunjukkan perbandingan harga aktual terhadap estimasi model, bukan bukti mutlak bahwa harga kos murah atau mahal di pasar. Interpretasi hasil tetap bergantung pada kualitas data, karakteristik kos, dan kemampuan model dalam memperkirakan tarif sewa.

**Perbedaan dengan kalkulator API:** analitik dashboard menggunakan prediksi Random Forest (`pred_rf`) untuk menentukan label kewajaran harga, sedangkan kalkulator API menggunakan model terpilih berdasarkan mean 5-fold training CV MAE pada grouped split (`Gradient Boosting (Tuned)`). Oleh karena itu, label kewajaran harga pada analitik dashboard tidak selalu sama dengan hasil atau rentang estimasi kalkulator API.