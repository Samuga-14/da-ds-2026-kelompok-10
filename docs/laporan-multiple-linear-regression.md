# Laporan Eksperimen Multiple Linear Regression (MLR) & Perbandingan Model — TobaKost

> **Cakupan Issue:** `#18` (Induk Eksperimen & Perbandingan Model), `#29` (MLR Hedonik OLS & Ridge — Grouped Split), `#38` (Visualisasi & Analisis Residual Anonim), tertaut ke `#112` (Training Produksi 21 Fitur) dan `#133` (Ablation & Validasi Spasial).
>
> **Pemisahan Kontrak Fitur:** Eksperimen hedonik MLR pada Bagian I.A–I.B menggunakan **40 fitur** (termasuk dummy kecamatan dan indikator fasilitas rinci) untuk interpretasi koefisien Rupiah. Pipeline **produksi** pada Bagian I.C (`#112`) menggunakan **21 fitur** (`models/features.py:FEATURE_COLS`). Kedua ruang fitur tidak boleh dibandingkan seolah berasal dari konfigurasi identik.

---

## Bagian I — Hasil Final Protokol Grouped Split (Kohort Primer 523)

### 1. Protokol Data dan Metodologi (`#132` & `#29`)

- **Sumber data:** `data/raw/SurveyKosTobaNew.csv` (`raw_sha256: 618caa3c...`) dan Data Warehouse Survei Kabupaten Toba (`data/tobakost_survey_warehouse.db`, `accepted_for_analysis = 1`: 557 baris, `model_ready = 1`: 523 baris).
- **Split resmi:** `data/split_ids_ablation.csv` (`split_sha256: 85aac09c...`) — **property-grouped split** (`nama_kost` ternormalisasi + `kecamatan` + `desa_kelurahan`), terdiri dari **418 data latih (236 grup)** dan **105 data uji holdout (59 grup)** tanpa irisan grup properti.
- **Validasi silang:** 5-Fold `GroupKFold` pada 418 data latih (`84, 84, 84, 83, 83`).
- **Imputasi & encoding train-fold-only (`models/mlr_grouped_candidate.py`):**
  - Jarak fasilitas (`jarak_kampus_sekolah_tempatkerja_m`, `jarak_pasar_minimarket_m`, `jarak_jalan_raya_m`): median kecamatan pada fold latih lalu fallback median global fold latih.
  - Status penyewa (`status_penyewa_observed`): modus kecamatan pada fold latih lalu fallback modus global fold latih (`train_missing_status_imputed = 0`, `test_missing_status_imputed = 0` pada kohort 523).
  - Dummy kecamatan: disusun hanya dari kecamatan pada data latih dengan referensi tetap `Balige` (`unseen_test_districts = []`; kecamatan baru pada inferensi dipetakan ke vektor referensi).
  - Standardisasi Ridge: `StandardScaler` hanya di-fit pada fold latih, lalu koefisien dikonversi kembali ke skala Rupiah per satuan asli (`slope_rp = coef / scale`).
- **Kategori referensi (`drop_first`):** `kecamatan = Balige`, `kategori_penghuni = Putra`, `status_penyewa = Pekerja`, `keamanan_kos = Tidak Ada`, `lahan_parkir = Tidak Ada`, `fasilitas_dapur = Tidak Ada Fasilitas Dapur`, `aturan_jam_malam = Ada Batas Jam Malam`.
- **Fitur yang dikeluarkan dan alasannya:**
  - `harga_sewa`: sumber kebocoran target langsung sebelum normalisasi bulanan.
  - `id_kost`, `kode_unit_kos`, `nama_kost`, `desa_kelurahan`, `source_url`: identitas/teks/URL non-prediktor dan berisiko privasi/overfitting.
  - `latitude`, `longitude`: koordinat presisi tinggi dikeluarkan untuk mencegah kebocoran lokasi unit individual; variasi geografis direpresentasikan oleh 15 dummy kecamatan.
  - `pred_*`, `selisih_*`, `abs_error`: keluaran model lain, bukan prediktor.
  - Kategori referensi dummy: dikeluarkan untuk menghindari *dummy-variable trap*.
- **Diagnostik matriks desain (418 × 40 + intercept):** `design_rank_with_intercept = 41 / 41` (`rank_deficient = false`), `design_condition_number = 20.708,02`. Kondisi bilangan yang tinggi mencerminkan perbedaan skala jarak (meter) dan overlap antara `jumlah_fasilitas` dengan indikator fasilitas biner individual, sehingga koefisien Ridge L2 memberikan regularisasi yang lebih stabil.
- **Lingkungan:** `scikit-learn 1.9.1`, `numpy 2.5.5`, `pandas 3.1.2`. Artefak terverifikasi: [`reports/experiments/issue-29/mlr_coefficients_grouped.json`](../reports/experiments/issue-29/mlr_coefficients_grouped.json) dan [`reports/experiments/issue-29/cv_scores.csv`](../reports/experiments/issue-29/cv_scores.csv).

---

### 2. Hasil Eksperimen Hedonik MLR 40 Fitur — OLS vs Ridge (`#29`)

#### 2.1 Spesifikasi Persamaan dan Intercept

Model hedonik linear dispesifikasikan sebagai:

$$\hat{Y} = B_0 + \sum_{j=1}^{40} B_j X_j, \qquad e_i = Y_i - \hat{Y}_i$$

- **Intercept OLS ($B_0$):** **Rp300.388,38**
- **Intercept Ridge ($B_0$, dikonversi ke skala Rupiah asli, `alpha = 50,0`):** **Rp308.071,65**

Intercept adalah titik dasar matematis ketika seluruh prediktor numerik bernilai 0 dan seluruh kategori berada pada kelompok referensi (`Balige`, `Putra`, `Pekerja`, tanpa fasilitas keamanan/parkir/dapur, batas jam malam). Nilai ini **bukan** representasi tarif nyata suatu kos tertentu karena luas kamar 0 m² dan jarak 0 m tidak realistis secara fisik.

#### 2.2 Perbandingan Metrik OLS vs Ridge (40 Fitur, Grouped Split 418/105)

| Model (40 Fitur Hedonik, Grouped Split 523) | 5-Fold CV MAE (Mean ± SD) | Holdout MAE | Holdout RMSE | Holdout MAPE | Holdout $R^2$ | Adjusted $R^2$ |
|---|---:|---:|---:|---:|---:|---:|
| MLR OLS (`LinearRegression`) | Rp78.727,88 ± Rp6.338,83 | Rp74.556,66 | Rp91.986,50 | 11,03% | 0,6793 | 0,4789 |
| **Ridge Regression (`StandardScaler`, `alpha=50,0`)** *(CV Winner)* | **Rp77.974,36 ± Rp4.378,88** | **Rp73.676,00** | **Rp91.796,55** | **10,89%** | **0,6806** | **0,4810** |

Pada ruang 40 fitur hedonik dengan grouped split, **Ridge Regression (`alpha=50,0`)** unggul dibanding OLS pada 5-Fold CV MAE (`Rp77.974,36` vs `Rp78.727,88`) dengan simpangan antar-fold lebih rendah (`Rp4.378,88` vs `Rp6.338,83`), serta konsisten lebih baik pada seluruh metrik holdout (`MAE Rp73.676,00`, `RMSE Rp91.796,55`, `MAPE 10,89%`, `R² 0,6806`).

#### 2.3 Interpretasi Delapan Slope Rupiah Utama (*Ceteris Paribus*)

Setiap koefisien menyatakan **asosiasi kondisional** perubahan prediksi tarif bulanan (Rp/bulan) per kenaikan 1 unit prediktor dengan seluruh prediktor lain dipertahankan tetap (*ceteris paribus*), **bukan klaim kausal**.

| No | Fitur | Slope OLS (Rp) | Slope Ridge (Rp) | Interpretasi Kondisional (*Ceteris Paribus*) |
|---:|---|---:|---:|---|
| 1 | `ac` | +Rp219.999,91 | +Rp199.116,61 | Ketersediaan AC berasosiasi dengan estimasi tarif sekitar Rp220 rb/bulan lebih tinggi (OLS) dibanding unit tanpa AC pada atribut lain yang sama. |
| 2 | `is_wifi` | +Rp66.345,30 | +Rp63.161,99 | Ketersediaan Wi-Fi berasosiasi dengan estimasi tarif sekitar Rp66 rb/bulan lebih tinggi dibanding unit tanpa Wi-Fi. |
| 3 | `ada_kulkas` | +Rp55.717,14 | +Rp54.788,43 | Ketersediaan kulkas berasosiasi dengan estimasi tarif sekitar Rp56 rb/bulan lebih tinggi dibanding tanpa kulkas. |
| 4 | `ada_penjaga` | +Rp45.360,51 | +Rp46.893,61 | Kehadiran penjaga/satpam berasosiasi dengan estimasi tarif sekitar Rp45 rb/bulan lebih tinggi dibanding tanpa keamanan. |
| 5 | `km_dalam` | +Rp39.280,58 | +Rp34.375,88 | Kamar mandi dalam berasosiasi dengan estimasi tarif sekitar Rp39 rb/bulan lebih tinggi dibanding kamar mandi luar. |
| 6 | `dapur_pribadi` | +Rp34.775,60 | +Rp28.854,74 | Dapur pribadi berasosiasi dengan estimasi tarif sekitar Rp35 rb/bulan lebih tinggi dibanding tanpa fasilitas dapur. |
| 7 | `luas_kamar_m2` | +Rp8.364,13 | +Rp7.608,32 | Setiap tambahan 1 m² luas kamar berasosiasi dengan kenaikan estimasi tarif sekitar Rp8,4 rb/bulan (OLS). |
| 8 | `sewa_tahunan` | −Rp62.133,67 | −Rp55.540,79 | Skema kontrak sewa tahunan (dinormalisasi ke bulanan) berasosiasi dengan tarif ekuivalen bulanan sekitar Rp62 rb lebih rendah dibanding kontrak bulanan. |

> **Catatan Multikolinearitas:** Karena `jumlah_fasilitas` (+Rp17.346,01 OLS) ikut dimasukkan bersamaan dengan flag fasilitas individual, perubahan satu fasilitas melibatkan efek gabungan. Indikasi kolinearitas juga terlihat pada `ada_cctv` (OLS −Rp4.279,54 vs Ridge +Rp5.173,10), di mana regularisasi Ridge menstabilkan arah koefisien.

#### 2.4 Daftar Lengkap Seluruh 40 Koefisien (OLS & Ridge — Grouped Split 523)

| Fitur | Slope OLS (Rp) | Slope Ridge (Rp) | Fitur | Slope OLS (Rp) | Slope Ridge (Rp) |
|---|---:|---:|---|---:|---:|
| `luas_kamar_m2` | +8.364,13 | +7.608,32 | `penyewa_keluarga` | −10.571,47 | −4.470,31 |
| `jumlah_lantai` | +17.019,50 | +20.584,00 | `jarak_kampus_sekolah_tempatkerja_m` | −22,60 | −18,00 |
| `jumlah_fasilitas` | +17.346,01 | +15.173,41 | `jarak_pasar_minimarket_m` | +10,01 | +6,92 |
| `ac` | +219.999,91 | +199.116,61 | `jarak_jalan_raya_m` | −46,31 | −40,34 |
| `km_dalam` | +39.280,58 | +34.375,88 | `sewa_tahunan` | −62.133,67 | −55.540,79 |
| `is_wifi` | +66.345,30 | +63.161,99 | `kec_Ajibata` | −32.886,89 | −17.685,67 |
| `listrik_termasuk` | +25.443,60 | +16.940,79 | `kec_Bonatua Lunasi` | −98.305,17 | −77.378,04 |
| `termasuk_air` | +3.453,40 | +4.266,99 | `kec_Borbor` | −154.993,61 | −126.949,31 |
| `ada_penjaga` | +45.360,51 | +46.893,61 | `kec_Habinsaran` | −131.562,71 | −110.328,30 |
| `ada_cctv` | −4.279,54 | +5.173,10 | `kec_Laguboti` | −25.292,03 | −8.878,75 |
| `parkir_mobil` | +16.532,23 | +22.203,79 | `kec_Lumban Julu` | −99.413,62 | −77.779,12 |
| `parkir_motor` | +4.591,71 | +12.456,03 | `kec_Nassau` | −77.609,55 | −58.533,35 |
| `dapur_pribadi` | +34.775,60 | +28.854,74 | `kec_Parmaksian` | −96.755,84 | −72.460,50 |
| `dapur_bersama` | −34.175,40 | −30.066,83 | `kec_Pintu Pohan Meranti` | −86.765,92 | −68.555,95 |
| `ada_kulkas` | +55.717,14 | +54.788,43 | `kec_Porsea` | −65.968,49 | −51.111,09 |
| `bebas_24_jam` | +15.047,49 | +11.845,26 | `kec_Siantar Narumonda` | −78.296,50 | −53.421,64 |
| `penghuni_putri` | +31.822,36 | +24.867,58 | `kec_Sigumpar` | −153.513,93 | −122.918,69 |
| `penghuni_campur` | +8.059,44 | +6.489,37 | `kec_Silaen` | −74.211,12 | −56.241,33 |
| `penyewa_mahasiswa` | −18.900,72 | −13.632,37 | `kec_Tampahan` | −48.393,27 | −31.093,79 |
| `penyewa_pelajar` | −17.231,10 | −14.873,02 | `kec_Uluan` | −105.932,19 | −84.317,34 |

---

### 3. Analisis Residual Holdout & Visualisasi (`#38`)

Residual didefinisikan secara konsisten sebagai $e_i = Y_{\text{aktual},i} - \hat{Y}_{\text{prediksi},i}$:
- **Residual positif ($e > 0$):** harga aktual berada di atas estimasi model (*underprediction* oleh model).
- **Residual negatif ($e < 0$):** harga aktual berada di bawah estimasi model (*overprediction* oleh model).

#### 3.1 Ringkasan Residual Holdout (n = 105, `data/split_ids_ablation.csv`)

| Model (Grouped Holdout 105) | Mean Residual | SD Residual | Min Residual | Max Residual | Positif / Negatif |
|---|---:|---:|---:|---:|---:|
| MLR OLS (40 Fitur Hedonik) | +Rp8.882,68 | Rp91.556,61 | −Rp214.553,73 | +Rp226.756,13 | 51 / 54 |
| MLR Ridge `alpha=50,0` (40 Fitur Hedonik) | +Rp9.760,55 | Rp91.276,16 | −Rp189.105,54 | +Rp242.905,17 | 54 / 51 |
| Gradient Boosting (Tuned, 21 Fitur Produksi `#112`) | +Rp16.768,59 | Rp90.802,58 | −Rp159.785,05 | +Rp239.381,42 | 54 / 51 |

**Hubungan intercept dan residual:** Pada data latih OLS dengan intercept, rata-rata residual tepat **Rp0,00** (`residual_train_ols_mean_rp = 0.0`) sesuai persamaan normal OLS. Pada holdout (105 observasi dari 59 grup properti baru), rata-rata residual sedikit positif (+Rp8,9 rb hingga +Rp16,8 rb, masih jauh di bawah 1 SD ~Rp91 rb), menunjukkan tidak ada bias sistematis ekstrem meski terdapat variasi harga properti yang belum sepenuhnya tertangkap fitur observasi.

#### 3.2 Distribusi Agregat Residual per Kelompok Prediksi (MLR OLS, `n >= 10`, Dibulatkan Rp5.000)

| Kelompok Prediksi | n | Rata-rata Aktual | Rata-rata Prediksi | Rata-rata Residual | Rata-rata \|Error\| |
|---|---:|---:|---:|---:|---:|
| Kelompok 1 | 11 | Rp430.000 | Rp405.000 | +Rp30.000 | Rp65.000 |
| Kelompok 2 | 11 | Rp550.000 | Rp540.000 | +Rp10.000 | Rp70.000 |
| Kelompok 3 | 11 | Rp600.000 | Rp610.000 | −Rp10.000 | Rp55.000 |
| Kelompok 4 | 11 | Rp695.000 | Rp650.000 | +Rp45.000 | Rp70.000 |
| Kelompok 5 | 11 | Rp700.000 | Rp690.000 | +Rp10.000 | Rp75.000 |
| Kelompok 6 | 10 | Rp735.000 | Rp710.000 | +Rp25.000 | Rp120.000 |
| Kelompok 7 | 10 | Rp720.000 | Rp745.000 | −Rp25.000 | Rp70.000 |
| Kelompok 8 | 10 | Rp865.000 | Rp795.000 | +Rp70.000 | Rp90.000 |
| Kelompok 9 | 10 | Rp810.000 | Rp830.000 | −Rp25.000 | Rp60.000 |
| Kelompok 10 | 10 | Rp900.000 | Rp950.000 | −Rp50.000 | Rp65.000 |

#### 3.3 Kasus Ekstrem Positif dan Negatif (Anonim & Dibulatkan Rp5.000 — MLR OLS Holdout)

Sesuai kebijakan privasi (`#38` & `#42`), seluruh nama kos, ID mentah, dan kecamatan dihapus dari tabel publik berikut:

| Kasus Anonim | Arah Residual | Aktual (Bulat) | Prediksi (Bulat) | Residual (Bulat) |
|---|---|---:|---:|---:|
| `HOLD_POS_01` | Positif (aktual > prediksi) | Rp875.000 | Rp650.000 | +Rp225.000 |
| `HOLD_POS_02` | Positif (aktual > prediksi) | Rp1.025.000 | Rp815.000 | +Rp210.000 |
| `HOLD_POS_03` | Positif (aktual > prediksi) | Rp875.000 | Rp670.000 | +Rp205.000 |
| `HOLD_POS_04` | Positif (aktual > prediksi) | Rp975.000 | Rp775.000 | +Rp200.000 |
| `HOLD_POS_05` | Positif (aktual > prediksi) | Rp900.000 | Rp700.000 | +Rp200.000 |
| `HOLD_NEG_01` | Negatif (aktual < prediksi) | Rp800.000 | Rp1.015.000 | −Rp215.000 |
| `HOLD_NEG_02` | Negatif (aktual < prediksi) | Rp575.000 | Rp710.000 | −Rp135.000 |
| `HOLD_NEG_03` | Negatif (aktual < prediksi) | Rp480.000 | Rp615.000 | −Rp135.000 |
| `HOLD_NEG_04` | Negatif (aktual < prediksi) | Rp440.000 | Rp570.000 | −Rp130.000 |
| `HOLD_NEG_05` | Negatif (aktual < prediksi) | Rp625.000 | Rp755.000 | −Rp130.000 |

**Interpretasi penting:** Residual besar merupakan **kesalahan prediksi model** akibat faktor yang tidak terekam di survei (misalnya kondisi fisik bangunan, renovasi baru, kualitas lingkungan mikro, atau promo pemilik kos). Besarnya residual pada eksperimen hedonik **tidak** otomatis menetapkan status harga wajar/kemahalan; klasifikasi harga wajar aplikasi mengikuti kontrak resmi **`#22`** (toleransi **±6% inklusif** terhadap prediksi **model produksi aktif dari manifest**, saat ini `Gradient Boosting (Tuned)`).

#### 3.4 Artefak Grafik Grouped Holdout (`reports/figures/issue-18/grouped/`)

Dihasilkan dari `reports/plot_test_predictions.py` dengan verifikasi tepat 105 ID holdout dari `data/split_ids_ablation.csv`:
1. [`mlr_ols_actual_vs_predicted.png`](../reports/figures/issue-18/grouped/mlr_ols_actual_vs_predicted.png) & [`mlr_ols_residual.png`](../reports/figures/issue-18/grouped/mlr_ols_residual.png) — MLR OLS 40 fitur.
2. [`mlr_ridge_actual_vs_predicted.png`](../reports/figures/issue-18/grouped/mlr_ridge_actual_vs_predicted.png) & [`mlr_ridge_residual.png`](../reports/figures/issue-18/grouped/mlr_ridge_residual.png) — MLR Ridge (`alpha=50,0`) 40 fitur.
3. [`gb_prod_actual_vs_predicted.png`](../reports/figures/issue-18/grouped/gb_prod_actual_vs_predicted.png) & [`gb_prod_residual.png`](../reports/figures/issue-18/grouped/gb_prod_residual.png) — Model produksi `Gradient Boosting (Tuned)` 21 fitur (`#112`).

---

### 4. Ringkasan Perbandingan 4 Model Produksi 21 Fitur (`#112`) & Ablation (`#133`) — Induk `#18`

Seluruh angka produksi di bawah ini ditautkan langsung dari run terverifikasi [`reports/experiments/issue-112/README.md`](../reports/experiments/issue-112/README.md) dan [`models/tuning_report.json`](../models/tuning_report.json) tanpa pelatihan ulang.

#### 4.1 Kohort Primer 523 (21 Fitur Produksi, Grouped Split 418 Train / 105 Holdout)

| Model (21 Fitur Produksi, Kohort 523) | Parameter Terbaik (5-Fold CV) | 5-Fold CV MAE (Mean ± SD) | Holdout MAE | Holdout RMSE | Holdout MAPE | Holdout $R^2$ |
|---|---|---:|---:|---:|---:|---:|
| Linear Regression (Baseline) | Default | Rp88.253 ± Rp7.181 | Rp84.659 | Rp110.174 | 13,08% | 0,5400 |
| Ridge Regression (L2 Tuned) | `ridge__alpha=5.0` (`StandardScaler`) | Rp88.225 ± Rp7.096 | Rp84.626 | Rp110.057 | 13,06% | 0,5409 |
| Random Forest Regressor (Tuned) | `n_estimators=250`, `max_depth=10`, `min_samples_split=8`, `min_samples_leaf=2` | Rp81.915 ± Rp3.987 | Rp71.504 | Rp89.193 | 10,63% | 0,6985 |
| **Gradient Boosting (Tuned)** *(CV Winner)* | `n_estimators=100`, `learning_rate=0.05`, `max_depth=3`, `subsample=0.8` | **Rp80.621 ± Rp4.781** | **Rp74.756** | **Rp92.338** | **11,22%** | **0,6769** |

- **Kriteria pemilihan:** Minimum mean 5-Fold Training CV MAE (`minimum_mean_training_cv_mae`), sehingga **`Gradient Boosting (Tuned)`** ditetapkan sebagai model produksi aktif di manifest, meskipun Random Forest memiliki Holdout MAE lebih rendah pada 105 sampel uji. Pemilihan tidak pernah diubah setelah melihat holdout.
- **Perbandingan terhadap eksperimen hedonik 40 fitur:** Penambahan 15 dummy kecamatan + rincian fasilitas pada MLR 40 fitur menurunkan Holdout MAE model linear dari `Rp84.659` (21 fitur) menjadi `Rp74.557` (OLS 40 fitur) dan `Rp73.676` (Ridge 40 fitur), menegaskan kuatnya kontribusi lokasi kecamatan serta fasilitas rinci dalam menjelaskan tarif. Kontrak produksi tetap 21 fitur agar kompatibel dengan form kalkulator dan API aktif.

#### 4.2 Sensitivitas Kohort 544 (21 Fitur Produksi, Tanpa Filter IQR Global — 435 Train / 109 Holdout)

| Model (21 Fitur Produksi, Sensitivitas 544) | 5-Fold CV MAE | Holdout MAE | Holdout RMSE | Holdout MAPE | Holdout $R^2$ |
|---|---:|---:|---:|---:|---:|
| Linear Regression (Baseline) | Rp90.403 | Rp94.788 | Rp123.841 | 17,70% | 0,5593 |
| Ridge Regression (L2 Tuned) | Rp90.234 | Rp94.960 | Rp123.720 | 17,73% | 0,5602 |
| Random Forest Regressor (Tuned) | Rp86.491 | Rp93.039 | Rp132.418 | 17,98% | 0,4962 |
| **Gradient Boosting (Tuned)** *(CV Winner)* | **Rp83.408** | **Rp93.683** | **Rp134.393** | **17,91%** | **0,4810** |

#### 4.3 Masukan Ablation & Validasi Antar-Kecamatan (`#133`)

Dari [`reports/experiments/issue-133/README.md`](../reports/experiments/issue-133/README.md) (Random Forest parameter tetap pada 5-fold grouped CV data latih):
- **Kohort 523:** Lengkap 21 fitur `Rp82.414` (± `Rp4.590`); tanpa blok fasilitas & skor (8 fitur) `Rp98.446` (`+Rp16.032`); tanpa blok jarak & indeks (16 fitur) `Rp80.799` (`−Rp1.615`). Validasi *leave-one-district-out* (16 kecamatan): MAE berbobot **`Rp85.997`**.
- **Kohort 544:** Lengkap 21 fitur `Rp87.779`; tanpa fasilitas `Rp120.551` (`+Rp32.771`); tanpa jarak `Rp84.840` (`−Rp2.939`); MAE berbobot antar-kecamatan **`Rp90.106`**.

---

## Bagian II — Arsip Pembanding Historis (Random Split 80:20, 40 Fitur — PR #91/#106/#134/#139)

> **Status: Arsip Historis.** Disimpan untuk keterlacakan sebelum penerapan grouped split (`#132`). Artefak baseline Samuel tetap dipertahankan utuh di `models/mlr_hedonic.py` dan `models/mlr_coefficients.json`. Untuk arsip tuning historis 509 baris random split (`#36`), lihat [`docs/hasil-tuning-rf-gb.md`](hasil-tuning-rf-gb.md).

- **Konfigurasi historis:** `data/staging/survey_clean_v1.csv`, 523 baris (`418/105`), `train_test_split(test_size=0.20, random_state=42, shuffle=True)`, 40 fitur, Ridge `alpha=1.0` tanpa scaling fold-only.
- **Intercept historis:** OLS `Rp264.899,58` | Ridge `Rp251.522,53`.
- **Metrik historis (40 fitur, random split):**
  - MLR (OLS): CV MAE `Rp73.949,31`, Test MAE `Rp74.982,14`, RMSE `Rp99.906,60`, MAPE `13,10%`, $R^2$ `0,6991`, Adj. $R^2$ `0,5110`.
  - Ridge (`alpha=1.0`): CV MAE `Rp73.676,97`, Test MAE `Rp74.629,41`, RMSE `Rp98.850,74`, MAPE `13,01%`, $R^2$ `0,7054`, Adj. $R^2$ `0,5213`.
  - Random Forest (tuned, 40 fitur random): Test MAE `Rp63.046,24`, RMSE `Rp91.154,42`, MAPE `11,68%`, $R^2$ `0,7495`.
  - Gradient Boosting (tuned, 40 fitur random): Test MAE `Rp63.164,55`, RMSE `Rp89.469,06`, MAPE `11,27%`, $R^2$ `0,7587`.
- **Residual historis (OLS random split, n=105):** mean `+Rp4.815,68`, min `−Rp424.306,54`, max `+Rp355.383,30`. (Nama kos individual pada arsip sebelumnya tidak lagi ditampilkan di dokumen publik demi privasi data.)

---

## Reproduksibilitas dan Pengujian

```powershell
# Reproduksi eksperimen MLR hedonik grouped (#29)
python -m models.mlr_grouped_candidate --output reports/experiments/issue-29 --no-holdout-csv

# Reproduksi visualisasi residual anonim (#38) dari file holdout terverifikasi
python reports/plot_test_predictions.py --predictions <path/holdout_predictions.csv> --model "Linear Regression (Baseline)" --split data/split_ids_ablation.csv --output reports/figures/issue-18/grouped --prefix mlr_ols_ --overwrite

# Jalankan seluruh unit test Python & JavaScript
python -m unittest discover -s tests -p "test_*.py"
node --test tests/*.js
```

Notebook interaktif terkait: [`notebooks/04_multiple_linear_regression.ipynb`](../notebooks/04_multiple_linear_regression.ipynb).
