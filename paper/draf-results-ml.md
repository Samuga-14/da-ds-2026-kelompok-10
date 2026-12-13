# Draf Results and Discussion Pemodelan ML (#114)

Draf ini diserahkan ke #59 (naskah induk). Protokol: split grouped per grup properti, kohort primer N = 523 (418 latih, 105 holdout), GroupKFold lima lipatan pada data latih. Analisis sensitivitas memakai kohort N = 544 (435 latih, 109 holdout) tanpa filter IQR harga global. Eksperimen hedonik memakai 40 fitur dan dilaporkan terpisah dari model produksi 21 fitur. Semua nilai dalam Rp per bulan kecuali dinyatakan lain. Sumber tiap tabel tercantum di bawahnya dan dirangkum pada bagian "Jejak sumber".

## 1. Kinerja model produksi 21 fitur

Tabel 1 menunjukkan kinerja empat model pada 21 fitur. Gradient Boosting dipilih sebagai model produksi karena memiliki rata-rata CV MAE terendah (Rp80.621 ± 4.781). Random Forest memiliki MAE holdout yang lebih rendah (Rp71.504 dibanding Rp74.756), tetapi holdout bukan dasar pemilihan model. Hasil ini mendukung pemilihan Gradient Boosting menurut CV MAE, bukan klaim bahwa model itu terbaik pada semua metrik holdout. Linear Regression dan Ridge menghasilkan kinerja yang hampir sama dan tertinggal dari kedua model berbasis pohon pada semua metrik (R² holdout 0,5400 dan 0,5409).

**Tabel 1.** Kinerja empat model pada 21 fitur (N = 523; 418 latih, 105 holdout).

| Model | CV MAE (rata-rata ± SD) | MAE holdout | RMSE holdout | MAPE holdout (%) | R² holdout |
|---|---|---|---|---|---|
| Linear Regression | 88.253 ± 7.181 | 84.659 | 110.174 | 13,08 | 0,5400 |
| Ridge Regression | 88.225 ± 7.096 | 84.626 | 110.057 | 13,06 | 0,5409 |
| Random Forest (Tuned) | 81.915 ± 3.987 | 71.504 | 89.193 | 10,63 | 0,6985 |
| Gradient Boosting (Tuned) | 80.621 ± 4.781 | 74.756 | 92.338 | 11,22 | 0,6769 |

Sumber: `models/tuning_report.json`, `models/model_card.md`, `reports/experiments/issue-112/README.md`.

Konfigurasi terpilih: Ridge alpha = 5; Random Forest n_estimators = 250, max_depth = 10, min_samples_split = 8, min_samples_leaf = 2; Gradient Boosting n_estimators = 100, learning_rate = 0,05, max_depth = 3, subsample = 0,8. Sumber: `models/tuning_report.json`.

## 2. Analisis sensitivitas kohort 544

Kohort ini tidak memakai filter IQR harga global (435 latih, 109 holdout). Gradient Boosting kembali memiliki CV MAE terkecil sehingga urutan pemilihan model tidak berubah. Nilai kohort ini tidak digabung dengan Tabel 1 karena definisi kohort dan holdout-nya berbeda.

**Tabel 2.** Kinerja pada kohort sensitivitas (N = 544).

| Model | CV MAE | MAE holdout | RMSE holdout | MAPE holdout (%) | R² holdout |
|---|---|---|---|---|---|
| Linear Regression | 90.403 | 94.788 | 123.841 | 17,70 | 0,5593 |
| Ridge Regression | 90.234 | 94.960 | 123.720 | 17,73 | 0,5602 |
| Random Forest (Tuned) | 86.491 | 93.039 | 132.418 | 17,98 | 0,4962 |
| Gradient Boosting (Tuned) | 83.408 | 93.683 | 134.393 | 17,91 | 0,4810 |

Sumber: `reports/experiments/issue-112/README.md`. README tersebut hanya mencantumkan satu nilai CV MAE per model pada kohort ini sehingga SD antar-lipatan tidak dilaporkan.

## 3. Ablation fitur

Ablation memakai Random Forest berparameter tetap (n_estimators = 150, max_depth = 6, min_samples_leaf = 2, random_state = 42, n_jobs = 1) dan lima lipatan grouped yang sama pada data latih. Penghilangan blok fasilitas dan skor beriringan dengan kenaikan CV MAE pada kedua kohort. Penghilangan blok jarak dan indeks menghasilkan penurunan kecil pada rata-rata CV MAE pada model dan split yang diuji. Hasil ini menggambarkan sensitivitas model terhadap blok fitur pada konfigurasi tersebut; hasilnya bukan bukti sebab-akibat dan tidak mengubah kontrak fitur produksi.

**Tabel 3.** Ablation Random Forest berparameter tetap.

| Kohort | Skenario | Jumlah fitur | CV MAE (rata-rata ± SD) | Perubahan vs. lengkap |
|---|---|---|---|---|
| 523 | Lengkap | 21 | 82.414 ± 4.590 | 0 |
| 523 | Tanpa fasilitas dan skor | 8 | 98.446 ± 12.010 | +16.032 |
| 523 | Tanpa jarak dan indeks | 16 | 80.799 ± 5.111 | −1.615 |
| 544 | Lengkap | 21 | 87.779 ± 10.063 | 0 |
| 544 | Tanpa fasilitas dan skor | 8 | 120.551 ± 19.305 | +32.771 |
| 544 | Tanpa jarak dan indeks | 16 | 84.840 ± 9.241 | −2.939 |

Sumber: `reports/experiments/issue-133/README.md`. Nilai RF lengkap pada Tabel 3 (Rp82.414 ± 4.590) berbeda dari RF Tuned pada Tabel 1 (Rp81.915 ± 3.987) karena konfigurasi berbeda: #112 memakai RF Tuned (250 estimator), #133 memakai parameter tetap di atas. Keduanya tidak digabung.

## 4. Validasi antar-kecamatan

Validasi leave-one-district-out memakai Random Forest tetap 21 fitur pada bagian latih untuk 16 kecamatan. MAE berbobot (menurut N latih) adalah Rp85.997 pada kohort 523 dan Rp90.106 pada kohort 544. Ukuran kecamatan tidak seimbang dan beberapa kecamatan bersampel sangat kecil sehingga MAE per kecamatan tidak sama presisinya. Validasi ini menahan kecamatan dari satu periode survei; ia tidak menguji periode waktu atau wilayah baru.

**Tabel 4.** Validasi leave-one-district-out (Rp/bulan).

| Kecamatan | N (523) | MAE (523) | N (544) | MAE (544) |
|---|---|---|---|---|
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
| **MAE berbobot (total N latih)** | 418 | 85.997 | 435 | 90.106 |

Sumber: `reports/experiments/issue-133/README.md`, `reports/experiments/issue-133/cohort-523/district_validation.csv`, `reports/experiments/issue-133/cohort-544/district_validation.csv`.

## 5. Feature importance

Pada Random Forest (Tuned), skor kelengkapan fasilitas memiliki importance tertinggi, disusul luas kamar dan indeks aksesibilitas lokasi. Skor kelengkapan fasilitas adalah gabungan indikator fasilitas dengan bobot yang ditetapkan di awal sehingga nilainya mewakili kelompok fasilitas dan tidak dapat dipisahkan menjadi pengaruh tiap fasilitas. Nilai ini adalah ukuran pembagian impurity (mean decrease in impurity) pada 418 data latih, bukan pengaruh kausal, dan bukan importance dari Gradient Boosting yang menjadi model produksi.

**Tabel 5.** Tiga fitur teratas Random Forest (Tuned), 21 fitur.

| Peringkat | Fitur | Importance (%) |
|---|---|---|
| 1 | Skor kelengkapan fasilitas | 57,04 |
| 2 | Luas kamar (m²) | 16,56 |
| 3 | Indeks aksesibilitas lokasi | 4,39 |

Sumber: `models/model_card.md`, `models/tuning_report.json`.

## 6. Eksperimen hedonik 40 fitur

Eksperimen hedonik memakai 40 fitur (25 fitur inti dan 15 dummy kecamatan, Balige sebagai acuan) pada kohort 523 dengan split grouped 418/105 dan lima lipatan grouped. Ridge memakai StandardScaler yang dipelajari dari data latih pada setiap lipatan; koefisien dikembalikan ke satuan asli fitur. Ridge (alpha = 10) memiliki CV MAE sedikit lebih rendah daripada OLS (Rp78.303 dibanding Rp78.728) dan MAE holdout yang lebih rendah sekitar Rp253. Selisih ini kecil dan berlaku pada holdout yang diamati. Metrik Tabel 6 tidak dibandingkan langsung dengan Tabel 1 karena ruang fitur dan tujuan analisis berbeda: model produksi untuk prediksi, model hedonik untuk menafsirkan asosiasi.

**Tabel 6.** Kinerja model hedonik 40 fitur (N = 523; 418 latih, 105 holdout).

| Model | CV MAE | MAE holdout | RMSE holdout | MAPE holdout (%) | R² holdout |
|---|---|---|---|---|---|
| OLS | 78.727,88 | 74.556,66 | 91.986,50 | 11,03 | 0,6793 |
| Ridge (alpha = 10) | 78.302,84 | 74.303,62 | 91.771,73 | 10,99 | 0,6808 |

**Tabel 7.** Contoh slope hedonik: asosiasi per perubahan satu unit dengan prediktor lain tetap (Rp/bulan).

| Perubahan | Slope OLS | Slope Ridge (alpha = 10) |
|---|---|---|
| Luas kamar +1 m² | +8.364,13 | +8.191,62 |
| Ada AC dibanding tanpa AC | +219.999,91 | +215.415,44 |
| Ada Wi-Fi dibanding tanpa Wi-Fi | +66.345,30 | +65.769,84 |
| Kamar mandi dalam dibanding tidak | +39.280,58 | +37.822,22 |
| Penyewa mahasiswa dibanding pekerja | −18.900,72 | −17.662,00 |
| Jarak ke jalan raya +1 m | −46,31 | −44,91 |

Sumber: `reports/experiments/issue-29/README.md`, `docs/laporan-multiple-linear-regression.md`. Koefisien ini menunjukkan asosiasi bersyarat dalam spesifikasi model, bukan perubahan tarif yang disebabkan oleh atribut. Interpretasi kategori mengikuti kategori referensi model. Standar error dan uji signifikansi belum tersedia.

## 7. Residual holdout agregat

Untuk publikasi, 105 observasi holdout diringkas dalam 10 kelompok berisi 10–11 observasi, dan residual agregat dibulatkan ke Rp5.000. Residual didefinisikan sebagai aktual dikurangi prediksi; residual positif berarti model memprediksi lebih rendah daripada aktual. Pada Gradient Boosting produksi, rata-rata residual holdout adalah sekitar +Rp15.000 dengan simpangan baku sekitar Rp90.000; tujuh dari sepuluh kelompok memiliki residual rata-rata positif. Nilai positif ini menggambarkan kecenderungan memprediksi lebih rendah pada holdout yang diamati dan tidak membuktikan bias pada populasi lain. Grafik agregat tidak mendukung interpretasi kasus individual.

**Tabel 8.** Ringkasan residual holdout agregat (N = 105 per model).

| Model dan ruang fitur | MAE holdout | RMSE holdout | Mean residual | SD residual | Kelompok positif tertinggi | Kelompok negatif terendah |
|---|---|---|---|---|---|---|
| Gradient Boosting, produksi 21 fitur | 74.756,32 | 92.337,93 | +15.000 | 90.000 | Kelompok 4 (N = 11), +65.000 | Kelompok 1 (N = 11), −20.000 |
| OLS, hedonik 40 fitur | 74.556,66 | 91.986,50 | +10.000 | 90.000 | Kelompok 8 (N = 10), +70.000 | Kelompok 10 (N = 10), −50.000 |
| Ridge alpha = 10, hedonik 40 fitur | 74.303,62 | 91.771,73 | +10.000 | 90.000 | Kelompok 8 (N = 10), +70.000 | Kelompok 10 (N = 10), −55.000 |

Sumber: `reports/figures/issue-18/grouped/gb_prod_residual_summary_aggregate.json`, `mlr_ols_residual_summary_aggregate.json`, `mlr_ridge_residual_summary_aggregate.json`, `docs/laporan-multiple-linear-regression.md`.

**Gambar yang dipakai** (semua di `reports/figures/issue-18/grouped/`):

- Gambar 1. Aktual dan prediksi Gradient Boosting produksi: `gb_prod_actual_vs_predicted_aggregate.png`
- Gambar 2. Residual agregat Gradient Boosting produksi: `gb_prod_residual_aggregate.png`
- Gambar 3. Aktual dan prediksi OLS hedonik: `mlr_ols_actual_vs_predicted_aggregate.png`
- Gambar 4. Residual agregat OLS hedonik: `mlr_ols_residual_aggregate.png`
- Gambar 5. Aktual dan prediksi Ridge hedonik: `mlr_ridge_actual_vs_predicted_aggregate.png`
- Gambar 6. Residual agregat Ridge hedonik: `mlr_ridge_residual_aggregate.png`

Judul di dalam gambar OLS dan Ridge memakai label generik ("Linear Regression (Baseline)") dan tidak menampilkan jumlah fitur maupun alpha; keterangan gambar harus menyebut "hedonik 40 fitur" agar tidak tertukar dengan model produksi.

## 8. Protokol yang tidak boleh dicampur

Laporan MLR menyimpan hasil historis dari split acak 80:20 dengan 40 fitur (misalnya OLS CV MAE Rp73.949,31 dan MAE uji Rp74.982,14; Ridge alpha = 1 CV MAE Rp73.676,97 dan MAE uji Rp74.629,41). Hasil arsip itu terikat pada protokol historisnya dan tidak dipakai untuk menggantikan hasil grouped pada Tabel 1–8. Hasil split acak 21 fitur pada versi lama naskah (Random Forest MAE Rp69.786, R² 0,6749) juga tidak dipakai.

## 9. Pembahasan

Pola pada data Toba sejalan dengan studi terdahulu bahwa fasilitas kamar, terutama AC dan kamar mandi dalam, berhubungan dengan harga sewa yang lebih tinggi [5], [6], dan keunggulan model berbasis pohon atas regresi linear sejalan dengan hasil di Batam [10]. R² holdout Random Forest (0,6985) dan Gradient Boosting (0,6769) berada pada kisaran yang sama dengan R² terbaik studi di Jakarta (0,6333) [5]. Perbandingan ini terbatas karena ruang evaluasinya berbeda: penelitian ini melaporkan R² pada holdout grouped per properti di Kabupaten Toba, sedangkan [5] memakai data, fitur, dan prosedur evaluasi yang berbeda di Jakarta. Selisih kinerja Random Forest dan Gradient Boosting kecil, sehingga pemilihan Gradient Boosting melalui CV MAE tidak boleh dibaca sebagai keunggulan pada setiap metrik. Ablation dan validasi antar-kecamatan menunjukkan bahwa blok fasilitas dan skor paling berkaitan dengan akurasi prediksi, dan bahwa kesalahan prediksi berbeda cukup besar antarkecamatan (misalnya Borbor dan Habinsaran lebih tinggi daripada Ajibata dan Bonatua Lunasi), tetapi ukuran sampel kecamatan yang kecil membatasi kepastian angka per kecamatan.

## 10. Keterbatasan

1. Data berasal dari satu periode survei; belum ada validasi temporal maupun eksternal.
2. Pengelompokan properti memakai proksi nama kos, kecamatan, dan desa/kelurahan sehingga identitas fisik properti yang ambigu belum dapat dipastikan.
3. Sebaran sampel tidak merata antarkecamatan dan beberapa kecamatan bersampel kecil.
4. Kohort primer memakai filter IQR harga; analisis tanpa filter dilaporkan terpisah (N = 544).
5. Hanya 13 unit ber-AC pada data siap model sehingga koefisien dan importance AC kurang stabil.
6. Harga dilaporkan penghuni, bukan pemilik kos.
7. Koefisien hedonik, importance, dan ablation menunjukkan asosiasi, bukan sebab-akibat; koefisien belum dilengkapi galat baku dan uji signifikansi.
8. Residual publik diagregasi demi privasi sehingga kasus individual tidak dapat ditafsirkan dari grafik.

## 11. Kesimpulan bagian ini

Pada kohort primer (N = 523; 418 latih, 105 holdout), Gradient Boosting 21 fitur dipilih berdasarkan rata-rata CV MAE terendah (Rp80.621 per bulan), sedangkan Random Forest memiliki MAE holdout lebih rendah (Rp71.504 dibanding Rp74.756). Hasil ini konsisten pada kohort sensitivitas 544 untuk pemilihan berdasarkan CV MAE. Pada eksperimen hedonik 40 fitur, Ridge (alpha = 10) sedikit lebih baik daripada OLS. Hasilnya menggambarkan asosiasi prediktif pada data survei, bukan hubungan sebab-akibat.

## Daftar rujukan yang dipakai di bagian ini

[5] Syawaludin and A. B. Sunu W.A., "Perbandingan model ensemble learning dalam memprediksi harga sewa indekos di Jakarta," J. Inform. dan Tek. Elektro Terapan, vol. 13, no. 3S1, pp. 1453–1463, 2025, doi: 10.23960/jitet.v13i3S1.7737.

[6] H. I. Muntazhar, I. R. Setiawan, and Prajoko, "Analisis faktor penentu harga indekos di Kota Sukabumi menggunakan algoritma random forest regressor," J. Inform. dan Tek. Elektro Terapan, vol. 14, no. 3, 2026, doi: 10.23960/jitet.v14i3.10720.

[10] Y. Christian, Herman, and Jerry, "Rental price prediction of boarding houses in Batam City using linear regression and random forest algorithms," J. Appl. Inform. Comput., vol. 7, no. 2, pp. 263–270, Dec. 2023, doi: 10.30871/jaic.v7i2.6732.

## Jejak sumber

| Tabel | Sumber | Status verifikasi |
|---|---|---|
| 1 | `models/tuning_report.json`, `models/model_card.md`, README #112 | Terverifikasi; angka CV dan holdout cocok |
| 2 | README #112 | Terverifikasi; angka CV dan seluruh metrik holdout cocok |
| 3 | README #133 | Terverifikasi; nilai ablation dan konfigurasi cocok |
| 4 | README #133, `district_validation.csv` (cohort-523 dan cohort-544) | Terverifikasi; jumlah sampel dan MAE per kecamatan cocok dengan README |
| 5 | `models/model_card.md`, `models/tuning_report.json` | Terverifikasi; feature importance cocok dengan sumber |
| 6 dan 7 | README #29, `docs/laporan-multiple-linear-regression.md` | Terverifikasi; metrik dan koefisien cocok dengan sumber |
| 8 | JSON ringkasan residual `reports/figures/issue-18/grouped/` | Terverifikasi; ketiga model cocok dengan JSON agregat |
