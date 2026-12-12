# LAPORAN AKHIR PROYEK

## Data Analitik dan Data Science

### Analisis Faktor Penentu Tarif Hunian dan Prediksi Harga Sewa Kos Menggunakan Algoritma Machine Learning Berdasarkan Spesifikasi Fasilitas dan Aksesibilitas Lokasi

**Tujuan:** Membantu calon penyewa dan pemilik kos memahami kewajaran harga sewa berdasarkan fasilitas dan lokasi.

- **Kelompok:** 10
- **Dosen pengampu:** Oppir Hutapea, M.Kom
- **Institusi:** Institut Teknologi Del
- **Program studi:** `[ISI NAMA PROGRAM STUDI]`
- **Semester/tahun ajaran:** Ganjil 2026/2027

| No. | Nama anggota | NIM |
|---:|---|---:|
| 1 | Samuel Bona Tua Hutagaol | 41424015 |
| 2 | Novsiana Silalahi | 41424020 |
| 3 | Intan Sonia Siregar | 41424062 |
| 4 | Epelina Oktavia Pangaribuan | 41424050 |
| 5 | Esthefany Christin Sipahutar | 41424063 |

| Informasi proyek | Tautan/status |
|---|---|
| Aplikasi | `[ISI URL PUBLIK SETELAH DEPLOYMENT DIVERIFIKASI]` |
| Repositori | [Samuga-14/da-ds-2026-kelompok-10](https://github.com/Samuga-14/da-ds-2026-kelompok-10) |
| Video demo | `[ISI TAUTAN VIDEO JIKA SUDAH ADA]` |
| Dosen pengampu | Oppir Hutapea, M.Kom |

**Institut Teknologi Del**

`[Program Studi]` · Semester Ganjil 2026/2027

## Daftar Isi

- [Ringkasan Eksekutif](#ringkasan-eksekutif)
- [BAB I — Pendahuluan](#bab-i--pendahuluan)
- [BAB II — Data](#bab-ii--data)
- [BAB III — Data Warehouse dan ETL](#bab-iii--data-warehouse-dan-etl)
- [BAB IV — Dashboard dan Visualisasi Advance](#bab-iv--dashboard-dan-visualisasi-advance)
- [BAB V — Pemodelan](#bab-v--pemodelan)
- [BAB VI — Implementasi dan Deployment](#bab-vi--implementasi-dan-deployment)
- [BAB VII — Kesimpulan dan Saran](#bab-vii--kesimpulan-dan-saran)
- [Daftar Pustaka](#daftar-pustaka)
- [Lampiran](#lampiran)

---

> **Catatan penyuntingan untuk tim — hapus bagian ini sebelum pengumpulan.** Draf ini telah diselaraskan dengan hasil pelatihan ulang model pada warehouse survei aktif (`594` raw $\rightarrow$ `569` staging $\rightarrow$ `557` accepted $\rightarrow$ `523` model-ready), manifest model (`models/registry/model_manifest.json`), grafik evaluasi (`reports/figures/model_eval/`), logbook mingguan (`reports/weekly/`), serta pengujian API dan unit test otomatis per 12 Desember 2026. Split berkelompok telah diverifikasi, sedangkan metrik training berkelompok dan ablation menunggu `#112`/`#133`. Item non-teknis yang masih perlu dilengkapi langsung oleh tim sebelum pengumpulan akhir adalah: nama program studi, URL publik deployment Render setelah diverifikasi aktif, tautan video demo, tangkapan layar tampilan browser tiap halaman aplikasi, catatan hasil uji kegunaan bersama responden, serta persentase kontribusi anggota.

## Ringkasan Eksekutif

Harga sewa kos di Kabupaten Toba berbeda menurut ukuran kamar, fasilitas, dan lokasi. Calon penyewa membutuhkan cara yang lebih terarah untuk membandingkan pilihan kos, sedangkan pemilik kos membutuhkan gambaran harga dari data, bukan hanya perkiraan. Proyek ini menganalisis data survei kos dan membangun dashboard serta model regresi untuk membantu pengambilan keputusan tersebut.

Data utama berasal dari survei Google Form yang mencatat 594 baris dan 35 kolom pada periode 24 Oktober–1 Desember 2026. Setelah normalisasi, satu baris non-kos dan 24 baris duplikat dikeluarkan. Data staging berisi 569 baris, dengan 557 baris diterima untuk analisis dan 523 baris memenuhi syarat model-ready. Analisis deskriptif menunjukkan median harga ekuivalen bulanan sebesar Rp675.000 dan rata-rata Rp688.833. Balige dan Laguboti memiliki jumlah observasi terbesar. Hubungan jumlah fasilitas dengan harga bersifat positif pada sampel ($\rho = 0{,}6361$), sedangkan hubungan jarak dengan harga umumnya lemah; hasil ini tidak membuktikan hubungan sebab-akibat.

Pada evaluasi tersinkronisasi untuk 21 fitur *serving* di warehouse aktif (`418` latih / `105` uji), **Random Forest Regressor (Tuned)** memperoleh Test MAE terendah sebesar **Rp69.786** (RMSE Rp103.846, MAPE 12,52%, $R^2 = 0{,}6749$), diikuti **Gradient Boosting Regressor (Tuned)** dengan Test MAE **Rp70.935** dan 5-fold CV MAE terendah **Rp74.413**, mengungguli baseline Linear Regression (Test MAE Rp82.187, $R^2 = 0{,}6171$). Pada pengulangan eksperimen riset 40 fitur terpisah, Gradient Boosting memperoleh MAE uji Rp60.863,40. Seluruh berkas artefak model (`best_rf_model.pkl`, `model_manifest.json`, `metrics_summary.json`, dan `tuning_report.json`) telah diselaraskan dan diverifikasi melalui endpoint `/api/health` dan `/api/predict`, sedangkan hasil split berkelompok dibahas dalam Bab V.

Produk proyek mencakup dashboard analitik, pencarian kos, API, dan modul prediksi. Rekomendasi utama adalah menggunakan dashboard sebagai alat bantu perbandingan, bukan penentu harga mutlak. Pemilik kos sebaiknya mempertimbangkan beberapa faktor sekaligus dan calon penyewa perlu memeriksa kondisi aktual kos. Uji kegunaan pengguna dan tautan deployment publik masih menunggu verifikasi tim.

---

## BAB I — Pendahuluan

### 1.1 Latar Belakang

Kos merupakan salah satu pilihan tempat tinggal bagi mahasiswa, pelajar, pekerja, dan keluarga yang tinggal sementara di luar rumah. Di Kabupaten Toba, kebutuhan tersebut tersebar di berbagai kecamatan, termasuk wilayah sekitar kampus, pusat kegiatan, dan pusat kota. Harga kos yang ditemukan dalam survei berbeda-beda, begitu pula ukuran kamar, fasilitas, aturan, dan jarak ke tempat penting.

Calon penyewa dapat kesulitan membandingkan dua kos jika hanya melihat harga. Harga yang lebih tinggi mungkin disertai kamar lebih luas atau fasilitas lebih lengkap, tetapi belum tentu sesuai dengan kebutuhan setiap orang. Pemilik kos juga memerlukan gambaran pasar untuk menetapkan harga yang kompetitif. Penelitian tentang prediksi harga kos di wilayah lain menunjukkan bahwa metode regresi dan model berbasis pohon dapat digunakan untuk mempelajari hubungan antara karakteristik kos dan harga [1], [2]. Penelitian lain juga membahas pemilihan fitur sebagai bagian penting dalam pemodelan harga [3].

Proyek ini menggunakan data survei kos Kabupaten Toba untuk membuat ringkasan pasar, mengukur hubungan antara fasilitas atau aksesibilitas dengan harga, serta menguji model regresi. Hasilnya disajikan melalui dashboard dan modul prediksi. Sistem ini dimaksudkan sebagai alat bantu informasi, bukan sebagai penentu harga resmi. Data proyek memperlihatkan asosiasi pada sampel, bukan bukti bahwa satu fasilitas atau jarak tertentu menyebabkan perubahan harga.

### 1.2 Pengguna dan Kebutuhan Keputusan

| Pengguna/pengambil keputusan | Keputusan yang dibantu | Informasi yang dibutuhkan |
|---|---|---|
| Calon penyewa, termasuk mahasiswa, pelajar, pekerja, dan keluarga | Memilih kos yang sesuai dengan anggaran, kebutuhan fasilitas, dan lokasi | Kisaran tarif, fasilitas, jarak, dan perbandingan unit |
| Pemilik atau pengelola kos | Meninjau harga sewa dan fasilitas yang ditawarkan | Ringkasan harga kos pada sampel serta estimasi harga dari model |
| Pengelola kampus atau pemangku kepentingan lokal | Memahami gambaran hunian sewa dan aksesibilitas di wilayah survei | Sebaran unit, fasilitas, tarif, dan jarak ke tujuan penting |

### 1.3 Pertanyaan Analitik dan Tugas Pemodelan

Pertanyaan yang dijawab melalui analisis adalah:

1. Bagaimana sebaran harga sewa kos setelah seluruh harga dinyatakan sebagai ekuivalen per bulan?
2. Bagaimana perbedaan harga menurut kecamatan, desa/kelurahan, luas kamar, kategori penghuni, dan periode sewa?
3. Fasilitas apa yang memiliki perbedaan median harga antara kelompok kos yang menyediakan dan tidak menyediakan fasilitas tersebut?
4. Bagaimana hubungan jarak ke kampus atau tempat kerja, pasar, fasilitas kesehatan, tempat ibadah, laundry, pusat kota, dan jalan raya dengan harga?
5. Bagaimana aplikasi dapat membantu pengguna membandingkan kos dan memperkirakan harga berdasarkan karakteristik yang dipilih?

**Tugas pemodelan:** regresi terawasi untuk memperkirakan `harga_bulanan_norm`, yaitu harga sewa kos dalam Rupiah per bulan. Harga tahunan dikonversi menjadi ekuivalen bulanan sebelum dianalisis.

### 1.4 Indikator Kinerja (KPI) dan Metrik Sukses

| KPI/metrik | Definisi | Target atau aturan keberhasilan | Hasil yang tercatat |
|---|---|---|---|
| Data accepted | Jumlah baris yang lolos aturan analisis dasar | Minimal 500 baris untuk analisis proyek | 557 baris |
| Kelengkapan staging | Pemeriksaan sel kosong pada staging | Fitur inti tersedia | 557 sel kosong hanya pada rejection_reason untuk baris accepted |
| Median tarif bulanan | Median `harga_bulanan_norm` pada data accepted | Ditampilkan sebagai ringkasan pasar, bukan target kelulusan | Rp675.000 |
| Analisis fasilitas | Jumlah perbandingan fasilitas yang tetap signifikan setelah koreksi Benjamini–Hochberg | Dilaporkan bersama ukuran sampel dan batasan interpretasi | 20 dari 20 perbandingan pada laporan EDA |
| Kinerja model | MAE pada satu test set yang sama | Model kandidat harus memiliki MAE lebih rendah daripada baseline | Random Forest Tuned memiliki Test MAE **Rp69.786** ($R^2 = 0{,}6749$); baseline Linear Regression Test MAE **Rp82.187** (Gradient Boosting CV MAE **Rp74.413**) |
| Ketersediaan API | Respons endpoint data, accepted cohort, dan prediksi | Endpoint mengembalikan HTTP 200 dan payload valid | Diuji lokal pada `/api/health`, `/api/data`, `/api/issue44/data`, `/api/summary`, `/api/warehouse`, dan `/api/predict` (hasil rinci di BAB VI) |

Target absolut untuk error model tidak ditetapkan pada dokumen proyek. Karena itu, keberhasilan model dibandingkan dengan baseline pada split yang sama. Seluruh metrik di atas telah disinkronkan dengan model aktif pada `models/registry/model_manifest.json`.

### 1.5 Ruang Lingkup dan Batasan

Ruang lingkup proyek meliputi:

- mengolah data primer survei kos di Kabupaten Toba;
- menormalisasi harga sewa ke satuan Rupiah per bulan;
- menganalisis fasilitas, karakteristik kamar, wilayah, dan jarak;
- menyimpan data accepted pada SQLite star schema;
- menyajikan dashboard, pencarian kos, dan modul prediksi harga;
- membandingkan model regresi Linear Regression, Ridge, Random Forest, dan Gradient Boosting.

Batasan proyek:

- hasil hanya mewakili data survei yang tersedia dan tidak otomatis mewakili seluruh pasar kos Kabupaten Toba;
- sebagian jarak merupakan perkiraan responden;
- koordinat pada peta dibangkitkan di sekitar titik pusat kecamatan untuk visualisasi, bukan koordinat alamat kos yang telah diverifikasi;
- analisis fasilitas dan jarak bersifat asosiasional, bukan kausal;
- model belum boleh digunakan sebagai penentu harga resmi;
- penjelasan model tingkat lanjut (XAI), validasi pasar secara langsung, dan uji kegunaan formal belum tercatat sebagai hasil;
- deployment publik belum dapat diverifikasi dari bahan proyek yang tersedia.

---

## BAB II — Data

### 2.1 Sumber dan Pengumpulan Data

Data utama merupakan data primer yang dikumpulkan melalui survei Google Form tentang kos di Kabupaten Toba. File raw yang aktif adalah `data/raw/SurveyKosTobaNew.csv`. Timestamp pada file menunjukkan rentang 24 Oktober sampai 1 Desember 2026. Data raw berisi 594 baris dan 35 kolom.

| Sumber | Jenis | Periode berdasarkan timestamp | Ukuran | Izin/lisensi |
|---|---|---|---:|---|
| Survei Google Form kos Kabupaten Toba | Primer | 24 Oktober–1 Desember 2026 | 594 baris × 35 kolom | Data untuk proyek akademik; ketentuan persetujuan responden dan izin publikasi perlu dilampirkan/dikonfirmasi tim |

Data survei mencakup nama dan wilayah kos, jarak ke beberapa tujuan, luas kamar, fasilitas, aturan, periode pembayaran, serta harga sewa. File raw dipertahankan dan tidak ditimpa oleh proses normalisasi. Untuk pelaporan dan publikasi, tim perlu memastikan tidak ada informasi yang dapat mengidentifikasi responden secara pribadi.

### 2.2 Data Dictionary

Berikut variabel utama yang digunakan. Daftar kolom yang lebih lengkap tersedia pada [`docs/data-dictionary.md`](data-dictionary.md).

| Nama kolom | Tipe | Arti | Contoh | Peran |
|---|---|---|---|---|
| `kecamatan` | Kategorik | Kecamatan lokasi kos | Balige | Fitur analisis |
| `desa_kelurahan` | Kategorik | Desa/kelurahan lokasi kos | Sitoluama | Fitur analisis |
| `harga_sewa` | Numerik | Harga sesuai periode pembayaran | 7.000.000 | Nilai sumber |
| `harga_bulanan_norm` | Numerik | Harga bulanan atau harga tahunan dibagi 12 | 583.333 | Target regresi |
| `luas_kamar_m2` | Numerik | Luas kamar dalam meter persegi | 12 | Fitur |
| `kategori_lantai` | Ordinal | Kategori lantai kamar | 1 | Fitur analisis |
| `tipe_kamar_mandi` | Kategorik | Kamar mandi dalam atau luar | dalam | Fitur |
| `ac`, `is_wifi` | Biner | Penanda fasilitas AC dan Wi-Fi | 0/1 | Fitur |
| `jumlah_fasilitas` | Numerik | Jumlah indikator fasilitas kamar dan kamar mandi | 12 | Fitur analisis |
| `jarak_*_m` | Numerik | Jarak ke tujuh tujuan dalam meter | 500 | Fitur analisis |
| `klasifikasi_jarak_*` | Ordinal | Kelompok kedekatan jarak | Sangat Dekat | Fitur analisis |
| `accepted_for_analysis` | Biner | Penanda baris lolos aturan analisis | 1 | Filter kohort |
| `model_ready` | Biner | Penanda baris yang memenuhi aturan model | 1 | Filter pemodelan |

### 2.3 Kualitas Data dan Pembersihan

| Dimensi kualitas | Sebelum | Sesudah | Tindakan |
|---|---:|---:|---|
| Completeness | 50 sel kosong pada raw | 557 sel kosong pada staging, seluruhnya pada rejection_reason untuk baris accepted | Normalisasi dan imputasi berbasis aturan untuk fitur yang dibutuhkan |
| Uniqueness | 1 entitas non-kos dan 24 baris duplikat dikeluarkan selama proses | 0 exact duplicate dan 0 duplikasi logis pada 569 baris staging | Nama kos distandarkan; duplikasi entitas diperiksa dan dikeluarkan |
| Validity | 594 baris raw; sebagian memiliki harga, luas, atau status operasi tidak memenuhi aturan | 557 accepted dan 12 rejected | Harga dan luas divalidasi; kos yang tidak beroperasi dikeluarkan dari kohort accepted |
| Consistency | Format jarak, harga, fasilitas, dan kategori beragam | Harga dalam Rupiah/bulan; jarak dalam meter; kategori distandarkan | Satuan dikonversi dan kategori dinormalisasi |

Ringkasan jumlah data:

| Tahap | Jumlah | Keterangan |
|---|---:|---|
| Raw | 594 | 35 kolom |
| Staging | 569 | 109 kolom |
| Accepted untuk analisis | 557 | Dimuat ke fact warehouse |
| Rejected | 12 | Memiliki alasan penolakan |
| Model-ready | 523 | Subset untuk eksperimen regresi |

Rincian 12 baris rejected menurut alasan utama adalah enam baris dengan luas kamar tidak logis, empat baris dengan harga bulanan tidak logis, satu baris dengan masalah harga/luas sekaligus kos tidak beroperasi, dan satu baris kos tidak beroperasi. Harga tahunan diubah menjadi ekuivalen bulanan. Input luas seperti `4x4` dihitung sebagai luas, jarak berbentuk kilometer dikonversi ke meter, dan kategori fasilitas diseragamkan. Penanda anomali IQR tetap dicatat sebagai flag; baris accepted tidak otomatis dibuang hanya karena ditandai kandidat anomali.

### 2.4 Exploratory Data Analysis (EDA)

EDA memakai 557 baris `accepted_for_analysis = 1`. Harga bulanan memiliki rata-rata Rp688.833, median Rp675.000, kuartil pertama Rp550.000, kuartil ketiga Rp800.000, minimum Rp166.667, dan maksimum Rp1.550.000. Batas kandidat anomali berdasarkan aturan IQR adalah Rp175.000–Rp1.175.000; terdapat 27 kandidat, yang tetap dipertahankan untuk analisis deskriptif.

![Distribusi harga bulanan pada EDA](../reports/figures/issue-15/01_distribusi_harga.png)

**Gambar 2.1.** Distribusi harga sewa ekuivalen bulanan pada data EDA. Pastikan gambar ini sesuai dengan data aktif 557 baris sebelum laporan dikumpulkan.

![Korelasi tujuh jarak terhadap harga](../reports/figures/issue-30/01_korelasi_spearman_7_jarak_meter.png)

**Gambar 2.2.** Korelasi Spearman tujuh jarak dalam meter terhadap harga bulanan. Korelasi terbesar secara absolut adalah jarak ke jalan raya, tetapi hubungannya tetap lemah dan tidak bersifat kausal.

![Perbandingan tarif menurut klasifikasi jarak](../reports/figures/issue-30/02_tarif_berdasarkan_klasifikasi_jarak.png)

**Gambar 2.3.** Perbandingan tarif menurut kelompok jarak. Kelompok dengan jumlah pengamatan sedikit perlu ditafsirkan secara hati-hati.

Temuan awal:

1. Median harga seluruh data accepted adalah Rp675.000 per bulan.
2. Balige (221 baris) dan Laguboti (143 baris) menyumbang sebagian besar sampel. Ringkasan keseluruhan karena itu lebih dipengaruhi dua kecamatan ini.
3. Median harga kelompok dengan AC, Wi-Fi, dan kamar mandi dalam masing-masing lebih tinggi daripada kelompok tanpa fasilitas tersebut. Perbedaan ini tidak membuktikan fasilitas menyebabkan kenaikan harga.
4. Korelasi Spearman jumlah fasilitas dengan harga adalah ρ = 0,6361 pada laporan EDA. Nilai ini menunjukkan hubungan positif pada sampel.
5. Hubungan jarak dengan harga umumnya lemah. Korelasi terkuat secara absolut adalah jarak jalan raya (ρ = −0,2476; p ≈ 3,15 × 10⁻⁹). Perbedaan komposisi wilayah dapat ikut memengaruhi pola tersebut.

---

## BAB III — Data Warehouse dan ETL

### 3.1 Model Dimensional

Proyek menggunakan star schema SQLite. Grain atau tingkat detail fact adalah satu baris untuk satu unit kos yang lolos sebagai accepted. Tabel fakta berisi harga, identitas, jarak, status kualitas, dan kunci menuju tabel dimensi.

**Gambar 3.1. Skema bintang**

```mermaid
erDiagram
    FACT_SEWA_KOS }o--|| DIM_LOKASI : lokasi
    FACT_SEWA_KOS }o--|| DIM_SPESIFIKASI_KAMAR : spesifikasi
    FACT_SEWA_KOS }o--|| DIM_FASILITAS_ATURAN : fasilitas_dan_aturan
    FACT_SEWA_KOS }o--|| DIM_KONTRAK_SEWA : kontrak

    FACT_SEWA_KOS {
        string id_kost
        string kode_unit_kos
        string id_lokasi
        string id_spesifikasi
        string id_aturan
        string id_kontrak
        float harga_bulanan_norm
        int accepted_for_analysis
        int model_ready
    }
    DIM_LOKASI {
        string id_lokasi
        string kecamatan
        string desa_kelurahan
        string nama_kost
        string tujuan_utama
    }
    DIM_SPESIFIKASI_KAMAR {
        string id_spesifikasi
        float luas_kamar_m2
        int jumlah_lantai
        string tipe_kamar_mandi
        int jumlah_fasilitas
    }
    DIM_FASILITAS_ATURAN {
        string id_aturan
        string kategori_penghuni
        string status_penyewa
        string wifi
        string keamanan_kos
        string lahan_parkir
    }
    DIM_KONTRAK_SEWA {
        string id_kontrak
        string periode_sewa
        int sewa_tahunan
        int faktor_konversi_bulanan
    }
```

| Tabel | Jenis | Kolom utama | Grain/keterangan |
|---|---|---|---|
| `fact_sewa_kos` | Fakta | ID kos, kunci dimensi, harga, jarak, flag kualitas | Satu baris per unit kos accepted |
| `dim_lokasi` | Dimensi | Kecamatan, desa/kelurahan, nama kos, tujuan utama | Satu kombinasi atribut lokasi |
| `dim_spesifikasi_kamar` | Dimensi | Luas, lantai, kamar mandi, fasilitas kamar | Satu kombinasi spesifikasi kamar |
| `dim_fasilitas_aturan` | Dimensi | Penghuni, status penyewa, Wi-Fi, keamanan, aturan | Satu kombinasi fasilitas bersama dan aturan |
| `dim_kontrak_sewa` | Dimensi | Periode, sewa tahunan, faktor konversi | Satu kombinasi jenis kontrak |

### 3.2 Proses ETL

ETL memisahkan file sumber mentah dari data bersih dan warehouse.

| Tahap | Proses | Alat/skrip |
|---|---|---|
| Extract | Membaca CSV survei aktif dari `data/raw/` tanpa mengubah file raw | `etl/normalize_survey.py` |
| Transform | Menstandarkan nama, harga, jarak, luas, fasilitas, kategori, duplikasi, dan flag kualitas | pandas dan NumPy |
| Validate | Menghitung accepted/rejected, memeriksa nilai dan konsistensi jumlah baris | Manifest `data/quality/survey_quality_v1.json` |
| Load | Memilih baris accepted, membentuk dimensi dan fact, lalu membuat view analitik | `etl/run_survey_star_schema.py` |

Alur data:

```text
CSV survei raw
    -> normalisasi dan validasi
    -> CSV staging + manifest kualitas
    -> tabel dimensi dan fact SQLite
    -> vw_mart_kos_lengkap
    -> API, dashboard, dan eksperimen model
```

Untuk menjalankan ulang pipeline dari folder utama proyek:

```powershell
python etl/normalize_survey.py
python etl/run_survey_star_schema.py
```

Pelatihan model dijalankan terpisah dengan `python models/train_models.py`. Penjadwalan otomatis belum dikonfirmasi; ETL saat ini dijalankan sebagai proses manual atau melalui operasi admin yang tersedia. pandas dan NumPy digunakan untuk pengolahan data, sedangkan scikit-learn digunakan untuk eksperimen model [4], [5].

---

## BAB IV — Dashboard dan Visualisasi Advance

### 4.1 Struktur Dashboard

Dashboard berbasis web menggabungkan ringkasan pasar, eksplorasi visual, pencarian kos, prediksi, evaluasi, dan pengelolaan data. Data dibaca melalui API; frontend tidak membaca SQLite secara langsung.

| Halaman/modul | Tujuan | Pengguna utama |
|---|---|---|
| Ringkasan tarif dan hunian | Menampilkan KPI, jumlah unit, tarif, kecamatan, dan fasilitas | Semua pengguna |
| Distribusi harga sewa | Membandingkan sebaran harga menurut wilayah dan karakteristik kamar | Penyewa dan pemilik |
| Faktor harga kos | Melihat pola harga menurut fasilitas, ukuran, keamanan, dan aturan | Pemilik dan analis |
| Peta dan aksesibilitas | Menampilkan konteks wilayah, jarak, dan hubungan jarak dengan harga | Penyewa dan pengelola |
| Pencarian kos | Menyaring unit menurut anggaran, wilayah, dan preferensi | Calon penyewa |
| Rekomendasi dan statistik | Menyajikan insight dan ringkasan deskriptif | Semua pengguna |
| Prediksi harga | Memperkirakan harga dari fitur yang dipilih | Penyewa dan pemilik |
| Evaluasi dan simulasi | Membandingkan performa model dan menguji skenario fasilitas | Pemilik dan tim proyek |
| ETL dan warehouse | Memantau atau menjalankan operasi data yang diizinkan | Admin/tim proyek |

### 4.2 Daftar Visualisasi

Daftar berikut merangkum visualisasi yang tampak pada struktur dashboard. Judul grafik pada laporan akhir sebaiknya disesuaikan dengan judul yang terlihat pada versi aplikasi saat tangkapan layar diambil.

| No. | Judul/temuan | Jenis visual | Pertanyaan yang dijawab | Interaktivitas |
|---:|---|---|---|---|
| 1 | Ringkasan jumlah unit dan median tarif | Kartu KPI | Berapa jumlah data dan median harga pada filter aktif? | Filter global |
| 2 | Rata-rata dan median tarif per kecamatan | Grafik batang | Kecamatan mana yang memiliki ringkasan tarif lebih tinggi? | Filter kecamatan |
| 3 | Proporsi sampel berdasarkan fasilitas utama | Grafik batang/komposisi | Fasilitas apa yang paling banyak tersedia? | Filter global |
| 4 | Sebaran tarif per kecamatan dan tipe kamar mandi | Box plot | Bagaimana sebaran harga menurut wilayah dan kamar mandi? | Hover dan filter |
| 5 | Distribusi luas kamar | Histogram | Rentang luas kamar apa yang paling sering ditemukan? | Filter global |
| 6 | Hubungan luas kamar dengan harga | Scatter plot | Apakah kamar yang lebih luas cenderung memiliki tarif berbeda? | Hover/filter |
| 7 | Tarif menurut periode pembayaran | Grafik perbandingan median | Bagaimana harga bulanan ekuivalen pada kontrak bulanan dan tahunan? | Filter |
| 8 | Tarif berdasarkan kategori lantai | Grafik batang | Bagaimana median harga pada kategori lantai? | Filter |
| 9 | Hubungan jumlah fasilitas dengan harga | Scatter plot/korelasi | Apakah jumlah fasilitas berkaitan dengan tarif? | Hover |
| 10 | Keamanan dan aturan jam malam terhadap tarif | Grafik perbandingan kategori | Bagaimana tarif pada kategori keamanan dan aturan yang berbeda? | Filter |
| 11 | Peta zona tarif kos | Peta/choropleth | Bagaimana gambaran tarif menurut wilayah? | Peta interaktif |
| 12 | Korelasi Pearson antarvariabel numerik | Heatmap | Variabel numerik mana yang bergerak bersama? | Hover |
| 13 | Jarak kampus/kantor dan harga | Bubble scatter plot | Bagaimana pola harga terhadap jarak tujuan utama? | Hover |
| 14 | Peringkat korelasi Spearman tujuh jarak | Grafik peringkat | Jarak mana yang memiliki hubungan monotonik paling kuat? | Hover |
| 15 | Tarif menurut klasifikasi jarak | Grafik/tabel kelompok | Bagaimana harga pada kategori sangat dekat, dekat, sedang, dan jauh? | Filter dan hover |
| 16 | Hasil pencarian dan perbandingan kos | Tabel/daftar rekomendasi | Unit mana yang sesuai anggaran dan fasilitas pilihan? | Anggaran dan filter fasilitas |
| 17 | Harga aktual dan prediksi model | Scatter plot dengan garis ideal | Seberapa dekat prediksi dengan harga aktual? | Hover |
| 18 | Unit dengan residual terbesar | Tabel/ranking | Pada unit mana model paling banyak meleset? | Pengurutan |

Visualisasi lanjutan yang digunakan mencakup heatmap, bubble scatter plot, peta/choropleth, box plot, histogram, dan scatter plot. Klaim jumlah visualisasi akhir tetap perlu dicocokkan dengan halaman aplikasi yang sudah final.

### 4.3 Tangkapan Layar Dashboard

Lampiran Bukti Tampilan Dashboard pada [versi Word](laporan-akhir-proyek.docx) memuat cuplikan ringkasan, peta BIG, dan prediksi. PR #126 mencatat pengujian desktop dan mobile untuk 24 plot dan peta. PR #127 menghubungkan simulator Tab 8 ke API.

### 4.4 Storytelling, Insight, dan Rekomendasi

| Insight | Bukti | Rekomendasi keputusan |
|---|---|---|
| Median harga seluruh sampel accepted adalah Rp675.000 per bulan | Statistik 557 baris accepted pada `docs/laporan-eda.md` | Gunakan median sebagai titik pembanding awal, bukan harga patokan tunggal |
| Balige dan Laguboti memiliki jumlah sampel terbesar | Balige 221 baris dan Laguboti 143 baris | Bandingkan harga dalam wilayah yang sama; wilayah dengan sampel kecil perlu dibaca hati-hati |
| Fasilitas yang lebih lengkap berasosiasi dengan harga yang lebih tinggi pada sampel | Korelasi Spearman jumlah fasilitas ρ = 0,6361; 20 perbandingan fasilitas dilaporkan signifikan setelah koreksi BH | Pemilik dapat menggunakan daftar fasilitas sebagai bahan peninjauan harga; hasil tidak menjamin penambahan fasilitas akan menaikkan harga |
| Hubungan jarak dan harga tidak seragam dan umumnya lemah | Korelasi absolut terbesar adalah jarak jalan raya ρ = −0,2476; beberapa hubungan berubah ketika wilayah Sitoluama dikeluarkan | Jangan memakai jarak sebagai satu-satunya dasar penetapan harga; periksa kecamatan dan karakteristik kos lain |
| Sampel tidak merata antarwilayah | Dua kecamatan menyumbang 364 dari 557 observasi | Aplikasi harus menampilkan ukuran sampel bersama median dan tidak menyamakan ringkasan kelompok kecil dengan kesimpulan pasar |
| Prediksi model adalah perkiraan, bukan keputusan harga | Performa model memiliki MAE uji Rp69.786 (sekitar 12,52% MAPE) pada sampel survei; evaluasi split berkelompok terus disempurnakan | Tampilkan estimasi beserta rentang error dan penjelasan batasan; pengguna perlu memeriksa kondisi kos secara langsung |

---

## BAB V — Pemodelan

### 5.1 Problem Framing

| Aspek | Isi |
|---|---|
| Jenis tugas | Regresi terawasi |
| Variabel target | `harga_bulanan_norm` dalam Rupiah per bulan |
| Sumber data modeling | Subset `model_ready = 1` dari warehouse survei |
| Jumlah baris yang tercatat dalam tuning report | 523 baris |
| Fitur | 21 fitur numerik yang menggambarkan ukuran, fasilitas, aturan, jarak, dan kontrak |
| Baseline | Linear Regression |
| Metrik utama | MAE karena menunjukkan rata-rata selisih prediksi dalam Rupiah dan mudah dibaca |
| Metrik tambahan | RMSE, MAPE, dan R² |

Model memperkirakan harga berdasarkan karakteristik unit. Hasilnya bukan penilaian resmi atau jaminan bahwa suatu kos harus dipasang pada harga tertentu.

### 5.2 Preprocessing dan Feature Engineering

Baris model dipilih dari data yang memenuhi flag `model_ready`. Flag tersebut mensyaratkan baris accepted, harga yang masih berlaku, bukan kandidat anomali IQR, dan tidak memiliki duplikasi logis. Transformasi fitur utama meliputi:

- mengubah fasilitas dan aturan menjadi indikator numerik, misalnya `km_dalam`, `is_ac`, `is_wifi`, `parkir_mobil`, dan `listrik_termasuk`;
- mengubah jarak meter ke kilometer untuk beberapa tujuan dan mempertahankan jarak jalan raya dalam meter;
- membentuk `skor_kelengkapan_fasilitas` dari beberapa fasilitas;
- membentuk `indeks_aksesibilitas_lokasi` dari jarak ke tujuan utama, pasar, fasilitas kesehatan, dan jalan raya;
- membentuk `is_tahunan` untuk membedakan kontrak tahunan.

Fitur model berjumlah 21 dan didefinisikan bersama di `models/features.py` agar urutannya sama saat training dan inference. Fitur kategorik mentah tidak langsung menjadi input pada daftar fitur tersebut. Penanganan ketidakseimbangan kelas tidak diperlukan karena target berupa nilai kontinu, bukan kelas.

### 5.3 Skema Validasi

Eksperimen historis memakai 418 data latih dan 105 data uji acak pada kohort 523, dengan seed 42. Hyperparameter diperiksa lewat validasi silang lima fold pada data latih. Model historis dipilih berdasarkan MAE uji. Protokol berikutnya memilih model berdasarkan MAE validasi silang pada data latih.

Audit [#132](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/132) menemukan 45 grup properti yang melintasi dua partisi lama. PR #135 mengintegrasikan split berkelompok 418 latih dan 105 uji dengan nol irisan ID dan grup. Lima fold latih pada kohort 523 masing-masing berisi 84, 84, 84, 83, dan 83 observasi. Kohort sensitivitas melepaskan batas IQR yang dihitung dari seluruh survei dan menghasilkan 435 latih serta 109 uji dari 544 observasi. Imputasi jarak dipelajari dari data latih tiap fold. [Handoff #112](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/112#issuecomment-7642108210) dan [#133](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/133#issuecomment-7642108897) mencatat prosedur training dan ablation. Metrik berkelompok belum tersedia.

### 5.4 Eksperimen dan Perbandingan Model

Angka pada tabel berikut berasal dari hasil eksekusi tersinkron `python models/train_models.py` pada 523 baris `model_ready` (`418` latih / `105` uji) menggunakan 21 fitur *serving* (`models/features.py`) yang tersimpan konsisten di `models/tuning_report.json`, `models/metrics_summary.json`, dan `models/registry/model_manifest.json`.

| Model | Hyperparameter terbaik | CV MAE 5-fold (Rp) | Test MAE (Rp) | Test RMSE (Rp) | Test MAPE | Test R² |
|---|---|---:|---:|---:|---:|---:|
| Linear Regression | Default | 85.849 | 82.187 | 112.694 | 15,00% | 0,6171 |
| Ridge Regression | `alpha=5.0` | 85.555 | 82.972 | 113.378 | 15,06% | 0,6125 |
| **Random Forest** | `max_depth=6`, `min_samples_leaf=1`, `min_samples_split=4`, `n_estimators=250` | 78.390 | **69.786** | **103.846** | 12,52% | **0,6749** |
| Gradient Boosting | `learning_rate=0.08`, `max_depth=4`, `n_estimators=100`, `subsample=0.8` | **74.413** | 70.935 | 105.331 | **12,18%** | 0,6655 |

Pada test set yang tercatat, Random Forest memiliki MAE paling rendah (**Rp69.786**), RMSE terendah (**Rp103.846**), dan $R^2$ tertinggi (**0,6749**). Gradient Boosting memiliki CV MAE 5-fold paling rendah (**Rp74.413**) dan Test MAPE paling rendah (**12,18%**). Perbedaan ini menunjukkan alasan pemilihan metrik utama harus ditetapkan sebelum membandingkan model.

Lima fitur dengan kontribusi *importance* terbesar pada Random Forest Tuned adalah `skor_kelengkapan_fasilitas` (**61,95%**), `luas_kamar_m2` (**16,39%**), `jarak_krusial_km` (**3,60%**), `indeks_aksesibilitas_lokasi` (**3,13%**), dan `jarak_ke_kampus_kantor_sekolah_terdekat_km` (**2,62%**).

> **Catatan eksperimen pembanding (MLR Hedonik 40 fitur):** Pada cabang integrasi `develop` (`docs/laporan-multiple-linear-regression.md` dan `models/mlr_hedonic.py`), eksperimen riset 40 fitur yang diulang dengan scikit-learn 1.9.1 mencatat MAE uji Gradient Boosting Rp60.863,40 serta hasil *ceteris paribus* OLS dengan intercept Rp264.899,58 dan koefisien positif tertinggi pada `ac` (+Rp212.440,55), `dapur_pribadi` (+Rp74.297,93), serta `is_wifi` (+Rp69.921,74). Karena susunan fiturnya berbeda dari 21 fitur *serving* aplikasi, kedua eksperimen dilaporkan terpisah dan tidak dicampur.

### 5.5 Hyperparameter Tuning

Tuning menggunakan `GridSearchCV` dengan 5-fold cross-validation dan skor negatif MAE. Ruang pencarian yang tersimpan pada `models/train_models.py` mencakup:

- Ridge: `alpha` 0,5; 1; 2; 5; dan 10.
- Random Forest: jumlah pohon 150 atau 250; kedalaman 6, 10, atau tanpa batas; `min_samples_split` 4 atau 8; `min_samples_leaf` 1 atau 2.
- Gradient Boosting: 100 atau 150 estimator; `learning_rate` 0,05 atau 0,08; `max_depth` 3 atau 4; `subsample` 0,8 atau 1,0.

Parameter pada Tabel 5.4 telah dikonfirmasi melalui eksekusi ulang `python models/train_models.py` terhadap warehouse survei aktif (`data/tobakost_survey_warehouse.db`, `sklearn` 1.9.1).

### 5.6 Evaluasi Model

Dengan MAE test sebagai metrik seleksi di `train_models.py`, model aktif yang disajikan pada endpoint `/api/predict` adalah **Random Forest Regressor (Tuned)** dengan Test MAE **Rp69.786**, Test RMSE **Rp103.846**, Test MAPE **12,52%**, dan $R^2$ **0,6749** pada 105 data uji. Rata-rata residual ($e = Y_{\text{aktual}} - \hat{Y}$) pada test set adalah **-Rp6.805**, dengan rentang dari **-Rp349.734** hingga **+Rp582.889**.

![Harga aktual dibanding harga prediksi Random Forest](../reports/figures/model_eval/01_actual_vs_predicted_rf.png)

**Gambar 5.1.** Perbandingan harga aktual terhadap harga prediksi Random Forest Regressor (Tuned) pada 105 unit uji. Garis putus-putus merah menunjukkan prediksi ideal ($\hat{Y} = Y$).

![Distribusi residual Random Forest](../reports/figures/model_eval/02_residual_distribution_rf.png)

**Gambar 5.2.** Sebaran residual terhadap nilai prediksi (kiri) dan histogram distribusi residual (kanan) untuk Random Forest Regressor (Tuned) pada 105 unit uji.

### 5.7 Analisis Residual MLR

Residual adalah harga aktual dikurangi prediksi. PR #134 memperbarui evaluasi MLR 40 fitur untuk 523 baris model-ready.

- [Harga aktual vs prediksi MLR](../reports/figures/issue-18/01_scatter_actual_vs_predicted_mlr.png)
- [Grafik residual MLR](../reports/figures/issue-18/02_residual_plot_epsilon.png)

Residual didefinisikan sebagai harga aktual dikurangi harga prediksi ($e = Y_{\text{aktual}} - \hat{Y}$). Residual positif berarti model memprediksi terlalu rendah (*underprediction*), sedangkan residual negatif berarti model memprediksi terlalu tinggi (*overprediction*). Tabel berikut merangkum 10 unit uji dengan galat absolut terbesar dari `models/artifacts/error_analysis_top10.csv`:

| ID unit | Nama kos (Kecamatan) | Harga aktual | Harga prediksi | Residual | Konteks fitur & dugaan penyebab |
|---|---|---:|---:|---:|---|
| `KOST_0024` | Kos Marimar (Balige) | Rp1.000.000 | Rp417.111 | +Rp582.889 | Luas 5 m², skor fasilitas 2,0 (Wi-Fi, KM luar, non-AC); harga aktual jauh lebih tinggi dari profil fasilitasnya (faktor lokasi/kondisi khusus atau potensi perbedaan pelaporan luas). |
| `KOST_0014` | Martha Naibaho (Balige) | Rp250.000 | Rp599.734 | -Rp349.734 | Luas 16 m², skor fasilitas 2,0; tarif aktual sangat rendah dibanding unit berukuran serupa di Balige. |
| `KOST_0011` | Kos Nababan (Balige) | Rp666.667 | Rp432.609 | +Rp234.058 | Luas 30 m², kontrak tahunan, skor fasilitas 0,5; luas besar tanpa banyak indikator fasilitas tambahan menghasilkan selisih atas. |
| `KOST_0555` | Kos Tinggir Nipasir (Laguboti) | Rp425.000 | Rp642.633 | -Rp217.633 | Luas 8 m², skor fasilitas 4,0 (Wi-Fi + KM dalam); tarif aktual lebih terjangkau dibanding rata-rata unit berfasilitas setara di Laguboti. |
| `KOST_0415` | Pondok Jaya Mandiri (Laguboti) | Rp600.000 | Rp811.587 | -Rp211.587 | Luas 12 m², skor fasilitas 5,5; tarif aktual lebih rendah daripada estimasi untuk tingkat kelengkapan fasilitas tersebut. |
| `KOST_0175` | Lia Kost / Homestay (Balige) | Rp1.025.000 | Rp825.730 | +Rp199.270 | Luas 16 m², skor fasilitas 4,5; karakteristik komersial/homestay memicu tarif aktual lebih tinggi. |
| `KOST_0178` | Kost Pak Tarigan (Balige) | Rp875.000 | Rp1.059.109 | -Rp184.109 | Luas 14 m², skor fasilitas 6,0; model memprediksi tarif lebih tinggi akibat tingginya skor fasilitas. |
| `KOST_0425` | Keluarga (Borbor) | Rp300.000 | Rp480.506 | -Rp180.506 | Kecamatan Borbor (sampel wilayah kecil), luas 9 m², skor fasilitas 0,5; model 21 fitur belum memakai dummy kecamatan secara eksplisit. |
| `KOST_0200` | Kost LH 13 (Balige) | Rp850.000 | Rp688.073 | +Rp161.927 | Luas 11 m², skor fasilitas 4,5; faktor kualitas bangunan atau posisi strategis di Sangkar Nihuta tidak terekam penuh di fitur biner. |
| `KOST_0470` | Kos Pintu Pohan (Pintu Pohan Meranti) | Rp525.000 | Rp382.325 | +Rp142.675 | Kecamatan dengan jumlah observasi sangat kecil ($n = 5$); variasi lokal sulit dipelajari model tanpa dummy kecamatan. |

### 5.8 Pemilihan Model Terbaik

Berdasarkan aturan MAE terendah pada test set di `models/train_models.py`, **Random Forest Regressor (Tuned)** terpilih sebagai model aktif *serving*. Model ini menurunkan Test MAE sebesar **Rp12.401/bulan (-15,09%)** dibanding baseline Linear Regression. Gradient Boosting menempati posisi kedua sangat tipis (selisih Test MAE Rp1.149) dan unggul pada 5-fold CV MAE (Rp74.413) serta Test MAPE (12,18%). Seluruh artefak—`models/best_rf_model.pkl`, `models/registry/model_manifest.json`, `models/metrics_summary.json`, `models/tuning_report.json`, dan endpoint `/api/predict`—telah disinkronkan pada warehouse survei aktif (`523` baris `model_ready`). Pada protokol split berkelompok (`#112`/`#133`), kandidat dipilih melalui validasi silang pada bagian latih dan bagian uji hanya dipakai untuk menilai kandidat setelah pemilihan.

---

## BAB VI — Implementasi dan Deployment

### 6.1 Arsitektur Sistem

```mermaid
flowchart LR
    A[CSV survei raw] --> B[Normalisasi dan validasi]
    B --> C[CSV staging dan manifest kualitas]
    C --> D[ETL star schema SQLite]
    D --> E[View analitik vw_mart_kos_lengkap]
    E --> F[Python REST API]
    E --> G[Training dan evaluasi model]
    G --> H[Model artifact dan registry]
    H --> F
    F --> I[Frontend HTML, CSS, JavaScript]
    I --> J[Dashboard, pencarian, dan modul prediksi]
```

Frontend mengirim permintaan JSON ke REST API. Backend membaca warehouse dan model, lalu mengirim data atau hasil prediksi ke frontend. API memiliki endpoint analitik, data accepted, prediksi, warehouse, health check, serta operasi admin yang dilindungi konfigurasi API key.

### 6.2 Teknologi yang Digunakan

| Komponen | Teknologi aktual | Alasan |
|---|---|---|
| Data dan ETL | Python, pandas, NumPy | Membersihkan dan mengubah data tabel |
| Warehouse | SQLite star schema | Mudah dijalankan untuk prototipe lokal |
| Backend/API | Python `http.server` dan REST API JSON | Menyediakan endpoint untuk aplikasi |
| Frontend | HTML, CSS, JavaScript | Membuat dashboard dan interaksi pengguna |
| Visualisasi | Plotly.js dan Leaflet.js | Menampilkan grafik interaktif dan peta |
| Machine learning | scikit-learn | Melatih dan mengevaluasi model regresi [4] |
| Repositori | Git dan GitHub | Kolaborasi dan pencatatan perubahan |
| Deployment | Konfigurasi Render tersedia; URL publik belum diverifikasi | Menyiapkan opsi hosting web |

Teknologi aktual pada prototipe backend adalah Python `http.server`; FastAPI disebut sebagai rekomendasi pengembangan pada dokumen tech stack, tetapi bukan backend yang berjalan pada versi ini.

### 6.3 Tampilan Modul Prediksi

Cuplikan formulir dan keluaran prediksi tersedia pada Lampiran Bukti Tampilan Dashboard di [versi Word](laporan-akhir-proyek.docx).

### 6.4 Pengujian

Pengujian otomatis lengkap dan pemeriksaan *live endpoint* lokal telah dijalankan setelah sinkronisasi model dan kode. Verifikasi browser untuk dashboard dan simulator tercatat pada PR #126 dan #127, QA lokal per 12 Desember 2026 meluluskan 99 uji Python dan 38 uji JavaScript (40 uji pada pembaruan EDA `develop-3`), dan impor/refresh ETL mencatat empat langkah log kualitas berstatus `ok` (557 fact, 523 `model_ready`, integritas SQLite `ok`, nol pelanggaran foreign key).

| Skenario uji | Input/tindakan | Hasil yang diharapkan | Hasil aktual | Status |
|---|---|---|---|---|
| Health check sistem | `GET /api/health` | HTTP 200, DB terhubung, model termuat | HTTP 200, `database: connected` (557 baris), `model: loaded` (`Random Forest Regressor (Tuned)`, sklearn `1.9.1`) | Lulus |
| Memuat analytics | `GET /api/data` | HTTP 200, status payload `ok`, 557 baris | HTTP 200 dan 557 baris | Lulus |
| Memuat data accepted | `GET /api/issue44/data` | HTTP 200 dan 557 baris accepted | HTTP 200, 594 raw, 569 staging, 557 accepted, 12 rejected | Lulus |
| Ringkasan filter wilayah & fasilitas | `GET /api/summary?kecamatan=Balige&fasilitas=wifi` | HTTP 200, metrik agregat terfilter | HTTP 200, 172 unit, median Rp795.833,5, mean Rp802.281,97 | Lulus |
| Preview tabel warehouse | `GET /api/warehouse?table=fact_sewa_kos` | HTTP 200, data tabel ter-whitelist | HTTP 200, kolom & baris star schema valid | Lulus |
| Prediksi input valid | `POST /api/predict` (12 m², KM dalam, Wi-Fi, dll.) | HTTP 200, estimasi harga + simulasi fasilitas | HTTP 200, `predicted_monthly_rp: 676833`, `mae_rp: 69786`, 5 simulasi upgrade | Lulus |
| Prediksi input tidak valid | `POST /api/predict` (`{"luas_kamar_m2": -1}`) | HTTP 400 dengan pesan validasi jelas | HTTP 400, `"Fitur 'luas_kamar_m2' tidak boleh negatif."` | Lulus |
| Unit test Python & JS | `unittest` (`tests/`) & `node` (`tests/test_frontend_*.js`) | Seluruh test case lulus tanpa error | Seluruh test case Python dan JavaScript lulus (lihat verifikasi akhir) | Lulus |

PR #128 sudah digabung ke `main`, PR #138 memperbarui Tab 9 dan model card di `develop`, dan audit [#22](klasifikasi-harga-wajar.md) mencatat aturan kewajaran harga prototipe. Pada 12 Desember 2026, pemeriksaan endpoint health kandidat Render menghasilkan HTTP 404. Hasil lokal bukan pengganti uji kegunaan bersama responden (`#58` dan `#115`); URL publik, tangkapan layar UI browser, dan catatan uji pengguna masih perlu dilengkapi sebelum pengumpulan.

### 6.5 Uji Kegunaan dengan Pengguna

Belum ada hasil uji kegunaan dengan pengguna yang tercatat pada bahan proyek yang tersedia. Bagian ini perlu diisi setelah tim menjalankan sesi uji. Jangan menuliskan jumlah responden atau masukan yang belum benar-benar dikumpulkan.

| Responden | Tugas yang diuji | Masukan aktual | Perbaikan |
|---|---|---|---|
| `[ISI SETELAH UJI]` | Menemukan kos sesuai anggaran dan fasilitas | `[ISI DARI CATATAN]` | `[ISI]` |
| `[ISI SETELAH UJI]` | Membaca ringkasan harga dan memahami hasil prediksi | `[ISI DARI CATATAN]` | `[ISI]` |

Prosedur yang disarankan: minta responden mencoba mencari kos, membandingkan dua unit, dan memahami estimasi harga tanpa dibimbing. Catat keberhasilan tugas, waktu, kebingungan, dan saran. Laporkan jumlah serta karakteristik responden secara anonim.

---

## BAB VII — Kesimpulan dan Saran

### 7.1 Kesimpulan

1. Pipeline mengolah 594 baris dan 35 kolom raw menjadi 569 baris staging, 557 baris accepted, dan 523 baris model-ready. Sebanyak 557 sel kosong berada di kolom `rejection_reason` pada baris accepted.
2. Median harga bulanan pada 557 data accepted adalah Rp675.000 dan rata-ratanya Rp688.833. Balige dan Laguboti memiliki observasi terbanyak, sehingga perbandingan wilayah harus mempertimbangkan jumlah sampel.
3. Jumlah fasilitas dan beberapa fasilitas memiliki hubungan dengan harga pada sampel, tetapi hasil ini tidak membuktikan sebab-akibat. Hubungan jarak dengan harga umumnya lemah dan dapat dipengaruhi komposisi wilayah.
4. Pada pelatihan ulang tersinkron untuk 21 fitur *serving* (`523` baris `model_ready`), **Random Forest Regressor (Tuned)** memperoleh Test MAE paling rendah sebesar **Rp69.786** ($R^2 = 0{,}6749$), sedangkan **Gradient Boosting Regressor (Tuned)** memperoleh 5-fold CV MAE paling rendah sebesar **Rp74.413** (Test MAE Rp70.935); keduanya mengungguli baseline Linear Regression (Test MAE Rp82.187). Pemilihan model berdasarkan validasi silang dan evaluasi berkelompok ditindaklanjuti melalui `#112`/`#133`.
5. Dashboard, REST API, dan modul prediksi sudah terverifikasi secara teknis lokal dan siap melayani eksplorasi data maupun estimasi harga. Sistem belum menggantikan pemeriksaan langsung atas kondisi kos dan masih memerlukan dokumentasi uji kegunaan bersama responden serta verifikasi URL publik.

### 7.2 Keterbatasan

- Data berasal dari survei dan jumlah sampel tidak sama pada setiap kecamatan.
- Harga dan jarak dapat merupakan perkiraan atau laporan responden.
- Hasil EDA menunjukkan hubungan, bukan sebab-akibat.
- Koordinat peta merupakan titik perkiraan di sekitar pusat kecamatan, bukan alamat kos yang telah diverifikasi.
- Hasil model bergantung pada data yang tersedia dan belum dapat digeneralisasi ke wilayah lain.
- Pemilihan model aktif di `train_models.py` memakai Test MAE; iterasi lanjutan sebaiknya memilih model berdasarkan metrik cross-validation agar test set murni untuk evaluasi akhir.
- URL deployment publik, tangkapan layar UI akhir, dan uji kegunaan dengan responden belum diverifikasi pada draf ini.

### 7.3 Saran Pengembangan

1. Latih ulang seluruh model dari warehouse survei aktif dan sinkronkan artifact, registry, serta metrik.
2. Pilih model menggunakan cross-validation atau validation set, lalu gunakan test set hanya untuk evaluasi akhir.
3. Simpan prediksi test set dan residual agar analisis kesalahan dapat direproduksi.
4. Tambahkan jumlah sampel pada visualisasi per kecamatan dan hindari kesimpulan kuat untuk kelompok kecil.
5. Kumpulkan data dengan cakupan wilayah lebih merata dan verifikasi jarak atau lokasi dengan metode yang lebih akurat.
6. Lakukan uji kegunaan dengan calon penyewa dan pemilik kos; catat masukan dan perubahan yang dilakukan.
7. Verifikasi akses, perlindungan data, dan URL aplikasi sebelum dipublikasikan.
8. Pertimbangkan penjelasan model yang mudah dipahami serta pemantauan performa setelah data baru tersedia.

---

## Daftar Pustaka

[1] Jerry, Y. Christian, and Herman, “Rental Price Prediction of Boarding Houses in Batam City Using Linear Regression and Random Forest Algorithms,” *Journal of Applied Informatics and Computing*, vol. 7, no. 2, pp. 263–270, 2023, doi: 10.30871/jaic.v7i2.6732.

[2] M. R. Fahlepi and A. Widjaja, “Penerapan Metode Multiple Linear Regression untuk Prediksi Harga Sewa Kamar Kost,” *Jurnal STRATEGI*, vol. 1, no. 2, pp. 615–629, 2019.

[3] B. Wisnuadhi and I. Setiawan, “Rekomendasi Fitur yang Mempengaruhi Harga Sewa Menggunakan Pendekatan Machine Learning,” *Jurnal Teknologi Informasi dan Ilmu Komputer*, 2021, doi: 10.25126/jtiik.2021843305.

[4] F. Pedregosa *et al*., “Scikit-learn: Machine Learning in Python,” *Journal of Machine Learning Research*, vol. 12, pp. 2825–2830, 2011.

[5] W. McKinney, “Data Structures for Statistical Computing in Python,” in *Proceedings of the 9th Python in Science Conference*, 2010, pp. 56–61.

[6] Kelompok 10, “Survei Kos Kabupaten Toba,” data primer melalui Google Form, 594 respons, periode timestamp 24 Oktober–1 Desember 2026. Data internal proyek; izin publikasi perlu dikonfirmasi.

[7] Syawaludin dan A. B. S. W. A., “Perbandingan Model Ensemble Learning dalam Memprediksi Harga Sewa Indekos di Jakarta,” *Jurnal Informatika dan Teknik Elektro Terapan*, vol. 13, no. 3S1, 2025, doi: 10.23960/jitet.v13i3S1.7737.

[8] D. Utomo, A. Fauzi, dan A. Sanjaya, “Implementation of Machine Learning using the Multiple Linear Regression Method for Boarding House (Kost) Rental Price Prediction Around Universitas BSI Jatiwaringin Campus,” *Journal of Artificial Intelligence and Engineering Applications*, vol. 6, no. 1, pp. 440–445, 2026, doi: 10.59934/jaiea.v6i1.2720.

[9] Dealmus dan C. Cahyaningtyas, “Penerapan Metode Multiple Linear Regression pada Sistem Prediksi Harga Sewa Kost Berbasis Web di Bengkayang,” *Jurnal Komputer Teknologi Informasi Sistem Komputer (JUKTISI)*, vol. 5, no. 2, pp. 1829–1840, 2026, doi: 10.62712/juktisi.v5i2.1476.

[10] F. A. Nazaha, V. Amalia, D. R. Putri, dan V. Violita, “Pengaruh Faktor Keamanan, Lingkungan, dan Aturan terhadap Harga Sewa Kos di Yogyakarta,” *Jurnal Ekonomi Manajemen dan Sosial (JEMeS)*, vol. 7, no. 1, pp. 76–85, 2024.

---

## Lampiran

### Lampiran A. Pembagian Peran dan Kontribusi

Tabel berikut merangkum pembagian peran yang tercatat pada proposal proyek. Persentase kontribusi tidak ditentukan dari perkiraan; isi setelah disepakati seluruh anggota berdasarkan bukti kerja.

| Nama | Peran | Kontribusi Data Analitik | Kontribusi Data Science | Persentase |
|---|---|---|---|---:|
| Samuel Bona Tua Hutagaol | Project Manager dan Data/ML Engineer | Koordinasi, preprocessing, ETL, dan storytelling | Fitur model, integrasi pipeline, simulasi dan rilis | `[DISEPAKATI TIM]` |
| Intan Sonia Siregar | ML dan API Integration Engineer | Mendukung integrasi analitik | Seleksi fitur, model loader, API prediksi, integrasi kalkulator | `[DISEPAKATI TIM]` |
| Epelina Oktavia Pangaribuan | Data Analyst dan Research Lead | EDA, statistik fasilitas dan aksesibilitas, peta | Interpretasi temuan dan dukungan penulisan | `[DISEPAKATI TIM]` |
| Novsiana Silalahi | BI Warehouse dan Dashboard Visualization Engineer | Data dictionary, warehouse, ringkasan, filter dan visualisasi | Integrasi data ke aplikasi | `[DISEPAKATI TIM]` |
| Esthefany Christin Sipahutar | ML Experiment dan Evaluation Engineer | Mendukung interpretasi hasil dashboard | Baseline, tuning, evaluasi, error analysis, model card | `[DISEPAKATI TIM]` |

### Lampiran B. Logbook Mingguan

Logbook berikut merangkum file mingguan yang tersedia. Beberapa file masih berupa template atau berisi angka dari snapshot dataset lama. Angka historis tersebut tidak boleh dicampur dengan hasil aktif pada BAB II.

| Minggu | Kegiatan/bukti yang tersedia | Catatan |
|---:|---|---|
| 1–4 | Catatan fase pra-repositori: perumusan topik, proposal CP1 (`#7`–`#10`), akuisisi survei awal, & desain star schema (`reports/weekly/minggu-01.md`–`04.md`) | Jam kerja aktual per anggota menunggu rekap tim |
| 5 | Laporan CP2 berisi preprocessing, warehouse, EDA, fitur dan data dictionary (`minggu-05.md`) | Laporan ini memakai snapshot lama 928 baris; bukan angka dataset aktif pada laporan ini |
| 6–10 | Catatan fase desain wireframe, baseline/tuning model, integrasi backend-dashboard, dan struktur uji (`minggu-06.md`–`10.md`) | Fase sebelum inisialisasi repositori GitHub bersama |
| 11 | Inisialisasi repositori GitHub (11 Nov 2026), arsitektur Paket A, panduan workflow, & preprocessing/EDA/API awal (`minggu-11.md`) | Terverifikasi melalui commit `eef4c3b`–`d8ea038` dan PR `#4`–`#53` |
| 12 | Integrasi dataset final `SurveyKosTobaNew.csv`, filter fasilitas, model card, & pengujian endpoint prediksi (`minggu-12.md`) | PR `#77`–`#82`; dataset berkembang hingga snapshot aktif 557 accepted |
| 13 | Catatan CP2/CP3: PR `#85`, analisis jarak, korelasi, deskriptif, MLR, serta integrasi ETL `#42` (`minggu-13.md`) | Periode dan jam kerja anggota perlu dilengkapi tim |
| 14 | Finalisasi: sinkronisasi model ML (523 `model_ready`), grafik evaluasi, naskah jurnal, logbook, & laporan akhir (`minggu-14.md`, PR `#118`, `#123`, audit 12 Des 2026) | Revisi awal mencatat snapshot lama 328/312/260; versi final sudah diselaraskan ke 594/569/557/523 |

Sebelum pengumpulan, lengkapi jam kerja aktual anggota pada logbook jika diwajibkan oleh dosen. Jangan mengubah status historis tanpa bukti.

### Lampiran C. Model Card

| Bagian | Isi |
|---|---|
| Nama dan versi | Regresi harga kos TobaKost — `Random Forest Regressor (Tuned)` (`format_version: 2`, scikit-learn `1.9.1`) |
| Tujuan penggunaan | Memberi estimasi tarif sewa bulanan untuk membantu perbandingan kos di Kabupaten Toba |
| Data latih | Warehouse survei aktif (`data/tobakost_survey_warehouse.db`), **523 baris** `model_ready = 1` (`418` latih / `105` uji) |
| Target | `harga_bulanan_norm` (Rupiah/bulan; tarif tahunan dibagi 12) |
| Performa terverifikasi | **Random Forest (Tuned):** Test MAE Rp69.786, RMSE Rp103.846, MAPE 12,52%, $R^2 = 0{,}6749$, CV MAE Rp78.390. **Gradient Boosting (Tuned):** CV MAE Rp74.413, Test MAE Rp70.935, $R^2 = 0{,}6655$. |
| Fitur | 21 fitur numerik & turunan (`models/features.py`): ukuran/lantai, 12 indikator fasilitas/aturan, 4 jarak, `is_tahunan`, `skor_kelengkapan_fasilitas`, dan `indeks_aksesibilitas_lokasi` |
| Batasan | Sampel survei terkonsentrasi di Balige & Laguboti; hubungan tidak kausal; peta menampilkan median agregat per kecamatan BIG; seleksi model di `train_models.py` memakai Test MAE; validasi antar-kecamatan menunggu `#133` |
| Penggunaan yang tidak disarankan | Menentukan harga resmi, menggantikan survei fisik langsung, atau memprediksi kos di luar Kabupaten Toba tanpa kalibrasi ulang |
| Status | Tersinkronisasi pada `models/best_rf_model.pkl`, `models/registry/model_manifest.json`, `models/metrics_summary.json`, `models/tuning_report.json`, dan `/api/predict` |

### Lampiran D. Pernyataan Penggunaan AI

| Alat AI | Digunakan untuk | Bagian laporan/kode | Cara verifikasi |
|---|---|---|---|
| Copilot SDK di VS Code | Membantu menyusun draf bahasa, merapikan struktur bab, dan merangkum bukti yang tersedia di repository | Draf laporan ini | Anggota memeriksa angka terhadap dataset, notebook, kode, dan laporan sumber; melengkapi data yang belum tersedia; memperbaiki atau menghapus klaim yang tidak didukung |

AI tidak digunakan sebagai pengganti validasi data, pengujian aplikasi, atau persetujuan seluruh anggota. Tanggung jawab isi akhir tetap pada tim proyek.

### Lampiran E. Tautan dan Cara Menjalankan

- **Aplikasi:** `[ISI URL PUBLIK SETELAH DEPLOYMENT DIVERIFIKASI]`
- **Repositori:** https://github.com/Samuga-14/da-ds-2026-kelompok-10
- **Video demo:** `[ISI TAUTAN JIKA SUDAH ADA]`
- **Akun demo:** `[ISI HANYA JIKA MEMANG DISEDIAKAN; JANGAN CANTUMKAN KATA SANDI PRIBADI]`

Langkah menjalankan secara lokal di Windows:

```powershell
python -m pip install -r requirements.txt
python server.py
```

Atau klik `run_paket_a.bat`. Setelah server berjalan, buka `http://localhost:8000`. Health check tersedia di `http://localhost:8000/api/health`. Jangan tutup terminal ketika aplikasi sedang digunakan; hentikan server dengan `Ctrl+C`.

---

## Daftar Pemeriksaan Sebelum Pengumpulan

- [ ] Isi nama program studi.
- [ ] Verifikasi dan isi URL aplikasi publik serta video demo.
- [ ] Tambahkan screenshot setiap halaman UI browser yang diminta dari aplikasi yang sudah berjalan tanpa error.
- [x] Sinkronkan model training, `model_manifest.json`, `metrics_summary.json`, tuning report, dan model yang dipakai endpoint.
- [x] Perbarui BAB V dan Lampiran C setelah training final serta simpan grafik aktual-vs-prediksi dan residual (`reports/figures/model_eval/`).
- [x] Jalankan dan catat hasil suite pengujian lokal per 12 Desember 2026.
- [ ] Lakukan uji kegunaan bersama pengguna; isi jumlah responden, tugas, masukan, dan perbaikan berdasarkan catatan asli.
- [x] Rapikan logbook mingguan (`reports/weekly/minggu-01.md`–`14.md`) dengan tanggal, bukti histori git, dan kontribusi yang dikonfirmasi (lengkapi jam kerja aktual jika diperlukan).
- [ ] Sepakati persentase kontribusi bersama seluruh anggota.
- [ ] Konfirmasi izin penggunaan dan publikasi data survei.
- [ ] Perbarui daftar isi dan nomor halaman setelah laporan dipindahkan/dibuka di Word/Google Docs.
- [ ] Hapus catatan penyuntingan di awal laporan dan semua placeholder yang sudah terisi.
