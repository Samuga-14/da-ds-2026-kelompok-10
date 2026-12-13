# Laporan Eksperimen Multiple Linear Regression (MLR) & Perbandingan Model — TobaKost

> **Cakupan Issue:** `#18` (Induk Eksperimen & Perbandingan Model), `#29` (MLR Hedonik OLS & Ridge — Grouped Split, implementasi resmi PR `#148`), `#38` (Visualisasi & Analisis Residual Agregat sesuai kebijakan privasi `#42`), tertaut ke `#112` (Training Produksi 21 Fitur), `#133` (Ablation & Validasi Spasial), dan `#22` (Kebijakan Harga Wajar).
>
> **Pemisahan Kontrak Fitur:** Eksperimen hedonik MLR pada Bagian I.A–I.B menggunakan **40 fitur** (termasuk 15 dummy kecamatan dengan referensi `Balige`). Pipeline **produksi** pada Bagian I.C (`#112`) menggunakan **21 fitur** (`models/features.py:FEATURE_COLS`). Kedua ruang fitur tidak dibandingkan seolah berasal dari konfigurasi identik.

---

## Bagian I — Hasil Final Protokol Grouped Split (Kohort Primer 523)

### 1. Protokol Data dan Metodologi (`#132`, `#29` PR `#148`)

- **Sumber data:** `data/raw/SurveyKosTobaNew.csv` (`raw_sha256: 618caa3c...`) dan Data Warehouse Survei Kabupaten Toba (`accepted_for_analysis = 1`: 557 baris, `model_ready = 1`: 523 baris).
- **Split resmi:** `data/split_ids_ablation.csv` (`split_sha256: 85aac09c...`) — **property-grouped split** (`nama_kost` ternormalisasi + `kecamatan` + `desa_kelurahan`), terdiri dari **418 data latih (236 grup)** dan **105 data uji holdout (59 grup)** tanpa irisan grup properti.
- **Validasi silang:** 5-Fold `GroupKFold` pada 418 data latih (`84, 84, 84, 83, 83`).
- **Imputasi & encoding train-fold-only (`models/mlr_grouped_candidate.py` — PR `#148`):**
  - Jarak fasilitas (`jarak_kampus_sekolah_tempatkerja_m`, `jarak_pasar_minimarket_m`, `jarak_jalan_raya_m`): median kecamatan pada fold latih lalu fallback median global fold latih.
  - Status penyewa (`status_penyewa_observed`): modus kecamatan pada fold latih lalu fallback modus global fold latih.
  - Dummy kecamatan: disusun hanya dari bagian latih dengan referensi `Balige` (`unseen_holdout_district_count = 0`).
  - Ridge: `StandardScaler` di-fit hanya pada bagian latih dengan grid `alpha ∈ {0,5; 1; 2; 5; 10}`; koefisien dikembalikan dari skala standardisasi ke satuan input asal (Rupiah/unit).
- **Kategori referensi (`drop_first`):** `kecamatan = Balige`, `kategori_penghuni = Putra`, `status_penyewa = Pekerja`, `keamanan_kos = Tidak Ada`, `lahan_parkir = Tidak Ada`, `fasilitas_dapur = Tidak Ada Fasilitas Dapur`, `aturan_jam_malam = Ada Batas Jam Malam`.
- **Fitur yang dikeluarkan:** `harga_sewa` (kebocoran target), identitas & teks (`id_kost`, `kode_unit_kos`, `nama_kost`, `grup_kos`, label partisi), koordinat presisi (`latitude`, `longitude`), kolom keluaran model (`pred_*`, `selisih_*`, `abs_error`), serta kategori referensi dummy untuk menghindari *dummy-variable trap*.
- **Diagnostik matriks desain:** `design_rank_with_intercept = 41 / 41` (`rank_deficient = false`).
- **Lingkungan & artefak resmi `#148`:** `scikit-learn 1.9.1`, `numpy 2.5.5`, `pandas 3.1.2`; lihat [`reports/experiments/issue-29/README.md`](../reports/experiments/issue-29/README.md), [`reports/experiments/issue-29/mlr_coefficients_grouped.json`](../reports/experiments/issue-29/mlr_coefficients_grouped.json), dan [`notebooks/04b_mlr_grouped.ipynb`](../notebooks/04b_mlr_grouped.ipynb).

---

### 2. Hasil Eksperimen Hedonik MLR 40 Fitur — OLS vs Ridge (`#29`, PR `#148`)

#### 2.1 Spesifikasi Persamaan dan Intercept

$$\hat{Y} = B_0 + \sum_{j=1}^{40} B_j X_j, \qquad e_i = Y_i - \hat{Y}_i$$

- **Intercept OLS ($B_0$):** **Rp300.388,38**
- **Intercept Ridge ($B_0$, `alpha = 10`, skala Rupiah asli):** **Rp301.922,11**

Intercept menyatakan titik dasar matematis ketika seluruh prediktor numerik bernilai 0 dan seluruh variabel kategoris berada pada kategori referensi. Nilai ini tidak mewakili harga kos nyata yang tersedia di pasar karena, misalnya, luas kamar 0 m² tidak realistis.

#### 2.2 Perbandingan Metrik OLS vs Ridge (40 Fitur, Grouped Split 418/105)

| Model Hedonik (40 Fitur, Grouped Split 523) | 5-Fold CV MAE (Rp) | Holdout MAE (Rp) | Holdout RMSE (Rp) | Holdout MAPE | Holdout $R^2$ |
|---|---:|---:|---:|---:|---:|
| MLR OLS (`LinearRegression`) | 78.727,88 | 74.556,66 | 91.986,50 | 11,03% | 0,6793 |
| **Ridge (`StandardScaler`, `alpha = 10`)** *(CV Winner)* | **78.302,84** | **74.303,62** | **91.771,73** | **10,99%** | **0,6808** |

Model dan `alpha` dipilih berdasarkan minimum mean 5-Fold CV MAE sebelum evaluasi holdout. **Ridge (`alpha = 10`)** memiliki CV MAE terendah di antara dua kandidat hedonik dan unggul tipis pada seluruh metrik holdout (selisih Holdout MAE sekitar `Rp253`).

#### 2.3 Interpretasi Delapan Slope Rupiah Utama (*Ceteris Paribus*)

Setiap koefisien menyatakan **asosiasi kondisional** perubahan prediksi tarif bulanan (Rp/bulan) per tambahan 1 unit prediktor dengan seluruh prediktor lain dipertahankan tetap (*ceteris paribus*), **bukan klaim kausal**.

| No | Fitur | Slope OLS (Rp/bulan) | Slope Ridge `alpha=10` (Rp/bulan) | Interpretasi Kondisional (*Ceteris Paribus*) |
|---:|---|---:|---:|---|
| 1 | `ac` | +219.999,91 | +215.415,44 | Keberadaan AC berasosiasi dengan estimasi tarif sekitar Rp215–220 rb/bulan lebih tinggi dibanding tanpa AC. |
| 2 | `is_wifi` | +66.345,30 | +65.769,84 | Keberadaan Wi-Fi berasosiasi dengan estimasi tarif sekitar Rp66 rb/bulan lebih tinggi dibanding tanpa Wi-Fi. |
| 3 | `ada_kulkas` | +55.717,14 | +55.650,49 | Keberadaan kulkas berasosiasi dengan estimasi tarif sekitar Rp56 rb/bulan lebih tinggi dibanding tanpa kulkas. |
| 4 | `ada_penjaga` | +45.360,51 | +45.920,67 | Kehadiran penjaga/satpam berasosiasi dengan estimasi tarif sekitar Rp45–46 rb/bulan lebih tinggi dibanding tanpa keamanan. |
| 5 | `km_dalam` | +39.280,58 | +37.822,22 | Kamar mandi dalam berasosiasi dengan estimasi tarif sekitar Rp38–39 rb/bulan lebih tinggi dibanding kategori tanpa kamar mandi dalam. |
| 6 | `dapur_pribadi` | +34.775,60 | +33.117,03 | Dapur pribadi berasosiasi dengan estimasi tarif sekitar Rp33–35 rb/bulan lebih tinggi dibanding tanpa fasilitas dapur. |
| 7 | `luas_kamar_m2` | +8.364,13 | +8.191,62 | Setiap tambahan 1 m² luas kamar berasosiasi dengan kenaikan estimasi tarif sekitar Rp8,2–8,4 rb/bulan. |
| 8 | `jarak_jalan_raya_m` | −46,31 | −44,91 | Setiap tambahan 1 meter jarak ke jalan raya berasosiasi dengan penurunan estimasi tarif sekitar Rp45–46/bulan. |

> **Catatan Multikolinearitas:** Karena `jumlah_fasilitas` (+Rp17.346,01 OLS / +Rp16.796,88 Ridge) ikut dimasukkan bersama indikator fasilitas individual, perubahan satu fasilitas dapat memengaruhi keduanya secara simultan.

#### 2.4 Daftar Lengkap Seluruh 40 Koefisien (Run Resmi PR `#148`)

| Fitur | Slope OLS (Rp) | Slope Ridge `alpha=10` (Rp) | Fitur | Slope OLS (Rp) | Slope Ridge `alpha=10` (Rp) |
|---|---:|---:|---|---:|---:|
| `luas_kamar_m2` | +8.364,13 | +8.191,62 | `penyewa_keluarga` | −10.571,47 | −8.956,60 |
| `jumlah_lantai` | +17.019,50 | +18.032,60 | `jarak_kampus_sekolah_tempatkerja_m` | −22,60 | −21,34 |
| `jumlah_fasilitas` | +17.346,01 | +16.796,88 | `jarak_pasar_minimarket_m` | +10,01 | +9,10 |
| `ac` | +219.999,91 | +215.415,44 | `jarak_jalan_raya_m` | −46,31 | −44,91 |
| `km_dalam` | +39.280,58 | +37.822,22 | `sewa_tahunan` | −62.133,67 | −60.692,36 |
| `is_wifi` | +66.345,30 | +65.769,84 | `kec_Ajibata` | −32.886,89 | −28.849,00 |
| `listrik_termasuk` | +25.443,60 | +23.478,72 | `kec_Bonatua Lunasi` | −98.305,17 | −92.728,56 |
| `termasuk_air` | +3.453,40 | +3.498,69 | `kec_Borbor` | −154.993,61 | −147.874,87 |
| `ada_penjaga` | +45.360,51 | +45.920,67 | `kec_Habinsaran` | −131.562,71 | −126.022,79 |
| `ada_cctv` | −4.279,54 | −1.715,46 | `kec_Laguboti` | −25.292,03 | −20.650,77 |
| `parkir_mobil` | +16.532,23 | +18.212,46 | `kec_Lumban Julu` | −99.413,62 | −93.757,95 |
| `parkir_motor` | +4.591,71 | +6.549,30 | `kec_Nassau` | −77.609,55 | −72.491,52 |
| `dapur_pribadi` | +34.775,60 | +33.117,03 | `kec_Parmaksian` | −96.755,84 | −90.427,84 |
| `dapur_bersama` | −34.175,40 | −33.290,72 | `kec_Pintu Pohan Meranti` | −86.765,92 | −82.025,04 |
| `ada_kulkas` | +55.717,14 | +55.650,49 | `kec_Porsea` | −65.968,49 | −62.089,47 |
| `bebas_24_jam` | +15.047,49 | +14.229,59 | `kec_Siantar Narumonda` | −78.296,50 | −71.715,29 |
| `penghuni_putri` | +31.822,36 | +29.881,15 | `kec_Sigumpar` | −153.513,93 | −145.776,51 |
| `penghuni_campur` | +8.059,44 | +7.474,17 | `kec_Silaen` | −74.211,12 | −69.404,05 |
| `penyewa_mahasiswa` | −18.900,72 | −17.662,00 | `kec_Tampahan` | −48.393,27 | −43.618,51 |
| `penyewa_pelajar` | −17.231,10 | −16.681,35 | `kec_Uluan` | −105.932,19 | −100.320,48 |

---

### 3. Analisis Residual Holdout Agregat & Visualisasi (`#38`, Kebijakan `#42`)

Residual didefinisikan sebagai $e_i = Y_{\text{aktual},i} - \hat{Y}_{\text{prediksi},i}$ pada tepat **105 observasi holdout** (`data/split_ids_ablation.csv`):
- **Residual positif ($e > 0$):** harga aktual di atas estimasi model (*underprediction* oleh model).
- **Residual negatif ($e < 0$):** harga aktual di bawah estimasi model (*overprediction* oleh model).

Sesuai [kebijakan akses data `#42`](kebijakan-akses-data.md), dokumen dan grafik publik **tidak** mempublikasikan scatter titik individual, tabel kasus ekstrem individual, ataupun nilai min/max observasi tunggal karena pseudonim dan pembulatan Rp5.000 saja belum menjamin anti-identifikasi ulang. Seluruh evaluasi publik disajikan pada **10 kelompok agregat (`n = 10–11` observasi per kelompok, dibulatkan ke Rp5.000)**; detail per kasus (`holdout_predictions.csv` dan daftar ekstrem internal) disimpan dan dibagikan hanya melalui jalur internal berizin.

#### 3.1 Ringkasan Residual Agregat Holdout (n = 105, 10 Kelompok `n >= 10`)

| Model (Grouped Holdout 105) | Holdout MAE | Holdout RMSE | Mean Residual (Bulat Rp5.000) | SD Residual (Bulat Rp5.000) | Kelompok Positif Tertinggi | Kelompok Negatif Terendah |
|---|---:|---:|---:|---:|---|---|
| MLR OLS (40 Fitur, PR `#148`) | Rp74.556,66 | Rp91.986,50 | +Rp10.000 | Rp90.000 | Kelompok 8 (`n=10`, +Rp70.000) | Kelompok 10 (`n=10`, −Rp50.000) |
| MLR Ridge `alpha=10` (40 Fitur, PR `#148`) | Rp74.303,62 | Rp91.771,73 | +Rp10.000 | Rp90.000 | Kelompok 8 (`n=10`, +Rp70.000) | Kelompok 10 (`n=10`, −Rp55.000) |
| Gradient Boosting (Tuned, 21 Fitur `#112`) | Rp74.756,32 | Rp92.337,93 | +Rp15.000 | Rp90.000 | Kelompok 4 (`n=11`, +Rp65.000) | Kelompok 1 (`n=11`, −Rp20.000) |

#### 3.2 Distribusi 10 Kelompok Agregat Residual — MLR Ridge `alpha=10` (PR `#148`, Bulat Rp5.000)

| Kelompok Prediksi | n | Rata-rata Aktual | Rata-rata Prediksi | Rata-rata Residual | Rata-rata \|Error\| |
|---|---:|---:|---:|---:|---:|
| Kelompok 1 | 11 | Rp430.000 | Rp410.000 | +Rp25.000 | Rp65.000 |
| Kelompok 2 | 11 | Rp550.000 | Rp540.000 | +Rp10.000 | Rp70.000 |
| Kelompok 3 | 11 | Rp600.000 | Rp610.000 | −Rp15.000 | Rp55.000 |
| Kelompok 4 | 11 | Rp705.000 | Rp650.000 | +Rp60.000 | Rp85.000 |
| Kelompok 5 | 11 | Rp675.000 | Rp685.000 | −Rp10.000 | Rp70.000 |
| Kelompok 6 | 10 | Rp750.000 | Rp705.000 | +Rp40.000 | Rp110.000 |
| Kelompok 7 | 10 | Rp720.000 | Rp745.000 | −Rp25.000 | Rp70.000 |
| Kelompok 8 | 10 | Rp865.000 | Rp795.000 | +Rp70.000 | Rp90.000 |
| Kelompok 9 | 10 | Rp820.000 | Rp830.000 | −Rp10.000 | Rp60.000 |
| Kelompok 10 | 10 | Rp890.000 | Rp945.000 | −Rp55.000 | Rp65.000 |

**Interpretasi residual & batas terhadap kebijakan harga wajar (`#22`):**
- Pada data latih OLS dengan intercept, rata-rata residual secara matematis adalah nol akibat persamaan normal OLS, sedangkan pada holdout 105 observasi (59 grup properti baru), rata-rata residual agregat sedikit positif (+Rp10.000 untuk OLS/Ridge, +Rp15.000 untuk Gradient Boosting — masih jauh lebih kecil dari SD residual ~Rp90.000).
- Pola agregat menunjukkan rata-rata residual positif terbesar pada segmen prediksi menengah-atas (`Kelompok 8`, `+Rp70.000`) dan rata-rata residual negatif terbesar pada segmen prediksi tertinggi (`Kelompok 10`, `−Rp55.000`), yang menandakan variasi atribut tak teramati (kondisi fisik bangunan, renovasi, preferensi lokal).
- **Residual adalah kesalahan model**, bukan otomatis kategori harga wajar/kemahalan. Klasifikasi harga wajar pada aplikasi mengikuti [kebijakan resmi `#22`](klasifikasi-harga-wajar.md): selisih `(aktual - referensi) / referensi × 100` dibulatkan dua desimal dengan toleransi **±6,00% inklusif** terhadap **model produksi aktif dari manifest** (`Gradient Boosting (Tuned)`).

#### 3.3 Grafik Agregat Publik (`reports/figures/issue-18/grouped/`)

Dihasilkan oleh `reports/plot_test_predictions.py` (mode publik agregat, memverifikasi tepat 105 ID holdout):
1. [`mlr_ols_actual_vs_predicted_aggregate.png`](../reports/figures/issue-18/grouped/mlr_ols_actual_vs_predicted_aggregate.png) & [`mlr_ols_residual_aggregate.png`](../reports/figures/issue-18/grouped/mlr_ols_residual_aggregate.png) — MLR OLS 40 fitur (run `#148`).
2. [`mlr_ridge_actual_vs_predicted_aggregate.png`](../reports/figures/issue-18/grouped/mlr_ridge_actual_vs_predicted_aggregate.png) & [`mlr_ridge_residual_aggregate.png`](../reports/figures/issue-18/grouped/mlr_ridge_residual_aggregate.png) — MLR Ridge `alpha=10` 40 fitur (run `#148`).
3. [`gb_prod_actual_vs_predicted_aggregate.png`](../reports/figures/issue-18/grouped/gb_prod_actual_vs_predicted_aggregate.png) & [`gb_prod_residual_aggregate.png`](../reports/figures/issue-18/grouped/gb_prod_residual_aggregate.png) — Model produksi `Gradient Boosting (Tuned)` 21 fitur (run `#112`).

---

### 4. Ringkasan Perbandingan 4 Model Produksi 21 Fitur (`#112`) & Ablation (`#133`) — Induk `#18`

Ditautkan langsung dari run terverifikasi [`reports/experiments/issue-112/README.md`](../reports/experiments/issue-112/README.md) dan [`models/tuning_report.json`](../models/tuning_report.json) tanpa pelatihan ulang.

#### 4.1 Kohort Primer 523 (21 Fitur Produksi, Grouped Split 418 Train / 105 Holdout)

| Model (21 Fitur Produksi, Kohort 523) | Parameter Terbaik (5-Fold CV) | 5-Fold CV MAE (Mean ± SD) | Holdout MAE | Holdout RMSE | Holdout MAPE | Holdout $R^2$ |
|---|---|---:|---:|---:|---:|---:|
| Linear Regression (Baseline) | Default | Rp88.253 ± Rp7.181 | Rp84.659 | Rp110.174 | 13,08% | 0,5400 |
| Ridge Regression (L2 Tuned) | `ridge__alpha=5.0` (`StandardScaler`) | Rp88.225 ± Rp7.096 | Rp84.626 | Rp110.057 | 13,06% | 0,5409 |
| Random Forest Regressor (Tuned) | `n_estimators=250`, `max_depth=10`, `min_samples_split=8`, `min_samples_leaf=2` | Rp81.915 ± Rp3.987 | Rp71.504 | Rp89.193 | 10,63% | 0,6985 |
| **Gradient Boosting (Tuned)** *(CV Winner)* | `n_estimators=100`, `learning_rate=0.05`, `max_depth=3`, `subsample=0.8` | **Rp80.621 ± Rp4.781** | **Rp74.756** | **Rp92.338** | **11,22%** | **0,6769** |

#### 4.2 Sensitivitas Kohort 544 (21 Fitur Produksi, Tanpa Filter IQR Global — 435 Train / 109 Holdout)

| Model (21 Fitur Produksi, Sensitivitas 544) | 5-Fold CV MAE | Holdout MAE | Holdout RMSE | Holdout MAPE | Holdout $R^2$ |
|---|---:|---:|---:|---:|---:|
| Linear Regression (Baseline) | Rp90.403 | Rp94.788 | Rp123.841 | 17,70% | 0,5593 |
| Ridge Regression (L2 Tuned) | Rp90.234 | Rp94.960 | Rp123.720 | 17,73% | 0,5602 |
| Random Forest Regressor (Tuned) | Rp86.491 | Rp93.039 | Rp132.418 | 17,98% | 0,4962 |
| **Gradient Boosting (Tuned)** *(CV Winner)* | **Rp83.408** | **Rp93.683** | **Rp134.393** | **17,91%** | **0,4810** |

#### 4.3 Masukan Ablation & Validasi Antar-Kecamatan (`#133`)

Dari [`reports/experiments/issue-133/README.md`](../reports/experiments/issue-133/README.md) (Random Forest parameter tetap pada 5-fold grouped CV data latih):
- **Kohort 523:** Lengkap 21 fitur `Rp82.414` (± `Rp4.590`); tanpa blok fasilitas & skor `Rp98.446` (`+Rp16.032`); tanpa blok jarak & indeks `Rp80.799` (`−Rp1.615`). Validasi *leave-one-district-out* (16 kecamatan): MAE berbobot **`Rp85.997`**.
- **Kohort 544:** Lengkap 21 fitur `Rp87.779`; tanpa fasilitas `Rp120.551` (`+Rp32.771`); tanpa jarak `Rp84.840` (`−Rp2.939`); MAE berbobot antar-kecamatan **`Rp90.106`**.

---

## Bagian II — Arsip Pembanding Historis (Random Split 80:20, 40 Fitur — PR #91/#106/#134/#139)

> **Status: Arsip Historis.** Disimpan untuk keterlacakan sebelum penerapan grouped split (`#132`). Artefak baseline Samuel tetap dipertahankan utuh di `models/mlr_hedonic.py` dan `models/mlr_coefficients.json`. Untuk arsip tuning 509 baris random split (`#36`), lihat [`docs/hasil-tuning-rf-gb.md`](hasil-tuning-rf-gb.md).

- **Konfigurasi historis:** `data/staging/survey_clean_v1.csv`, 523 baris (`418/105`), `train_test_split(test_size=0.20, random_state=42, shuffle=True)`, 40 fitur, Ridge `alpha=1.0`.
- **Intercept historis:** OLS `Rp264.899,58` | Ridge `Rp251.522,53`.
- **Metrik historis (40 fitur, random split):**
  - MLR (OLS): CV MAE `Rp73.949,31`, Test MAE `Rp74.982,14`, RMSE `Rp99.906,60`, MAPE `13,10%`, $R^2$ `0,6991`.
  - Ridge (`alpha=1.0`): CV MAE `Rp73.676,97`, Test MAE `Rp74.629,41`, RMSE `Rp98.850,74`, MAPE `13,01%`, $R^2$ `0,7054`.
  - Random Forest (tuned, 40 fitur random): Test MAE `Rp63.046,24`, RMSE `Rp91.154,42`, MAPE `11,68%`, $R^2$ `0,7495`.
  - Gradient Boosting (tuned, 40 fitur random): Test MAE `Rp63.164,55`, RMSE `Rp89.469,06`, MAPE `11,27%`, $R^2$ `0,7587`.
- **Catatan privasi arsip:** Rincian unit individual pada dokumen historis sebelumnya telah dihapus dari narasi publik sesuai kebijakan `#42`.

---

## Reproduksibilitas dan Pengujian

```powershell
# Reproduksi eksperimen MLR hedonik grouped resmi (#29 / PR #148) ke folder internal terabaikan Git
python -m models.mlr_grouped_candidate

# Reproduksi visualisasi & ringkasan residual agregat publik (#38)
python reports/plot_test_predictions.py --predictions models/artifacts/issue-29-grouped/holdout_predictions.csv --model "Ridge Regression (L2 Tuned)" --split data/split_ids_ablation.csv --output reports/figures/issue-18/grouped --prefix mlr_ridge_ --overwrite

# Jalankan seluruh unit test Python & JavaScript
python -m unittest discover -s tests -p "test_*.py"
node --test tests/*.js
```

Notebook terkait: [`notebooks/04b_mlr_grouped.ipynb`](../notebooks/04b_mlr_grouped.ipynb) (tinjauan cepat `#29`) dan [`notebooks/04_multiple_linear_regression.ipynb`](../notebooks/04_multiple_linear_regression.ipynb) (ringkasan lengkap `#18`/`#29`/`#38`).
