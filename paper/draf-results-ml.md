# Hasil (Results) dan Pembahasan (Discussion): Pemodelan Machine Learning

> **Status draf Issue #114 untuk integrasi.** Naskah ini merangkum hasil eksperimen yang telah tersedia di repository. Tidak ada model yang dilatih ulang; angka ditranskripsikan dari artefak sumber, dan MAE berbobot berpresisi dua desimal dihitung langsung dari nilai CSV sebelum pembulatan. Perbandingan dengan penelitian terdahulu belum dimasukkan; pemilihan target jurnal dan referensinya menunggu kesepakatan Issue #90.

## Hasil (Results)

### 1. Protokol evaluasi dan pemisahan eksperimen

Hasil utama model produksi menggunakan 21 fitur dan kohort primer sebanyak 523 observasi `model_ready`. Pembagian berbasis grup properti menghasilkan 418 observasi latih dan 105 holdout. Grup dibentuk dari nama kos ternormalisasi, kecamatan, dan desa/kelurahan. Lima fold `GroupKFold` diterapkan pada data latih, dan pemilihan model dilakukan berdasarkan mean CV MAE sebelum holdout digunakan untuk pelaporan.

Kohort sensitivitas 544 observasi, dengan 435 data latih dan 109 holdout, dilaporkan terpisah karena tidak menggunakan filter IQR harga global. Hasilnya bukan pengganti kohort produksi primer.

Eksperimen OLS dan Ridge hedonik menggunakan 40 fitur, termasuk 15 dummy kecamatan. Eksperimen ini juga menggunakan 523 observasi dengan split grouped 418/105, tetapi merupakan spesifikasi dan tujuan analisis yang berbeda dari pipeline produksi 21 fitur. Karena itu, metrik kedua eksperimen tidak dibandingkan seolah-olah berasal dari ruang fitur yang sama.

Sumber protokol dan hasil: [laporan training #112](../reports/experiments/issue-112/README.md), [laporan MLR #29](../reports/experiments/issue-29/README.md), [laporan MLR terpadu](../docs/laporan-multiple-linear-regression.md), dan [model card](../models/model_card.md).

### 2. Hasil model produksi dengan 21 fitur

**Tabel 1. Perbandingan empat model produksi pada kohort primer 523 observasi (418 latih, 105 holdout). CV MAE dihitung pada lima fold grouped di data latih; MAE dan RMSE holdout dalam Rp/bulan.**

| Model (21 fitur) | CV MAE mean ± SD (Rp) | Holdout MAE (Rp) | Holdout RMSE (Rp) | Holdout MAPE (%) | Holdout R² |
|---|---:|---:|---:|---:|---:|
| Linear Regression (Baseline) | 88.253 ± 7.181 | 84.659 | 110.174 | 13,08 | 0,5400 |
| Ridge Regression (L2 Tuned) | 88.225 ± 7.096 | 84.626 | 110.057 | 13,06 | 0,5409 |
| Random Forest Regressor (Tuned) | 81.915 ± 3.987 | 71.504 | 89.193 | 10,63 | 0,6985 |
| Gradient Boosting (Tuned) | **80.621 ± 4.781** | 74.756 | 92.338 | 11,22 | 0,6769 |

*Sumber: [README eksperimen #112](../reports/experiments/issue-112/README.md), [metrik holdout kohort 523](../reports/experiments/issue-112/cohort-523/metrics.csv), [skor CV kohort 523](../reports/experiments/issue-112/cohort-523/cv_scores.csv), dan [tuning report](../models/tuning_report.json). Nilai CV MAE digunakan untuk pemilihan model; parameter dan protokol lengkap tersedia pada sumber tersebut.*

Gradient Boosting dipilih karena memiliki mean CV MAE terendah di antara empat kandidat. Random Forest memiliki MAE holdout yang lebih rendah daripada Gradient Boosting, tetapi holdout merupakan data pelaporan setelah pemilihan, bukan dasar pemilihan model. Dengan demikian, klaim yang didukung adalah bahwa Gradient Boosting terpilih menurut protokol CV yang ditetapkan; bukan bahwa model tersebut terbaik pada setiap metrik holdout.

**Tabel 2. Analisis sensitivitas empat model pada kohort 544 observasi tanpa filter IQR harga global (435 latih, 109 holdout). MAE dan RMSE dalam Rp/bulan.**

| Model (21 fitur) | CV MAE (Rp) | Holdout MAE (Rp) | Holdout RMSE (Rp) | Holdout MAPE (%) | Holdout R² |
|---|---:|---:|---:|---:|---:|
| Linear Regression (Baseline) | 90.403 | 94.788 | 123.841 | 17,70 | 0,5593 |
| Ridge Regression (L2 Tuned) | 90.234 | 94.960 | 123.720 | 17,73 | 0,5602 |
| Random Forest Regressor (Tuned) | 86.491 | 93.039 | 132.418 | 17,98 | 0,4962 |
| Gradient Boosting (Tuned) | **83.408** | 93.683 | 134.393 | 17,91 | 0,4810 |

*Sumber: [README eksperimen #112](../reports/experiments/issue-112/README.md), [metrik holdout kohort 544](../reports/experiments/issue-112/cohort-544/metrics.csv), dan [skor CV kohort 544](../reports/experiments/issue-112/cohort-544/cv_scores.csv). Sumber melaporkan mean CV MAE, tanpa SD antar-fold. Kohort sensitivitas dan holdout-nya berbeda dari Tabel 1.*

Pada kohort sensitivitas, nilai metrik berbeda dari kohort primer. Hal ini menggarisbawahi pentingnya menyebutkan definisi kohort bersama hasil; kedua tabel tidak boleh digabungkan atau diperlakukan sebagai satu evaluasi.

### 3. Ablation fitur dan validasi antar-kecamatan

**Tabel 3. Ablation Random Forest berparameter tetap dengan lima fold grouped pada data latih: kohort primer N=523 (418 latih) dan sensitivitas N=544 (435 latih). MAE dalam Rp/bulan; nilai dalam kurung adalah SD antar-fold.**

| Kohort | Skenario | Jumlah fitur | CV MAE mean ± SD (Rp) | Perubahan MAE vs lengkap (Rp) |
|---|---|---:|---:|---:|
| 523 (418 latih) | Lengkap | 21 | 82.414 ± 4.590 | 0 |
| 523 (418 latih) | Tanpa fasilitas dan skor | 8 | 98.446 ± 12.010 | +16.032 |
| 523 (418 latih) | Tanpa jarak dan indeks | 16 | 80.799 ± 5.111 | −1.615 |
| 544 (435 latih) | Lengkap | 21 | 87.779 ± 10.063 | 0 |
| 544 (435 latih) | Tanpa fasilitas dan skor | 8 | 120.551 ± 19.305 | +32.771 |
| 544 (435 latih) | Tanpa jarak dan indeks | 16 | 84.840 ± 9.241 | −2.939 |

*Sumber: [README eksperimen #133](../reports/experiments/issue-133/README.md), [ringkasan ablation kohort 523](../reports/experiments/issue-133/cohort-523/ablation_summary.csv), [fold ablation kohort 523](../reports/experiments/issue-133/cohort-523/ablation_folds.csv), [ringkasan ablation kohort 544](../reports/experiments/issue-133/cohort-544/ablation_summary.csv), dan [fold ablation kohort 544](../reports/experiments/issue-133/cohort-544/ablation_folds.csv). Random Forest berparameter tetap; fold sama dalam setiap skenario dan preprocessing dipelajari dari data latih.*

Penghapusan blok fasilitas dan skor menaikkan MAE pada kelima fold di kedua kohort. Penghapusan blok jarak dan indeks menurunkan MAE pada empat dari lima fold di masing-masing kohort, tetapi besar efeknya bervariasi antar-fold. Temuan tersebut berlaku untuk model, parameter, fitur, dan split yang diuji; hasil ini tidak membuktikan bahwa fasilitas atau jarak menyebabkan perubahan harga, dan tidak dengan sendirinya menetapkan perubahan pada kontrak fitur produksi.

**Tabel 4. Validasi leave-one-district-out dengan Random Forest tetap 21 fitur pada bagian latih untuk 16 kecamatan. Konfigurasi: `n_estimators=150`, `max_depth=6`, `min_samples_leaf=2`, `random_state=42`, `n_jobs=1`. N adalah jumlah observasi kecamatan yang ditahan; MAE dalam Rp/bulan.**

| Kecamatan | N 523 | MAE 523 (Rp) | N 544 | MAE 544 (Rp) |
|---|---:|---:|---:|---:|
| Ajibata | 21 | 53.614 | 20 | 55.951 |
| Balige | 159 | 99.503 | 172 | 98.810 |
| Bonatua Lunasi | 6 | 35.392 | 5 | 39.879 |
| Borbor | 20 | 132.481 | 19 | 133.527 |
| Habinsaran | 13 | 100.802 | 14 | 94.793 |
| Laguboti | 103 | 85.644 | 108 | 93.991 |
| Lumban Julu | 10 | 57.534 | 8 | 45.735 |
| Nassau | 4 | 56.867 | 6 | 55.687 |
| Parmaksian | 8 | 53.098 | 4 | 56.629 |
| Pintu Pohan Meranti | 5 | 56.074 | 5 | 68.258 |
| Porsea | 28 | 65.021 | 28 | 68.919 |
| Siantar Narumonda | 10 | 66.501 | 8 | 71.597 |
| Sigumpar | 4 | 40.881 | 8 | 68.259 |
| Silaen | 15 | 71.083 | 16 | 94.331 |
| Tampahan | 9 | 71.258 | 7 | 97.679 |
| Uluan | 3 | 47.081 | 7 | 51.113 |
| **MAE berbobot (total N latih)** | **418** | **85.997** | **435** | **90.106** |

*Sumber: [README eksperimen #133](../reports/experiments/issue-133/README.md), [CSV validasi kohort 523](../reports/experiments/issue-133/cohort-523/district_validation.csv), dan [CSV validasi kohort 544](../reports/experiments/issue-133/cohort-544/district_validation.csv). Setiap kecamatan ditahan utuh dari bagian latih; angka total adalah MAE berbobot.*

Dari nilai asli `n_validation` dan `mae_rp` pada CSV sebelum pembulatan, MAE berbobot adalah Rp85.996,51 (N=418) pada kohort primer dan Rp90.105,84 (N=435) pada kohort sensitivitas; tabel menampilkannya ke Rupiah terdekat. MAE berbeda antar-kecamatan pada validasi ini. Ukuran kelompok tidak seimbang, termasuk beberapa kecamatan dengan N sangat kecil. Evaluasi ini menahan kecamatan dari satu periode survei; hasilnya bukan validasi pada periode waktu baru atau wilayah di luar Kabupaten Toba.

### 4. Feature importance model produksi

**Tabel 5. Tiga feature importance teratas Random Forest produksi 21 fitur pada kohort primer N=523 (model dilatih pada 418 data latih). Importance dinyatakan sebagai proporsi (%) dan dihitung dengan mean decrease in impurity (`squared_error`).**

| Fitur | Importance (%) |
|---|---:|
| Skor kelengkapan fasilitas | 57,04 |
| Luas kamar (`luas_kamar_m2`) | 16,56 |
| Indeks aksesibilitas lokasi | 4,39 |

*Sumber: [model card](../models/model_card.md) dan [tuning report](../models/tuning_report.json). Metode: mean decrease in impurity dengan kriteria regresi `squared_error`; estimator yang dirujuk adalah Random Forest Regressor (Tuned), bukan Gradient Boosting.*

Pada estimator Random Forest produksi, importance terbesar di antara fitur yang dicatat adalah skor kelengkapan fasilitas, diikuti luas kamar dan indeks aksesibilitas. Importance ini menjelaskan pembagian impurity dalam model; nilainya bukan persentase kontribusi kausal terhadap harga dan bukan slope Rupiah.

### 5. Eksperimen hedonik OLS dan Ridge dengan 40 fitur

Bagian ini melaporkan eksperimen hedonik #29 secara terpisah dari tabel model produksi. Model menggunakan 40 fitur, split grouped 418/105, serta lima fold grouped pada data latih. Ridge menggunakan StandardScaler yang dipelajari pada data latih tiap fold dan nilai alpha dipilih berdasarkan CV MAE. Koefisien Ridge pada tabel slope dikembalikan ke satuan fitur asal (Rupiah per unit input), bukan dilaporkan sebagai koefisien terstandardisasi.

**Tabel 6. Perbandingan model hedonik 40 fitur pada kohort 523 (418 latih, 105 holdout). CV MAE menggunakan lima fold grouped; MAE dan RMSE dalam Rp/bulan.**

| Model hedonik | CV MAE (Rp) | Holdout MAE (Rp) | Holdout RMSE (Rp) | Holdout MAPE (%) | Holdout R² |
|---|---:|---:|---:|---:|---:|
| OLS | 78.727,88 | 74.556,66 | 91.986,50 | 11,03 | 0,6793 |
| Ridge (`alpha=10`) | **78.302,84** | **74.303,62** | **91.771,73** | **10,99** | **0,6808** |

*Sumber: [README eksperimen #29](../reports/experiments/issue-29/README.md), [JSON grouped metrik dan koefisien](../reports/experiments/issue-29/mlr_coefficients_grouped.json), dan [laporan MLR](../docs/laporan-multiple-linear-regression.md). Ridge alpha 10 dipilih berdasarkan CV MAE di antara kandidat hedonik OLS dan Ridge.*

Pada run ini, holdout MAE Ridge sekitar Rp253 lebih rendah daripada OLS. Selisih tersebut hanya mendeskripsikan holdout yang dievaluasi dan tidak membuktikan bahwa keunggulan yang sama akan bertahan pada sampel lain. Metrik pada tabel ini tidak dibandingkan langsung dengan Tabel 1 karena jumlah dan definisi fiturnya berbeda.

**Tabel 7. Contoh slope OLS dan Ridge pada eksperimen hedonik 40 fitur, kohort N=523 (418 latih, 105 holdout). Model dan Ridge alpha dipilih dengan lima fold grouped CV; koefisien fit akhir memakai data latih. Slope menyatakan asosiasi prediksi tarif (Rp/bulan) per satu unit perubahan fitur atau perbandingan kategori.**

| Perubahan fitur | Slope OLS (Rp/bulan) | Slope Ridge (`alpha=10`, Rp/bulan) |
|---|---:|---:|
| Luas kamar bertambah 1 m² | +8.364,13 | +8.191,62 |
| Ada AC dibanding tanpa AC | +219.999,91 | +215.415,44 |
| Ada Wi-Fi dibanding tanpa Wi-Fi | +66.345,30 | +65.769,84 |
| Kamar mandi dalam dibanding kategori tanpa kamar mandi dalam | +39.280,58 | +37.822,22 |
| Penyewa mahasiswa dibanding pekerja | −18.900,72 | −17.662,00 |
| Jarak ke jalan raya bertambah 1 meter | −46,31 | −44,91 |

*Sumber: [README eksperimen #29](../reports/experiments/issue-29/README.md), [JSON grouped metrik dan koefisien](../reports/experiments/issue-29/mlr_coefficients_grouped.json), dan [laporan MLR](../docs/laporan-multiple-linear-regression.md). Slope Ridge dikembalikan ke satuan input asal; keduanya merupakan asosiasi kondisional, bukan efek kausal.*

Koefisien menunjukkan asosiasi kondisional dalam model dengan prediktor lain dipertahankan tetap, bukan perubahan tarif yang disebabkan oleh fitur. Interpretasi juga bergantung pada kategori referensi. Indikator fasilitas dan jumlah fasilitas dapat tumpang tindih sehingga koefisien individual perlu dibaca bersama spesifikasi model.

### 6. Analisis residual holdout agregat

Residual didefinisikan sebagai nilai aktual dikurangi prediksi. Residual positif berarti prediksi lebih rendah daripada aktual; residual negatif berarti prediksi lebih tinggi. Untuk keluaran publik, 105 holdout diringkas menjadi 10 kelompok berisi 10–11 observasi dan nilai Rupiah dibulatkan ke Rp5.000.

**Tabel 8. Ringkasan residual holdout agregat pada split grouped untuk model produksi 21 fitur dan hedonik 40 fitur. Setiap model memakai N=105; residual diringkas dalam 10 bin berisi 10–11 observasi, dengan mean dan SD dibulatkan ke Rp5.000. MAE, RMSE, dan residual dalam Rp/bulan.**

| Model dan ruang fitur | Holdout MAE (Rp) | Holdout RMSE (Rp) | Mean residual (Rp) | SD residual (Rp) | Kelompok residual positif tertinggi | Kelompok residual negatif terendah |
|---|---:|---:|---:|---:|---|---|
| Gradient Boosting, produksi 21 fitur (#112) | 74.756,32 | 92.337,93 | +15.000 | 90.000 | Kelompok 4, N=11, +65.000 | Kelompok 1, N=11, −20.000 |
| OLS, hedonik 40 fitur (Issue #29; PR #148) | 74.556,66 | 91.986,50 | +10.000 | 90.000 | Kelompok 8, N=10, +70.000 | Kelompok 10, N=10, −50.000 |
| Ridge `alpha=10`, hedonik 40 fitur (Issue #29; PR #148) | 74.303,62 | 91.771,73 | +10.000 | 90.000 | Kelompok 8, N=10, +70.000 | Kelompok 10, N=10, −55.000 |

*Sumber: [laporan MLR](../docs/laporan-multiple-linear-regression.md), ringkasan residual [Gradient Boosting produksi](../reports/figures/issue-18/grouped/gb_prod_residual_summary_aggregate.json), [OLS hedonik](../reports/figures/issue-18/grouped/mlr_ols_residual_summary_aggregate.json), [Ridge hedonik](../reports/figures/issue-18/grouped/mlr_ridge_residual_summary_aggregate.json), serta CSV bin residual [GB](../reports/figures/issue-18/grouped/gb_prod_residual_bins_aggregate.csv), [OLS](../reports/figures/issue-18/grouped/mlr_ols_residual_bins_aggregate.csv), dan [Ridge](../reports/figures/issue-18/grouped/mlr_ridge_residual_bins_aggregate.csv). Gambar residual merupakan ringkasan agregat, bukan titik kasus individual.*

Ringkasan ini menggambarkan error pada holdout tertentu. Rata-rata residual yang positif tidak dengan sendirinya menunjukkan bias di luar sampel, dan kelompok residual bukan kategori kewajaran harga.

#### Gambar hasil evaluasi

**Gambar 1. Tarif aktual dan prediksi Gradient Boosting produksi (21 fitur) pada holdout grouped.** N=105 dalam 10 kelompok; sumbu x adalah rata-rata tarif aktual dan sumbu y rata-rata prediksi (Rp/bulan), dibulatkan ke Rp5.000. Sumber: [run #112](../reports/experiments/issue-112/README.md); [file grafik](../reports/figures/issue-18/grouped/gb_prod_actual_vs_predicted_aggregate.png).

![Gambar 1. Aktual vs prediksi, Gradient Boosting produksi 21 fitur](../reports/figures/issue-18/grouped/gb_prod_actual_vs_predicted_aggregate.png)

**Gambar 2. Residual agregat Gradient Boosting produksi (21 fitur) pada holdout grouped.** N=105; sumbu x adalah rata-rata prediksi per bin dan sumbu y rata-rata residual aktual−prediksi (Rp/bulan); 10 bin berisi N=10–11, dibulatkan ke Rp5.000. Sumber: [run #112](../reports/experiments/issue-112/README.md), [ringkasan residual](../reports/figures/issue-18/grouped/gb_prod_residual_summary_aggregate.json), [CSV bin](../reports/figures/issue-18/grouped/gb_prod_residual_bins_aggregate.csv).

![Gambar 2. Residual agregat, Gradient Boosting produksi 21 fitur](../reports/figures/issue-18/grouped/gb_prod_residual_aggregate.png)

**Gambar 3. Tarif aktual dan prediksi OLS hedonik (40 fitur) pada holdout grouped.** N=105 dalam 10 kelompok; sumbu x adalah rata-rata tarif aktual dan sumbu y rata-rata prediksi (Rp/bulan), dibulatkan ke Rp5.000. Sumber: [eksperimen Issue #29, diimplementasikan melalui PR #148](../reports/experiments/issue-29/README.md), [JSON grouped metrik](../reports/experiments/issue-29/mlr_coefficients_grouped.json).

![Gambar 3. Aktual vs prediksi, OLS hedonik 40 fitur](../reports/figures/issue-18/grouped/mlr_ols_actual_vs_predicted_aggregate.png)

**Gambar 4. Residual agregat OLS hedonik (40 fitur) pada holdout grouped.** N=105; sumbu x adalah rata-rata prediksi per bin dan sumbu y rata-rata residual aktual−prediksi (Rp/bulan); 10 bin berisi N=10–11, dibulatkan ke Rp5.000. Sumber: [eksperimen Issue #29, diimplementasikan melalui PR #148](../reports/experiments/issue-29/README.md), [ringkasan residual](../reports/figures/issue-18/grouped/mlr_ols_residual_summary_aggregate.json), [CSV bin](../reports/figures/issue-18/grouped/mlr_ols_residual_bins_aggregate.csv).

![Gambar 4. Residual agregat, OLS hedonik 40 fitur](../reports/figures/issue-18/grouped/mlr_ols_residual_aggregate.png)

**Gambar 5. Tarif aktual dan prediksi Ridge hedonik (`alpha=10`, 40 fitur) pada holdout grouped.** N=105 dalam 10 kelompok; sumbu x adalah rata-rata tarif aktual dan sumbu y rata-rata prediksi (Rp/bulan), dibulatkan ke Rp5.000. Sumber: [eksperimen Issue #29, diimplementasikan melalui PR #148](../reports/experiments/issue-29/README.md), [JSON grouped metrik](../reports/experiments/issue-29/mlr_coefficients_grouped.json).

![Gambar 5. Aktual vs prediksi, Ridge hedonik 40 fitur](../reports/figures/issue-18/grouped/mlr_ridge_actual_vs_predicted_aggregate.png)

**Gambar 6. Residual agregat Ridge hedonik (`alpha=10`, 40 fitur) pada holdout grouped.** N=105; sumbu x adalah rata-rata prediksi per bin dan sumbu y rata-rata residual aktual−prediksi (Rp/bulan); 10 bin berisi N=10–11, dibulatkan ke Rp5.000. Sumber: [eksperimen Issue #29, diimplementasikan melalui PR #148](../reports/experiments/issue-29/README.md), [ringkasan residual](../reports/figures/issue-18/grouped/mlr_ridge_residual_summary_aggregate.json), [CSV bin](../reports/figures/issue-18/grouped/mlr_ridge_residual_bins_aggregate.csv).

![Gambar 6. Residual agregat, Ridge hedonik 40 fitur](../reports/figures/issue-18/grouped/mlr_ridge_residual_aggregate.png)

## Pembahasan (Discussion)

### 7. Pembahasan hasil dan keterbatasan

Hasil eksperimen produksi dan hedonik menjawab pertanyaan yang berbeda. Model produksi 21 fitur dipilih untuk penggunaan estimasi berdasarkan CV MAE. Model hedonik 40 fitur menyajikan koefisien yang lebih rinci untuk membahas asosiasi kondisional. Karena spesifikasi, tujuan, dan konfigurasi model berbeda, perbedaan MAE di antara kedua kelompok bukan bukti bahwa satu ruang fitur secara umum lebih baik.

Pada ablation, penghapusan blok fasilitas meningkatkan CV MAE dalam kedua kohort, sedangkan penghapusan blok jarak sedikit menurunkannya pada konfigurasi yang diuji. Validasi antar-kecamatan juga memperlihatkan MAE yang berbeda menurut kecamatan dan ukuran kelompok. Temuan ini dapat menjadi bahan pembahasan kinerja model pada data yang tersedia, tetapi tidak membuktikan dampak kausal fitur atau kinerja pada daerah maupun periode baru.

Interpretasi harus mempertimbangkan keterbatasan berikut:

- Kohort primer 523 menggunakan filter IQR harga historis; kohort 544 tanpa filter dilaporkan sebagai sensitivitas terpisah.
- Seluruh observasi berasal dari satu periode survei. Validasi antar-kecamatan tetap menggunakan observasi dari periode yang sama.
- Grup properti dibentuk dari proksi nama kos, kecamatan, dan desa/kelurahan; identitas fisik properti yang ambigu belum dapat dipastikan.
- Jumlah observasi per kecamatan tidak seimbang; beberapa kelompok validasi sangat kecil.
- Feature importance dan slope adalah ukuran model/asosiasi, bukan bukti sebab-akibat.
- Residual yang disajikan untuk publik telah diagregasi demi privasi; interpretasi kasus individual tidak didukung oleh gambar dan tabel publik.
- Perbandingan dengan penelitian terdahulu belum ditulis karena target jurnal dan daftar referensi masih menunggu kesepakatan Issue #90.

### Status kriteria Issue #114

- Tabel empat model produksi, ablation, dan validasi antar-kecamatan sudah disusun dari hasil yang tercatat.
- Pemisahan 21 fitur produksi dan 40 fitur hedonik dinyatakan eksplisit pada protokol, judul tabel, dan pembahasan.
- Slope, residual, feature importance, metode, jumlah observasi, serta keterbatasan ditautkan ke sumber run terkait.
- Tabel dan gambar diberi nomor, judul, satuan/metode, N, dan tautan ke sumber eksperimen atau artefak pendukung.
- Konfigurasi model leave-one-district-out dan presisi MAE berbobot dari CSV sumber dicantumkan.
- Perbandingan literatur belum dimasukkan sampai Issue #90 menyepakati target serta referensi yang dapat diverifikasi; tidak ada angka atau hasil penelitian terdahulu yang ditambahkan.
