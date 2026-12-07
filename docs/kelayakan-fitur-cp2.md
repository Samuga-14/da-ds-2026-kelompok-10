# Laporan Kelayakan Fitur dan Target CP2 TobaKost

## 1. Pendahuluan

Laporan ini bertujuan untuk mengevaluasi kelayakan fitur dan variabel target yang digunakan dalam pengembangan model Machine Learning untuk memprediksi harga sewa kos di Kabupaten Toba.

Evaluasi dilakukan berdasarkan relevansi fitur terhadap harga kos, ketersediaan data, serta kesiapan data untuk proses pelatihan model.

## 2. Ringkasan Dataset

Dataset berasal dari hasil survei kos yang diproses melalui tahapan preprocessing dan disimpan dalam SQLite Star Schema Data Warehouse.

| Keterangan | Jumlah |
|---|---:|
| Data survei mentah | 594 |
| Data warehouse yang diterima untuk analisis | 581 |
| Data berstatus model_ready | 509 |
| Data training | 407 |
| Data testing | 102 |

Pembagian data menggunakan `data/split_ids.csv` dengan random state 42.

## 3. Variabel Target

Variabel target yang digunakan adalah:

`harga_bulanan_norm`

Variabel ini merepresentasikan harga sewa kos yang telah dinormalisasi menjadi satuan Rupiah per bulan. Harga sewa tahunan dikonversi menjadi harga ekuivalen bulanan dengan membagi harga tahunan dengan 12.

Target dipilih karena menjadi nilai yang ingin diprediksi oleh model berdasarkan karakteristik kamar, fasilitas, dan lokasi kos.

## 4. Evaluasi Kelayakan Fitur

Model menggunakan 21 fitur prediktor yang dikelompokkan menjadi empat kategori.

### 4.1 Fitur Spesifikasi Kamar

| No. | Fitur | Kelayakan | Alasan |
|---|---|---|---|
| 1 | `luas_kamar_m2` | Layak | Menggambarkan ukuran kamar yang dapat berkaitan dengan harga sewa. |
| 2 | `jumlah_lantai` | Layak | Memberikan informasi mengenai karakteristik bangunan kos. |

### 4.2 Fitur Fasilitas dan Aturan

| No. | Fitur | Kelayakan | Alasan |
|---|---|---|---|
| 3 | `km_dalam` | Layak | Menunjukkan ketersediaan kamar mandi dalam. |
| 4 | `is_ac` | Layak | Menunjukkan ketersediaan fasilitas AC. |
| 5 | `is_wifi` | Layak | Menunjukkan ketersediaan Wi-Fi. |
| 6 | `ada_tv` | Layak | Menunjukkan ketersediaan televisi. |
| 7 | `ada_meja_belajar` | Layak | Menunjukkan ketersediaan meja belajar. |
| 8 | `parkir_mobil` | Layak | Menunjukkan ketersediaan parkir mobil. |
| 9 | `dapur_pribadi` | Layak | Menunjukkan ketersediaan dapur pribadi. |
| 10 | `dapur_bersama` | Layak | Menunjukkan ketersediaan dapur bersama. |
| 11 | `keamanan_penjaga` | Layak | Menunjukkan ketersediaan penjaga atau satpam. |
| 12 | `keamanan_cctv` | Layak | Menunjukkan penggunaan CCTV. |
| 13 | `bebas_24jam` | Layak | Menunjukkan aturan akses kos selama 24 jam. |
| 14 | `listrik_termasuk` | Layak | Menunjukkan apakah biaya listrik termasuk dalam harga sewa. |

### 4.3 Fitur Aksesibilitas Lokasi dan Kontrak

| No. | Fitur | Kelayakan | Alasan |
|---|---|---|---|
| 15 | `jarak_ke_kampus_kantor_sekolah_terdekat_km` | Layak | Menggambarkan jarak kos terhadap fasilitas pendidikan atau pekerjaan terdekat. |
| 16 | `jarak_ke_pasar_km` | Layak | Menggambarkan akses kos terhadap pasar. |
| 17 | `jarak_krusial_km` | Layak | Menggambarkan jarak terhadap fasilitas penting. |
| 18 | `jarak_ke_jalan_raya_m` | Layak | Menggambarkan aksesibilitas kos terhadap jalan raya. |
| 19 | `is_tahunan` | Layak | Membedakan karakteristik kontrak sewa tahunan dan non-tahunan. |

### 4.4 Fitur Hasil Rekayasa

| No. | Fitur | Kelayakan | Alasan |
|---|---|---|---|
| 20 | `skor_kelengkapan_fasilitas` | Layak | Merangkum kelengkapan fasilitas kos dalam bentuk numerik. |
| 21 | `indeks_aksesibilitas_lokasi` | Layak | Merangkum karakteristik aksesibilitas lokasi kos dalam bentuk numerik. |

Seluruh fitur tersebut digunakan sebagai input model setelah melalui proses transformasi dan pembentukan fitur.

## 5. Pengolahan Data Kategorik

Data kategorik nominal seperti kategori penghuni dan status penyewa tidak memiliki tingkatan atau urutan.

Apabila variabel tersebut akan digunakan sebagai fitur prediktor, diperlukan proses encoding, seperti One-Hot Encoding, agar dapat direpresentasikan dalam bentuk numerik tanpa memberikan urutan yang keliru.

Pada konfigurasi model saat ini, kedua variabel tersebut belum termasuk dalam daftar 21 fitur yang digunakan.

## 6. Evaluasi Kelayakan Target dan Fitur

Berdasarkan pemeriksaan awal, 21 fitur memiliki relevansi secara konseptual terhadap karakteristik kamar, fasilitas, aturan, dan lokasi kos.

Target `harga_bulanan_norm` juga sesuai dengan tujuan penelitian karena merepresentasikan harga sewa dalam satuan yang seragam, yaitu Rupiah per bulan.

Dataset sebanyak 509 baris `model_ready` digunakan untuk eksperimen model dengan pembagian 407 data training dan 102 data testing.

Kelayakan konseptual fitur belum otomatis membuktikan bahwa setiap fitur memiliki hubungan statistik yang kuat terhadap harga. Hubungan tersebut perlu dievaluasi lebih lanjut melalui EDA, analisis korelasi, serta perbandingan performa model.

## 7. Kesimpulan

Berdasarkan evaluasi awal, terdapat 21 fitur prediktor dan satu variabel target yang digunakan dalam model prediksi harga kos TobaKost.

Dataset final menyediakan 509 baris data yang memenuhi kriteria `model_ready`, dengan pembagian 407 data training dan 102 data testing.

Fitur-fitur yang dipilih dinilai layak secara konseptual untuk eksperimen regresi karena mewakili spesifikasi kamar, fasilitas, aturan, dan aksesibilitas lokasi kos.

Hasil evaluasi statistik dan performa model selanjutnya digunakan untuk memastikan kontribusi fitur terhadap kemampuan prediksi harga sewa kos.