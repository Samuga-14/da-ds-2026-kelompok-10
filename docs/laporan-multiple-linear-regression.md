# Laporan Eksperimen Multiple Linear Regression (MLR) — TobaKost

## 1. Tujuan

Eksperimen ini membangun dan mengevaluasi model Multiple Linear Regression (MLR) untuk memprediksi `harga_bulanan_norm` pada dataset TobaKost. Analisis meliputi interpretasi intercept dan koefisien, evaluasi residual, serta perbandingan MLR (OLS), Ridge Regression, Random Forest, dan Gradient Boosting.

## 2. Data dan Metodologi

- Sumber data: `data/staging/survey_clean_v1.csv`
- Baris `model_ready`: 523
- Data training: 418 (80%)
- Data testing: 105 (20%)
- Pembagian data: `train_test_split`, `random_state=42`, `shuffle=True`
- Jumlah kolom prediktor setelah pembentukan matriks desain dan dummy kecamatan: 40
- Target: `harga_bulanan_norm` (Rupiah per bulan)
- Validasi silang: 5-fold pada data training, dengan `shuffle=True` dan `random_state=42`

Keempat model dibandingkan menggunakan matriks fitur dan pembagian training/testing yang sama. Parameter Random Forest dan Gradient Boosting dicari menggunakan `GridSearchCV` pada data training saja.

### 2.1 Spesifikasi MLR

Bentuk umum model:

\[
\hat{Y}=B_0+B_1X_1+B_2X_2+\cdots+B_kX_k
\]

Residual didefinisikan sebagai:

\[
e_i=Y_i-\hat{Y}_i
\]

Dengan demikian, residual positif berarti harga aktual berada di atas prediksi model; residual negatif berarti harga aktual berada di bawah prediksi model.

## 3. Hasil Multiple Linear Regression

### 3.1 Intercept

Intercept OLS yang diperoleh adalah **Rp264.899,58**. Nilai ini merupakan titik dasar matematis model ketika seluruh prediktor numerik bernilai nol dan kategori dummy berada pada kelompok referensi. Nilai intercept tidak boleh ditafsirkan sebagai harga kos nyata yang representatif, karena kondisi seluruh prediktor bernilai nol belum tentu realistis.

Intercept Ridge pada eksperimen ini adalah **Rp251.522,53**.

### 3.2 Interpretasi enam koefisien positif terbesar

Koefisien ditafsirkan sebagai perubahan prediksi harga bulanan ketika prediktor meningkat satu unit, dengan prediktor lain dianggap tetap (*ceteris paribus*). Untuk fitur biner, interpretasi satu unit berarti perubahan dari 0 menjadi 1.

| Fitur | Koefisien OLS | Interpretasi kondisional |
|---|---:|---|
| `ac` | +Rp212.440,55 | Keberadaan AC berasosiasi dengan kenaikan prediksi harga sekitar Rp212.440,55 dibanding kondisi tanpa AC, dengan fitur lain tetap. |
| `dapur_pribadi` | +Rp74.297,93 | Dapur pribadi berasosiasi dengan kenaikan prediksi sekitar Rp74.297,93 dibanding tidak memiliki dapur pribadi. |
| `is_wifi` | +Rp69.921,74 | Keberadaan Wi-Fi berasosiasi dengan kenaikan prediksi sekitar Rp69.921,74 dibanding tanpa Wi-Fi. |
| `ada_kulkas` | +Rp57.409,05 | Keberadaan kulkas berasosiasi dengan kenaikan prediksi sekitar Rp57.409,05 dibanding tanpa kulkas. |
| `km_dalam` | +Rp42.531,71 | Kamar mandi dalam berasosiasi dengan kenaikan prediksi sekitar Rp42.531,71 dibanding kamar mandi luar. |
| `ada_penjaga` | +Rp38.536,53 | Keberadaan penjaga berasosiasi dengan kenaikan prediksi sekitar Rp38.536,53 dibanding tanpa penjaga. |

Nilai koefisien merupakan asosiasi kondisional dalam model, bukan bukti bahwa penambahan fasilitas secara kausal pasti menaikkan harga sebesar angka tersebut.

### 3.3 Beberapa koefisien negatif

| Fitur | Koefisien OLS |
|---|---:|
| `sewa_tahunan` | -Rp71.703,09 |
| `dapur_bersama` | -Rp22.402,57 |
| `ada_cctv` | -Rp21.499,71 |

Koefisien negatif menunjukkan hubungan kondisional negatif dalam spesifikasi dan data yang digunakan. Interpretasi `sewa_tahunan` harus mengikuti pengodean variabel pada dataset. Koefisien negatif tidak dengan sendirinya membuktikan bahwa fitur tersebut menyebabkan harga lebih rendah.

### 3.4 Referensi dummy kecamatan

Modul MLR menetapkan Balige sebagai kategori referensi kecamatan. Oleh karena itu, koefisien dummy seperti `kec_Habinsaran` dan `kec_Borbor` menunjukkan perbedaan prediksi terhadap kecamatan referensi Balige, dengan prediktor lain tetap. Referensi kategori lain yang didefinisikan modul meliputi penghuni Putra, status penyewa Pekerja, keamanan Tidak Ada, parkir Tidak Ada, dapur Tidak Ada Fasilitas Dapur, serta aturan jam malam Ada Batas Jam Malam.

### 3.5 Interpretasi kategori penghuni, penyewa, dan atribut kamar

Setiap koefisien menyatakan selisih prediksi tarif per bulan saat prediktor lain tetap.

| Fitur | Koefisien OLS | Interpretasi |
|---|---:|---|
| `penghuni_putri` | +Rp21.725,19 | Prediksi tarif kos kategori Putri lebih tinggi dibanding kategori acuan Putra. |
| `penyewa_mahasiswa` | −Rp11.015,32 | Prediksi tarif untuk penyewa kategori Mahasiswa lebih rendah dibanding kategori acuan Pekerja. |
| `luas_kamar_m2` | +Rp9.318,65 | Prediksi tarif lebih tinggi untuk setiap tambahan 1 m² luas kamar. |
| `jumlah_fasilitas` | +Rp17.865,58 | Prediksi tarif lebih tinggi untuk setiap tambahan satu fasilitas yang tercatat. |

Model memuat jumlah fasilitas dan beberapa indikator fasilitas individual. Perubahan prediksi untuk fasilitas tertentu dapat melibatkan perubahan pada kedua jenis prediktor.

## 4. Evaluasi MLR dan Ridge

| Metrik | MLR (OLS) | Ridge (alpha=1.0) |
|---|---:|---:|
| Test MAE | Rp74.982,14 | Rp74.629,41 |
| Test RMSE | Rp99.906,60 | Rp98.850,74 |
| Test MAPE | 13,10% | 13,01% |
| Test R² | 0,6991 | 0,7054 |
| Adjusted R² | 0,5110 | 0,5213 |

Pada konfigurasi ini Ridge sedikit lebih baik daripada OLS untuk semua metrik test yang ditampilkan. Ridge menggunakan `alpha=1.0` dalam notebook perbandingan ini.

## 5. Perbandingan Empat Model

| Model | CV MAE 5-Fold | Test MAE | Test RMSE | Test MAPE | Test R² |
|---|---:|---:|---:|---:|---:|
| MLR (OLS) | Rp73.949,31 | Rp74.982,14 | Rp99.906,60 | 13,10% | 0,6991 |
| Ridge (alpha=1.0) | Rp73.676,97 | Rp74.629,41 | Rp98.850,74 | 13,01% | 0,7054 |
| Random Forest (tuned) | Rp77.096,73 | **Rp63.046,24** | Rp91.154,42 | 11,68% | 0,7495 |
| Gradient Boosting (tuned) | Rp74.316,35 | Rp63.164,55 | **Rp89.469,06** | **11,27%** | **0,7587** |

Parameter terbaik hasil pencarian pada data training:

- Random Forest: `max_depth=10`, `min_samples_leaf=1`, `min_samples_split=8`, `n_estimators=150`.
- Gradient Boosting: `learning_rate=0.05`, `max_depth=3`, `n_estimators=150`, `subsample=0.8`.

**Interpretasi:** Random Forest memiliki Test MAE terendah pada perbandingan ini, sedangkan Gradient Boosting memiliki Test RMSE dan MAPE lebih rendah serta R² lebih tinggi. Selisih Test MAE kedua model hanya Rp118,31. Karena itu, hasil tidak menunjukkan satu model unggul pada semua metrik.

Catatan: pemilihan model final sebaiknya mempertimbangkan metrik validasi silang dan kriteria evaluasi yang telah ditetapkan sebelum melihat test set. Nilai test digunakan sebagai evaluasi akhir, bukan untuk tuning parameter. Adjusted R² secara klasik dikembangkan untuk regresi linear; angka adjusted R² untuk model pohon yang muncul dalam tabel notebook sebaiknya tidak dijadikan dasar perbandingan utama.

## 6. Analisis Residual

### 6.1 Ringkasan residual testing

- Jumlah data testing: 105
- Rata-rata residual: **+Rp4.815,68**
- Residual minimum: **-Rp424.306,54**
- Residual maksimum: **+Rp355.383,30**

Rata-rata residual positif menunjukkan bahwa, secara rata-rata pada sampel testing ini, prediksi model sedikit lebih rendah daripada harga aktual. Nilainya relatif kecil dibandingkan penyebaran residual, sehingga tidak berarti setiap prediksi mengalami underestimation.

Pada OLS yang dilatih dengan intercept, rata-rata residual training mendekati nol karena sifat solusi kuadrat terkecil. Rata-rata residual test tidak harus nol karena observasi test tidak digunakan untuk mengestimasi koefisien.

### 6.2 Lima residual positif terbesar — harga aktual di atas estimasi

| Nama kos | Kecamatan | Aktual | Prediksi | Residual |
|---|---|---:|---:|---:|
| Kos Marimar | Balige | Rp1.000.000 | Rp644.616,70 | **+Rp355.383,30** |
| Griya Pesona Danau | Balige | Rp975.000 | Rp782.262,29 | +Rp192.737,71 |
| Lia Kost / Homestay | Balige | Rp1.025.000 | Rp833.022,85 | +Rp191.977,15 |
| Kos Bapak Pane | Habinsaran | Rp550.000 | Rp362.276,43 | +Rp187.723,57 |
| Kos Anugerah | Laguboti | Rp500.000 | Rp331.206,27 | +Rp168.793,73 |

Residual positif menunjukkan harga aktual lebih tinggi daripada prediksi model. Unit tersebut dapat ditandai sebagai relatif lebih mahal dibanding estimasi MLR, bukan otomatis dinyatakan terlalu mahal berdasarkan harga pasar.

### 6.3 Lima residual negatif terbesar — harga aktual di bawah estimasi

| Nama kos | Kecamatan | Aktual | Prediksi | Residual |
|---|---|---:|---:|---:|
| Martha Naibaho | Balige | Rp250.000 | Rp674.306,54 | **-Rp424.306,54** |
| Pondok Jaya Mandiri | Laguboti | Rp600.000 | Rp780.785,98 | -Rp180.785,98 |
| Kos GKPI Tanding | Laguboti | Rp666.667 | Rp839.180,33 | -Rp172.513,33 |
| Kos Ros Saragih | Balige | Rp750.000 | Rp879.213,50 | -Rp129.213,50 |
| Kos Batu Ginting | Laguboti | Rp600.000 | Rp727.943,67 | -Rp127.943,67 |

Residual negatif menunjukkan harga aktual lebih rendah daripada prediksi model. Unit tersebut dapat menjadi kandidat relatif lebih terjangkau (*potentially worth it*) dibanding estimasi model. Pemeriksaan fasilitas, kondisi bangunan, dan kualitas data tetap diperlukan sebelum menyimpulkan nilai pasar.

### 6.4 Hubungan residual dengan intercept

Untuk model OLS dengan intercept yang diestimasi menggunakan training data, jumlah residual training adalah nol (hingga toleransi numerik). Hal ini berasal dari kondisi normal OLS bahwa jumlah residual training sama dengan nol ketika model memiliki intercept. Sifat tersebut tidak menjamin rata-rata residual test sama dengan nol.

## 7. Visualisasi

Script generator `reports/plot_mlr_residual.py` menghasilkan file berikut:

1. `reports/figures/issue-18/01_scatter_actual_vs_predicted_mlr.png` — scatter harga aktual dan prediksi dengan garis ideal `Y = Y_hat`.
2. `reports/figures/issue-18/02_residual_plot_epsilon.png` — plot `Y_hat` pada sumbu X dan residual pada sumbu Y dengan garis referensi `e = 0`.
3. `reports/figures/issue-18/03_top10_residual_cases.csv` — lima residual positif terbesar dan lima residual negatif terbesar.

Garis diagonal pada scatter actual-vs-predicted merupakan garis prediksi ideal, bukan garis regresi satu-prediktor. MLR menggunakan beberapa prediktor sehingga tidak dapat digambarkan sebagai satu garis regresi sederhana pada ruang dua dimensi tanpa memilih satu prediktor tertentu.

## 8. Reproduksibilitas dan Pengujian

Jalankan dari root repository:

```powershell
py reports/plot_mlr_residual.py
py -m unittest tests.test_mlr_residual -v
py -m unittest discover -s tests -v
```

Hasil pengujian yang dilaporkan:

- Unit test residual: 8 tests, `OK`.
- Seluruh unit test proyek: 51 tests, `OK`.

Notebook yang digunakan: `notebooks/04_multiple_linear_regression.ipynb`.

## 9. Keterbatasan

1. Koefisien regresi merupakan hubungan kondisional pada fitur yang digunakan dan tidak membuktikan kausalitas.
2. Intercept adalah titik dasar matematis dan tidak selalu menggambarkan kos nyata.
3. Label relatif lebih mahal/lebih terjangkau hanya didasarkan pada residual model, bukan survei harga pasar terpisah.
4. Hasil model bergantung pada sampel, pemilihan fitur, encoding kategori, pembagian data, dan konfigurasi tuning.
5. Hasil MLR/Ridge dalam laporan ini menggunakan matriks desain MLR 40 kolom dan Ridge `alpha=1.0`; hasil dari pipeline model lain dengan fitur atau parameter berbeda tidak boleh dibandingkan seolah-olah berasal dari eksperimen identik.

## 10. Kesimpulan

Eksperimen berhasil melatih MLR (OLS) dan Ridge menggunakan 523 observasi model-ready dengan 418 data training dan 105 data testing. Ridge sedikit meningkatkan metrik dibandingkan OLS pada konfigurasi ini. Dalam perbandingan empat model dengan matriks fitur dan test set yang sama, Random Forest memperoleh Test MAE terendah, sementara Gradient Boosting memperoleh Test RMSE dan MAPE terendah serta R² tertinggi. Analisis residual mengidentifikasi unit yang harga aktualnya jauh di atas maupun di bawah estimasi MLR. Seluruh script residual dan unit test yang dilaporkan telah berhasil dijalankan.
