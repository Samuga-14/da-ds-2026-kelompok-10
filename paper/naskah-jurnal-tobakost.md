# Analisis Faktor Penentu Tarif dan Prediksi Harga Sewa Kos di Kabupaten Toba Menggunakan Pendekatan Ekonometrik Hedonik dan Algoritma Ensemble Learning

**Samuel Bona Tua Hutagaol¹\*, Epelina Oktavia Pangaribuan¹, Intan Sonia Siregar¹, Novsiana Silalahi¹, Esthefany Christin Sipahutar¹, Oppir Hutapea¹**  
¹Program Studi `[Isi Nama Program Studi]`, Institut Teknologi Del, Laguboti, Kabupaten Toba, Sumatera Utara, Indonesia  
\*Korespondensi: `[isi email korespondensi tim]`

---

## Abstrak

Penetapan harga sewa kamar kos di Kabupaten Toba, khususnya di sekitar kawasan pendidikan dan pusat ekonomi seperti Laguboti dan Balige, umumnya masih bersifat subjektif tanpa acuan kuantitatif yang memadukan spesifikasi fasilitas dan aksesibilitas lokasi. Penelitian ini bertujuan menganalisis faktor-faktor yang berasosiasi dengan variasi tarif sewa kos ekuivalen bulanan serta mengevaluasi performa empat algoritma regresi untuk memprediksi tarif secara transparan. Data primer dikumpulkan melalui survei terstruktur terhadap 594 respons unit kos di 16 kecamatan Kabupaten Toba. Setelah melalui proses normalisasi satuan, deduplikasi entitas, dan validasi domain pada *staging* (569 baris, 0 sel kosong), sebanyak **557 unit** lolos kriteria analisis deskriptif (`accepted_for_analysis = 1`) dan dimuat ke dalam *data warehouse* SQLite berarsitektur *star schema*, sedangkan **523 unit** memenuhi syarat pemodelan (`model_ready = 1`, dibagi menjadi 418 data latih dan 105 data uji dengan rasio 80:20). Analisis eksploratif menunjukkan median tarif sewa bulanan sebesar Rp675.000 (IQR Rp550.000–Rp800.000). Uji korelasi Spearman membuktikan hubungan positif kuat antara jumlah fasilitas dan tarif ($\rho = 0{,}6361$, $p = 1{,}70 \times 10^{-64}$), sementara seluruh 20 perbandingan fasilitas individual menggunakan uji Mann–Whitney U tetap signifikan setelah koreksi Benjamini–Hochberg ($q_{\text{BH}} < 0{,}05$), dengan selisih median tertinggi pada pemanas air (+Rp683.333), AC (+Rp554.167), televisi (+Rp325.000), *shower* (+Rp225.000), Wi-Fi (+Rp200.000), dan kamar mandi dalam (+Rp200.000). Sebaliknya, korelasi tujuh variabel jarak terhadap tarif cenderung lemah ($\rho = -0{,}2476$ pada jarak jalan raya utama). Pada pipeline evaluasi 21 fitur *serving* dengan *5-fold cross-validation*, **Random Forest Regressor (Tuned)** memperoleh performa uji terbaik berdasarkan MAE sebesar **Rp69.786** (RMSE Rp103.846; MAPE 12,52%; $R^2 = 0{,}6749$), diikuti **Gradient Boosting Regressor (Tuned)** dengan MAE uji **Rp70.935** dan CV MAE 5-fold terendah **Rp74.413**, mengungguli baseline Linear Regression (MAE Rp82.187; $R^2 = 0{,}6171$) dan Ridge Regression (MAE Rp82.972; $R^2 = 0{,}6125$). Hasil penelitian ini diintegrasikan ke dalam prototipe aplikasi web **TobaKost** untuk membantu calon penyewa dan pengelola kos melakukan perbandingan tarif secara objektif.

**Kata kunci:** *harga sewa kos, hedonik, machine learning, random forest, gradient boosting, data warehouse, Kabupaten Toba*

---

## Abstract

*Boarding house rental pricing in Toba Regency, particularly around educational and economic hubs such as Laguboti and Balige, often relies on subjective owner estimates rather than transparent quantitative benchmarks linking room facilities and locational accessibility. This study analyzes factors associated with monthly equivalent boarding house rent and evaluates four supervised regression models to predict fair rental prices. Primary survey data covering 594 responses across 16 districts in Toba Regency underwent unit standardization, entity deduplication, and domain validation into a zero-missing-cell staging layer (569 rows), yielding **557 accepted records** loaded into a SQLite star-schema data warehouse and **523 model-ready records** (418 train, 105 test; 80:20 split). Exploratory analysis shows a median monthly rent of IDR 675,000 (IQR IDR 550,000–800,000). Spearman correlation reveals a strong positive association between facility count and rent ($\rho = 0.6361$, $p = 1.70 \times 10^{-64}$), and all 20 individual facility comparisons remain statistically significant under two-sided Mann–Whitney U tests with Benjamini–Hochberg correction ($q_{\text{BH}} < 0.05$). In contrast, bivariate correlations between seven distance-to-amenity measures and rent remain weak (strongest at main road distance, $\rho = -0.2476$). In the 21-feature serving benchmark with 5-fold cross-validation, **Tuned Random Forest** achieves the lowest test MAE of **IDR 69,786** (RMSE IDR 103,846; MAPE 12.52%; $R^2 = 0.6749$), closely followed by **Tuned Gradient Boosting** (test MAE IDR 70,935; lowest 5-fold CV MAE IDR 74,413), outperforming Linear Regression (test MAE IDR 82,187; $R^2 = 0.6171$) and Ridge Regression (test MAE IDR 82,972; $R^2 = 0.6125$). The validated models and star-schema analytics are deployed in the **TobaKost** web prototype to support data-driven rental comparisons.*

**Keywords:** *boarding house rent, hedonic pricing, machine learning, random forest, gradient boosting, star schema, Toba Regency*

---

## 1. Pendahuluan

Pertumbuhan jumlah mahasiswa, pelajar, dan tenaga kerja di Kabupaten Toba—khususnya di sekitar kawasan pendidikan seperti Institut Teknologi Del di Kecamatan Laguboti serta pusat aktivitas perdagangan dan pemerintahan di Kecamatan Balige—mendorong tingginya permintaan hunian sewa berupa kamar kos. Meskipun demikian, informasi pasar sewa kos di daerah semi-perkotaan seperti Kabupaten Toba umumnya tidak terdokumentasi secara terpusat. Pemilik kos kerap menetapkan tarif berdasarkan perkiraan subjektif atau perbandingan informal antar-tetangga, sementara calon penyewa kesulitan menilai apakah tarif yang ditawarkan sepadan dengan ukuran kamar, kelengkapan fasilitas, sistem keamanan, dan jarak menuju pusat aktivitas [1], [2].

Dalam literatur ekonomi properti dan *hedonic pricing*, harga suatu hunian sewa dipandang sebagai fungsi dari kumpulan atribut fisik dan aksesibilitas lokasinya [3]. Pada konteks kamar kos di Indonesia, sejumlah penelitian terdahulu menerapkan metode *Multiple Linear Regression* (MLR) untuk memodelkan pengaruh fasilitas dan jarak terhadap tarif kos di berbagai kota seperti Malang, Jatiwaringin, Bengkayang, dan kota lainnya [4], [5], [6], [7]. Selain pendekatan linear, studi perbandingan di Batam dan Jakarta menunjukkan bahwa algoritma *ensemble learning* berbasis pohon keputusan—seperti *Random Forest* dan *Gradient Boosting*—sering kali mampu menangkap interaksi non-linear antar-fasilitas serta menghasilkan galat prediksi yang lebih rendah daripada regresi linear biasa [8], [9]. Penelitian terkait rekomendasi fitur hunian sewa juga menegaskan pentingnya seleksi fitur yang bersih serta pencegahan kebocoran target (*data leakage*) agar model dapat digeneralisasikan dengan baik [10].

Meskipun berbagai studi prediksi harga kos telah dilakukan di kota-kota besar, masih sedikit kajian yang secara khusus membangun dataset survei primer terstandar di kawasan kabupaten semi-perkotaan dengan variasi kontrak pembayaran (bulanan vs tahunan), satuan jarak yang heterogen, dan distribusi spasial yang tidak merata antar-kecamatan. Selain itu, banyak penelitian sebelumnya berhenti pada pelatihan model di notebook tanpa menyelaraskan *pipeline* pembersihan data 4 dimensi, *star schema data warehouse*, uji statistik berganda (*multiple testing*), dan *endpoint* aplikasi web yang siap digunakan oleh pengguna akhir.

Berdasarkan celah tersebut, penelitian ini memberikan tiga kontribusi utama:
1. Menyusun dataset primer tervalidasi dari 594 respons survei kos di 16 kecamatan Kabupaten Toba melalui *pipeline* normalisasi, deduplikasi logis, dan pemodelan *star schema* SQLite (`557` baris *accepted*, `523` baris *model-ready*).
2. Mengukur kekuatan asosiasi spesifikasi kamar, 20 indikator fasilitas (dengan koreksi Benjamini–Hochberg), keamanan, dan 7 metrik jarak meter terhadap tarif sewa bulanan ternormalisasi (`harga_bulanan_norm`), disertai interpretasi koefisien hedonik *ceteris paribus* dan analisis keterbatasan non-kausalitas.
3. Membandingkan performa empat algoritma regresi—Linear Regression (OLS), Ridge Regression, Random Forest Regressor, dan Gradient Boosting Regressor—serta mengintegrasikan model terbaik ke dalam sistem web **TobaKost** untuk pencarian kos dan estimasi tarif interaktif.

---

## 2. Metodologi Penelitian

Alur penelitian dirancang secara bertahap mulai dari akuisisi data primer, pembersihan dan normalisasi 4 dimensi kualitas data, pemuatan ke *data warehouse star schema*, analisis data eksploratif dan statistik, hingga pelatihan serta evaluasi model prediktif yang disajikan melalui REST API dan *dashboard* web.

### 2.1 Akuisisi dan Normalisasi Data Survei

Data primer dikumpulkan melalui survei kuesioner Google Form pada rentang waktu 24 Oktober hingga 1 Desember 2026 terhadap unit-unit kos di Kabupaten Toba (`data/raw/SurveyKosTobaNew.csv`), menghasilkan **594 baris** dan **35 kolom**. Berkas sumber mentah disimpan secara *immutable* dan diproses oleh skrip `etl/normalize_survey.py` untuk menjamin empat dimensi kualitas data:
- **Completeness:** Menangani 50 sel kosong pada data mentah melalui normalisasi kategori dan imputasi berbasis aturan domain (seperti imputasi terstruktur pada `tujuan_utama` dan `status_penyewa`, serta imputasi nilai jarak eksternal bernilai nol pada 13 baris), menghasilkan **0 sel kosong** di seluruh tabel *staging*.
- **Uniqueness:** Menstandardisasi ejaan nama kos (menyatukan 17 kelompok variasi ejaan pada 23 baris), mengeluarkan 1 entitas non-kos, serta membuang 24 baris duplikasi entitas logis sehingga diperoleh **569 baris** unik pada *staging* (`data/staging/survey_clean_v1.csv`, 109 kolom; 0 *exact duplicate* dan 0 *logical duplicate*).
- **Consistency:** Mengonversi seluruh harga sewa tahunan menjadi ekuivalen bulanan (`harga_bulanan_norm = harga_sewa / 12` untuk kontrak tahunan), memparsing format luas kamar tekstual (misalnya `4x4` $\rightarrow 16\text{ m}^2$), mengonversi satuan jarak kilometer ke meter, serta menstandardisasi kategori keamanan (`Penjaga & CCTV`, `Penjaga/Satpam`, `CCTV`, `Tidak Ada`), tipe kamar mandi (`dalam`, `luar`), parkir, aturan jam malam, dan kategori lantai.
- **Validity:** Menetapkan flag `accepted_for_analysis = 1` bagi unit kos berstatus beroperasi dengan luas kamar logis ($4 \le \text{luas} \le 36\text{ m}^2$) dan tarif bulanan logis ($\text{Rp150.000} \le \text{harga} \le \text{Rp5.000.000}$). Sebanyak **557 baris** lolos sebagai kohort *accepted* dan 12 baris ditolak (6 luas tidak logis, 4 harga tidak logis, 1 kos tidak beroperasi, serta 1 kombinasi harga/luas tidak logis dan tidak beroperasi).

Selain itu, penanda statistik `price_anomaly_iqr` mencatat 27 kandidat pencilan di luar pagar IQR ($\text{Rp175.000}$–$\text{Rp1.175.000}$). Untuk menjaga objektivitas deskriptif, ke-27 baris tersebut tetap dipertahankan pada analisis EDA (`accepted_for_analysis = 1`), namun disaring bersama kriteria kelayakan fitur lain untuk membentuk subset **`model_ready = 1`** sebanyak **523 baris**.

### 2.2 Arsitektur Data Warehouse Star Schema

Sebanyak 557 baris *accepted* dimuat oleh `etl/run_survey_star_schema.py` ke dalam SQLite *data warehouse* (`data/tobakost_survey_warehouse.db`) dengan model *star schema* ber-grain satu baris per unit kos:
- **Tabel Fakta (`fact_sewa_kos`):** Menyimpan kunci asing menuju seluruh dimensi, `harga_bulanan_norm`, 7 jarak aksesibilitas dalam meter, serta flag kualitas (`accepted_for_analysis`, `model_ready`, `price_anomaly_iqr`).
- **Tabel Dimensi:** `dim_lokasi` (kecamatan, desa/kelurahan, nama kos, tujuan utama), `dim_spesifikasi_kamar` (luas kamar, jumlah lantai, tipe kamar mandi, dan indikator fasilitas kamar), `dim_fasilitas_aturan` (kategori penghuni, status penyewa, Wi-Fi, keamanan, parkir, dapur, aturan jam malam, listrik), dan `dim_kontrak_sewa` (periode sewa, `sewa_tahunan`, faktor konversi).
- **Analytic View (`vw_mart_kos_lengkap`):** Menggabungkan fakta dan seluruh dimensi secara terpadu sebagai sumber tunggal (*single source of truth*) bagi REST API dan *pipeline* pelatihan model.

### 2.3 Metode Analisis Statistik (EDA)

Analisis eksploratif dijalankan pada kohort 557 baris *accepted*:
1. **Ringkasan Deskriptif:** Menggunakan median dan rentang antarkuartil (Q1–Q3) sebagai ukuran pemusatan utama karena distribusi harga sewa miring ke kanan (*right-skewed*).
2. **Uji Fasilitas:** Hubungan antara `jumlah_fasilitas` (19 indikator kamar/kamar mandi) dan `harga_bulanan_norm` diukur dengan korelasi peringkat Spearman ($\rho$). Perbandingan tarif antar kelompok *ada* vs *tidak ada* pada 20 indikator fasilitas (19 fasilitas kamar + Wi-Fi) diuji menggunakan uji **Mann–Whitney U** dua sisi dengan ukuran efek *rank-biserial* serta koreksi *False Discovery Rate* **Benjamini–Hochberg (BH)** pada ambang $q_{\text{BH}} < 0{,}05$.
3. **Uji Aksesibilitas & Kontingensi Kategori:** Korelasi Spearman dihitung untuk 7 variabel jarak dalam meter (`jarak_*_m`). Hubungan antara `kategori_penghuni` dan `status_penyewa` diuji menggunakan *Chi-Square test of independence* serta *Cramer's V*.

### 2.4 Rekayasa Fitur dan Skema Pemodelan Regresi

Pemodelan menggunakan **523 baris `model_ready = 1`**, yang dibagi secara reproducible (`train_test_split`, `test_size = 0,20`, `random_state = 42`) menjadi **418 data latih** dan **105 data uji**. Variabel target adalah `harga_bulanan_norm` (Rupiah/bulan). Penelitian ini menjalankan dua konfigurasi fitur yang terdokumentasi terpisah:
1. **Pipeline Serving Aplikasi (21 Fitur — `models/features.py`):** Terdiri atas `luas_kamar_m2`, `jumlah_lantai`, 12 indikator biner fasilitas/aturan (`km_dalam`, `is_ac`, `is_wifi`, `ada_tv`, `ada_meja_belajar`, `parkir_mobil`, `dapur_pribadi`, `dapur_bersama`, `keamanan_penjaga`, `keamanan_cctv`, `bebas_24jam`, `listrik_termasuk`), 4 variabel jarak (`jarak_ke_kampus_kantor_sekolah_terdekat_km`, `jarak_ke_pasar_km`, `jarak_krusial_km`, `jarak_ke_jalan_raya_m`), variabel kontrol `is_tahunan`, serta 2 fitur turunan komposit (`skor_kelengkapan_fasilitas` dan `indeks_aksesibilitas_lokasi`).
2. **Pipeline Interpretasi Ekonometrik Hedonik (40 Fitur — `models/mlr_hedonic.py`):** Menggunakan seluruh indikator biner fasilitas, variabel jarak meter, serta variabel *dummy* kategori dengan *reference baseline* eksplisit (`Balige` untuk kecamatan, `Putra` untuk penghuni, `Pekerja` untuk status penyewa) tanpa fitur komposit turunan agar koefisien $\beta_i$ dapat ditafsirkan secara kondisional (*ceteris paribus*).

Empat algoritma regresi dibandingkan pada *split* latih/uji yang sama menggunakan **5-Fold Cross-Validation** (`KFold(n_splits=5, shuffle=True, random_state=42)`) dan `GridSearchCV` pada data latih dengan fungsi skor *negatif Mean Absolute Error*:
1. **Linear Regression (OLS)** sebagai *baseline*.
2. **Ridge Regression (L2)** dengan pencarian $\alpha \in \{0{,}5;\; 1{,}0;\; 2{,}0;\; 5{,}0;\; 10{,}0\}$.
3. **Random Forest Regressor** dengan pencarian `n_estimators` $\in \{150, 250\}$, `max_depth` $\in \{6, 10, \text{None}\}$, `min_samples_split` $\in \{4, 8\}$, dan `min_samples_leaf` $\in \{1, 2\}$.
4. **Gradient Boosting Regressor** dengan pencarian `n_estimators` $\in \{100, 150\}$, `learning_rate` $\in \{0{,}05;\; 0{,}08\}$, `max_depth` $\in \{3, 4\}$, dan `subsample` $\in \{0{,}8;\; 1{,}0\}$.

Evaluasi kinerja menggunakan empat metrik: **MAE** (Mean Absolute Error dalam Rupiah, sebagai metrik utama), **RMSE**, **MAPE** (%), dan koefisien determinasi **$R^2$**.

---

## 3. Hasil dan Pembahasan

### 3.1 Profil Sebaran Harga dan Wilayah (n = 557)

Pada kohort 557 baris *accepted*, tarif sewa ekuivalen bulanan memiliki **median Rp675.000**, **rata-rata Rp688.833** (SD Rp216.857), kuartil pertama (Q1) Rp550.000, kuartil ketiga (Q3) Rp800.000, minimum Rp166.667, dan maksimum Rp1.550.000. Sebaran observasi terkonsentrasi di Kecamatan **Balige** ($n = 221$, median Rp725.000, rata-rata Rp753.756) dan **Laguboti** ($n = 143$, median Rp725.000, rata-rata Rp737.005), yang secara bersama menyumbang 65,4% dari total sampel. Kecamatan Ajibata ($n = 28$, median Rp725.000) dan Porsea ($n = 33$, median Rp625.000) berada pada klaster tarif menengah-tinggi, sedangkan kecamatan seperti Borbor ($n = 25$, median Rp425.000) dan Habinsaran ($n = 16$, median Rp362.500) mencatat tarif yang jauh lebih rendah. Ketidakmerataan jumlah sampel lintas kecamatan menunjukkan bahwa ringkasan agregat kabupaten sangat dipengaruhi oleh pasar Balige dan Laguboti, sehingga perbandingan kelompok dengan sampel kecil ($n < 5$) perlu ditafsirkan secara hati-hati.

Berdasarkan karakteristik kamar dan kontrak, kos dengan luas $> 12\text{--}16\text{ m}^2$ ($n = 145$) memiliki median Rp825.000 dibanding Rp625.000 pada $> 8\text{--}12\text{ m}^2$ ($n = 320$) dan Rp475.000 pada $\le 8\text{ m}^2$ ($n = 67$). Unit berpenghuni **Putri** ($n = 154$) dan **Campur** ($n = 258$) mencatat median Rp700.000, lebih tinggi daripada kategori **Putra** ($n = 145$, median Rp575.000). Uji kontingensi antara `kategori_penghuni` dan `status_penyewa` menghasilkan $\chi^2 = 12{,}2377$ ($df = 6$, $p = 0{,}0569$, *Cramer's V* $= 0{,}1048$), menandakan asosiasi yang lemah dan tidak signifikan pada $\alpha = 0{,}05$.

### 3.2 Pengaruh Fasilitas dan Aksesibilitas Lokasi

Korelasi peringkat Spearman antara jumlah fasilitas kamar dan harga bulanan mencapai **$\rho = 0{,}6361$ ($p = 1{,}70 \times 10^{-64}$, $n = 557$)**, menunjukkan asosiasi positif yang kuat pada sampel. Uji Mann–Whitney U dua sisi menunjukkan bahwa seluruh **20 dari 20 indikator fasilitas** tetap signifikan setelah koreksi Benjamini–Hochberg ($q_{\text{BH}} < 0{,}05$). Ringkasan fasilitas utama disajikan pada Tabel 1.

**Tabel 1.** Hasil Uji Mann–Whitney U dan Koreksi Benjamini–Hochberg untuk Fasilitas Utama ($n = 557$)

| Fasilitas | $n$ (Ada / Tidak) | Median Ada (Rp) | Median Tidak (Rp) | $\Delta$ Median (Rp) | Rank-Biserial | $q_{\text{BH}}$ |
|---|---:|---:|---:|---:|---:|---:|
| Pemanas air | 21 / 536 | 1.350.000 | 666.667 | +683.333 | +0,981 | $4{,}4 \times 10^{-14}$ |
| AC | 32 / 525 | 1.204.167 | 650.000 | +554.167 | +0,932 | $2{,}5 \times 10^{-18}$ |
| *Shower* | 126 / 431 | 850.000 | 625.000 | +225.000 | +0,775 | $4{,}1 \times 10^{-39}$ |
| Wi-Fi | 389 / 168 | 725.000 | 525.000 | +200.000 | +0,707 | $4{,}1 \times 10^{-39}$ |
| Televisi | 45 / 512 | 975.000 | 650.000 | +325.000 | +0,666 | $2{,}2 \times 10^{-13}$ |
| Kamar mandi dalam | 490 / 67 | 700.000 | 500.000 | +200.000 | +0,657 | $7{,}1 \times 10^{-18}$ |
| Dipan | 379 / 178 | 725.000 | 550.000 | +175.000 | +0,559 | $1{,}1 \times 10^{-25}$ |
| Lemari | 461 / 96 | 700.000 | 500.000 | +200.000 | +0,501 | $2{,}4 \times 10^{-14}$ |
| Kloset duduk | 106 / 451 | 818.750 | 650.000 | +168.750 | +0,497 | $3{,}7 \times 10^{-15}$ |
| Meja belajar | 419 / 138 | 700.000 | 600.000 | +100.000 | +0,307 | $8{,}4 \times 10^{-8}$ |

Pada aspek keamanan, median tarif meningkat bertingkat dari kategori **Tidak Ada** ($n = 249$, median Rp575.000), **CCTV** ($n = 163$, Rp666.667), **Penjaga/Satpam** ($n = 77$, Rp775.000), hingga **Penjaga & CCTV** ($n = 68$, Rp850.000). Dari sisi aksesibilitas jarak dalam satuan meter (Tabel 2), hubungan bivariat dengan harga umumnya lemah: korelasi negatif terkuat ditemukan pada jarak ke jalan raya utama ($\rho = -0{,}2476$, $p = 3{,}15 \times 10^{-9}$), artinya unit yang lebih dekat ke jalan raya cenderung bertarif sedikit lebih tinggi, sedangkan jarak ke fasilitas kesehatan ($\rho = +0{,}1827$), pasar/minimarket ($\rho = +0{,}1405$), dan pusat kota ($\rho = +0{,}1230$) berkorelasi positif lemah—yang sebagian dipengaruhi komposisi klaster wilayah (misalnya kos mahasiswa di Sitoluama, Laguboti yang relatif lebih jauh dari pusat kota Balige namun bertarif menengah-tinggi).

**Tabel 2.** Korelasi Spearman Tujuh Variabel Jarak (Meter) terhadap Tarif Bulanan ($n = 557$)

| Variabel Jarak (m) | Median Jarak (m) | Spearman $\rho$ | $p$-value (nominal) | Interpretasi Arah |
|---|---:|---:|---:|---|
| Jalan raya utama | 50 | $-0{,}2476$ | $3{,}15 \times 10^{-9}$ | Lemah negatif (lebih dekat $\rightarrow$ tarif cenderung lebih tinggi) |
| Tempat ibadah | 400 | $-0{,}0421$ | $0{,}3209$ | Sangat lemah, tidak signifikan |
| Kampus / sekolah / kantor | 500 | $-0{,}0421$ | $0{,}3213$ | Sangat lemah, tidak signifikan |
| Laundry | 300 | $+0{,}0120$ | $0{,}7772$ | Sangat lemah, tidak signifikan |
| Pusat kota | 700 | $+0{,}1230$ | $0{,}0036$ | Lemah positif |
| Pasar / minimarket | 600 | $+0{,}1405$ | $0{,}0009$ | Lemah positif |
| Fasilitas kesehatan | 1.000 | $+0{,}1827$ | $1{,}43 \times 10^{-5}$ | Lemah positif |

### 3.3 Interpretasi Koefisien Hedonik MLR (Pipeline 40 Fitur)

Untuk mengendalikan efek serempak antar-atribut (*ceteris paribus*), model MLR hedonik 40 prediktor dilatih pada 418 data latih dengan kecamatan referensi Balige ($B_0 = \text{Rp264.899,58}$). Enam prediktor dengan koefisien OLS positif terbesar adalah **AC** (+Rp212.440,55), **dapur pribadi** (+Rp74.297,93), **Wi-Fi** (+Rp69.921,74), **kulkas pribadi** (+Rp57.409,05), **kamar mandi dalam** (+Rp42.531,71), dan **penjaga/satpam** (+Rp38.536,53). Sementara `sewa_tahunan` memiliki koefisien negatif (-Rp71.703,09) yang mencerminkan bahwa kontrak tahunan yang dikonversi ke ekuivalen bulanan cenderung memiliki tarif rata-rata per bulan lebih rendah daripada kontrak bulanan saat fitur lain dikendalikan. Temuan ini tetap bersifat asosiasional kondisional pada data survei, bukan estimasi kausal mutlak.

### 3.4 Perbandingan Kinerja Model Prediktif dan Analisis Kesalahan

Evaluasi keempat model pada *pipeline serving* 21 fitur (`models/train_models.py`, 418 latih / 105 uji) disajikan pada Tabel 3. Seluruh model dievaluasi pada test set yang identik (`data/split_ids.csv`).

**Tabel 3.** Perbandingan Empat Model Regresi pada *Pipeline Serving* 21 Fitur ($n_{\text{train}} = 418$, $n_{\text{test}} = 105$)

| Model | Hyperparameter Terbaik (5-Fold CV) | CV MAE 5-Fold (Rp) | Test MAE (Rp) | Test RMSE (Rp) | Test MAPE | Test $R^2$ |
|---|---|---:|---:|---:|---:|---:|
| Linear Regression (Baseline) | Default | 85.849 | 82.187 | 112.694 | 15,00% | 0,6171 |
| Ridge Regression (L2 Tuned) | `alpha=5.0` | 85.555 | 82.972 | 113.378 | 15,06% | 0,6125 |
| **Random Forest Regressor (Tuned)** | `n_estimators=250`, `max_depth=6`, `min_samples_split=4`, `min_samples_leaf=1` | 78.390 | **69.786** | **103.846** | 12,52% | **0,6749** |
| Gradient Boosting Regressor (Tuned) | `n_estimators=100`, `learning_rate=0.08`, `max_depth=4`, `subsample=0.8` | **74.413** | 70.935 | 105.331 | **12,18%** | 0,6655 |

Dibanding baseline Linear Regression (Test MAE Rp82.187), **Random Forest Regressor (Tuned)** menurunkan Test MAE sebesar **Rp12.401/bulan (-15,09%)** menjadi **Rp69.786** dengan Test RMSE terendah (Rp103.846) dan Test $R^2$ tertinggi (**0,6749**). **Gradient Boosting Regressor (Tuned)** mencatat performa sangat kompetitif dengan **5-fold CV MAE terendah (Rp74.413)** dan **Test MAPE terendah (12,18%)**. Dari sisi *feature importance* Random Forest, lima fitur dominan yang mendorong prediksi adalah `skor_kelengkapan_fasilitas` (**61,95%**), `luas_kamar_m2` (**16,39%**), `jarak_krusial_km` (**3,60%**), `indeks_aksesibilitas_lokasi` (**3,13%**), dan `jarak_ke_kampus_kantor_sekolah_terdekat_km` (**2,62%**).

Sebagai catatan metodologis penting, pada eksperimen pembanding berbasis matriks desain 40 fitur lengkap (dengan *dummy* kecamatan dan tanpa skor komposit), model *ensemble* mencapai performa yang lebih tinggi lagi (Random Forest Test MAE Rp63.046,24; Gradient Boosting Test $R^2 = 0{,}7587$, Test RMSE Rp89.469,06). Perbedaan ini menunjukkan bahwa penyertaan identitas kecamatan secara eksplisit memberikan informasi spasial tambahan yang tidak sepenuhnya tertangkap oleh indeks aksesibilitas agregat, sehingga pengembangan *serving* versi berikutnya dapat mengevaluasi penyertaan fitur wilayah secara terstandar.

Pada analisis kesalahan (*error analysis*) terhadap 105 data uji *Random Forest (Tuned)*, rata-rata residual ($e = Y_{\text{aktual}} - \hat{Y}$) adalah **-Rp6.805**, dengan rentang dari **-Rp349.734** hingga **+Rp582.889**. Kasus galat terbesar terjadi pada unit dengan karakteristik yang menyimpang dari pola umum kelompoknya—misalnya *Kos Marimar* di Balige (luas $5\text{ m}^2$, tanpa AC/KM dalam, skor fasilitas 2,0, namun tarif aktual Rp1.000.000 vs prediksi Rp417.111; residual +Rp582.889) dan *Martha Naibaho* di Balige (luas $16\text{ m}^2$, skor fasilitas 2,0, namun tarif aktual Rp250.000 vs prediksi Rp599.734; residual -Rp349.734). Hal ini mengonfirmasi bahwa faktor kualitatif yang belum terekam survei (seperti kondisi bangunan fisik, usia bangunan, reputasi pengelola, atau potensi salah lapor responden) turut memengaruhi variasi harga di lapangan.

### 3.5 Implementasi Prototipe Sistem Web TobaKost

Model terbaik dan *star schema* SQLite diintegrasikan ke dalam aplikasi web ringan berbasis Python REST API (`backend/api/http.py`) dan antarmuka HTML/CSS/JavaScript dengan visualisasi interaktif **Plotly.js** dan **Leaflet.js**. Pengujian endpoint lokal mengonfirmasi seluruh layanan aktif: `/api/health` (HTTP 200, 557 baris warehouse dan model Random Forest v1.9.1 termuat), `/api/data` (557 unit), `/api/issue44/data` (569 *staging*, 557 *accepted*, 12 *rejected*), serta `/api/predict` yang mengembalikan estimasi tarif bulanan/tahunan beserta simulasi dampak penambahan fasilitas dan menolak input tidak valid (HTTP 400).

---

## 4. Kesimpulan dan Saran

Penelitian ini berhasil membangun alur analitik dan pemodelan prediktif terintegrasi untuk pasar sewa kos di Kabupaten Toba berbasis 594 respons survei primer (`557` baris *accepted*, `523` baris *model-ready*). Hasil eksplorasi menunjukkan median tarif bulanan sebesar Rp675.000 dengan konsentrasi sampel di Balige dan Laguboti. Kelengkapan fasilitas memiliki asosiasi positif kuat dengan tarif ($\rho = 0{,}6361$), dan seluruh 20 fasilitas yang diuji signifikan setelah koreksi Benjamini–Hochberg, sementara korelasi jarak secara bivariat umumnya lemah ($\rho = -0{,}2476$ pada jalan raya). Dalam pemodelan regresi 21 fitur *serving*, **Random Forest Regressor (Tuned)** memperoleh Test MAE terendah (**Rp69.786**, $R^2 = 0{,}6749$) dan **Gradient Boosting Regressor (Tuned)** memperoleh CV MAE 5-fold terendah (**Rp74.413**), keduanya mengungguli baseline Linear dan Ridge Regression.

Untuk pengembangan selanjutnya disarankan: (1) melakukan pemilihan model final berbasis metrik *cross-validation* (CV MAE) agar *test set* murni dipakai untuk evaluasi akhir; (2) mengintegrasikan fitur spasial kecamatan dan atribut kondisi fisik bangunan ke dalam *pipeline serving*; (3) memperluas pemerataan sampel survei pada kecamatan berobservasi kecil serta memverifikasi koordinat GPS aktual unit kos; dan (4) melaksanakan uji kegunaan formal bersama calon penyewa dan pemilik kos pada versi aplikasi yang dipublikasikan secara daring.

---

## Daftar Pustaka

[1] A. Bulanov, A. Saro, L. Salwa, Y. Fitriani, F. Arkana, G. B. Putra, dan P. Ramadan, “Persepsi Mahasiswa UIN Sjech M. Djamil Djambek Bukittinggi terhadap Keadilan Ekonomi dalam Praktik Penetapan Harga Sewa Kos di Kawasan Kubang Putiah,” *EDU RESEARCH*, 2026.

[2] F. A. Nazaha, V. Amalia, D. R. Putri, dan V. Violita, “Pengaruh Faktor Keamanan, Lingkungan, dan Aturan terhadap Harga Sewa Kos di Yogyakarta,” *Jurnal Ekonomi Manajemen dan Sosial (JEMeS)*, vol. 7, no. 1, hlm. 76–85, 2024.

[3] M. Yazdani, “Machine Learning, Deep Learning, and Hedonic Methods for Real Estate Price Prediction,” arXiv preprint arXiv:2110.07151, 2021.

[4] M. R. Fahlepi dan A. Widjaja, “Penerapan Metode Multiple Linear Regression Untuk Prediksi Harga Sewa Kamar Kost,” *Jurnal STRATEGI*, vol. 1, no. 2, hlm. 615–629, 2019.

[5] D. Utomo, A. Fauzi, dan A. Sanjaya, “Implementation of Machine Learning using the Multiple Linear Regression Method for Boarding House (Kost) Rental Price Prediction Around Universitas BSI Jatiwaringin Campus,” *Journal of Artificial Intelligence and Engineering Applications*, vol. 6, no. 1, hlm. 440–445, 2026, doi: 10.59934/jaiea.v6i1.2720.

[6] Dealmus dan C. Cahyaningtyas, “Penerapan Metode Multiple Linear Regression pada Sistem Prediksi Harga Sewa Kost Berbasis Web di Bengkayang,” *Jurnal Komputer Teknologi Informasi Sistem Komputer (JUKTISI)*, vol. 5, no. 2, hlm. 1829–1840, 2026, doi: 10.62712/juktisi.v5i2.1476.

[7] R. M. Samhadi, B. M. Basuki, dan Sugiono, “Implementasi Metode Multiple Linear Regression pada Machine Learning untuk Prediksi Harga Kost di Kota Malang,” *Jurnal Teknik Elektro (JTE)*, Universitas Islam Malang.

[8] Jerry, Y. Christian, dan Herman, “Rental Price Prediction of Boarding Houses in Batam City Using Linear Regression and Random Forest Algorithms,” *Journal of Applied Informatics and Computing*, vol. 7, no. 2, hlm. 263–270, 2023, doi: 10.30871/jaic.v7i2.6732.

[9] Syawaludin dan A. B. S. W. A., “Perbandingan Model Ensemble Learning dalam Memprediksi Harga Sewa Indekos di Jakarta,” *Jurnal Informatika dan Teknik Elektro Terapan*, vol. 13, no. 3S1, 2025, doi: 10.23960/jitet.v13i3S1.7737.

[10] B. Wisnuadhi dan I. Setiawan, “Rekomendasi Fitur yang Mempengaruhi Harga Sewa Menggunakan Pendekatan Machine Learning,” *Jurnal Teknologi Informasi dan Ilmu Komputer (JTIIK)*, vol. 8, no. 4, 2021, doi: 10.25126/jtiik.2021843305.

[11] I. P. K. Paradipta, P. M. Prihatini, dan N. N. H. Puspita, “Pengembangan Model Prediksi Harga Kos di Wilayah Jimbaran Menggunakan Metode Decision Tree Regression,” *METHOMIKA: Jurnal Manajemen Informatika & Komputerisasi Akuntansi*, vol. 10, no. 2, hlm. 597–606, 2026, doi: 10.46880/jmika.Vol10No2.pp597-606.

[12] F. Pedregosa *et al.*, “Scikit-learn: Machine Learning in Python,” *Journal of Machine Learning Research*, vol. 12, hlm. 2825–2830, 2011.
