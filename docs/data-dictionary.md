# Data Dictionary

Dataset utama: `data/raw/SurveyKosTobaNew.csv` (**594 baris, 35 kolom**)

File raw survey tidak diubah oleh pipeline. Output staging bersih dibuat oleh
`python etl/normalize_survey.py` di `data/staging/survey_clean_v1.csv` (**569 baris unik, 109 kolom**, **557 sel kosong**, semuanya pada `rejection_reason` untuk baris accepted, tanpa kolom `timestamp_survei`).
Laporan kualitas data 4 dimensi (*Completeness, Validity, Consistency, Uniqueness*) beserta
audit tindakan pembersihan logis tersedia di `data/quality/survey_quality_v1.json`.

## Variabel Utama

| Kolom staging | Definisi | Tipe / Skala | Satuan / Format | Catatan Preprocessing & Validasi Logis |
|---|---|---|---|---|
| `nama_kost` | Nama kos yang ditinggali responden | string | Title Case | Spasi ganda dirapikan; variasi ejaan dalam kecamatan yang sama (`Kost LH-13`/`Asrama LH 13`/`Kos LH 13`, `Kos Horatio`/`Horatio`, `Pranjos`/`Kost Pranjos`, dll.) disatukan ke modus kecamatan; entitas `Bukan kos...` dihapus; duplikat kos (`nama_kost + kecamatan + jumlah_lantai + luas_kamar_m2 + harga_bulanan_norm`) dihapus (`keep='first'`) |
| `kecamatan` | Kecamatan lokasi kos di Kabupaten Toba | nominal | Title Case | 16 kecamatan di Kabupaten Toba |
| `desa_kelurahan` | Desa atau kelurahan lokasi kos | nominal | Title Case | Sinonim & variasi ejaan disatukan (`Pintubosi` -> `Pintu Bosi`, `Balige 1` -> `Balige I`, dll.) |
| `kategori_penghuni` | Kategori penghuni kos (`Putra`, `Putri`, `Campur`) | nominal | Title Case | Diekspansi juga ke biner `0`/`1`: `penghuni_putra`, `penghuni_putri`, `penghuni_campur` |
| `status_penyewa` | Status penyewa (`Pekerja`, `Mahasiswa`, `Keluarga`, `Pelajar`) | nominal | Title Case | Variasi siswa disatukan ke `Pelajar`; nilai kosong diimputasi berbasis aturan `tujuan_utama` & modus lokasi; diekspansi ke `penyewa_mahasiswa`, `penyewa_pekerja`, `penyewa_pelajar`, `penyewa_keluarga` |
| `tujuan_utama` | Tujuan aktivitas utama terdekat (`Kampus IT Del`, `Kampus`, `Kantor`, `Sekolah`) | nominal | Teks | Diekstrak dari jawaban jarak kampus/sekolah/kantor & diimputasi berbasis `status_penyewa`/lokasi; diekspansi ke `tujuan_kampus_it_del`, `tujuan_kampus`, `tujuan_sekolah`, `tujuan_kantor` |
| `jarak_*_m` | Jarak menuju 7 fasilitas/lokasi dalam satuan meter | rasio | Meter (`m`) | Input `km` & angka tunggal `1`–`5` dikonversi ke meter (`1,5 km` -> `1500`); typo `300010` -> `3000`; nilai `0` m pada fasilitas publik eksternal diimputasi dengan median kecamatan |
| `klasifikasi_jarak_*` | Klasifikasi tingkat kedekatan jarak untuk 7 fasilitas/lokasi | ordinal | 4 Kelas | `Sangat Dekat (<= 500 m)`, `Dekat (501 - 1000 m)`, `Sedang (1001 - 3000 m)`, `Jauh (> 3000 m)` |
| `luas_kamar_m2` | Luas kamar kos | rasio | Meter persegi (`m²`) | Format perkalian (`4x4`, `3,5x5`, `4*3`) dihitung otomatis ($P \times L$); input panjang 1 sisi $1,5 \le s \le 4,0$ (`3`, `4 m`) dikonversi ke $s^2$; batas valid kamar kos: $4,0 \le \text{luas} \le 36,0\text{ m}^2$ |
| `jumlah_lantai` | Posisi lantai kamar (numerik) | ordinal | Lantai (`1`–`4`) | `bawah tanah` dipetakan ke `1`; lantai di atas `5` (mis. `9`) dipetakan ke `4` |
| `kategori_lantai` | Kategori posisi lantai kamar | ordinal | `1`, `2`, `3`, `4` | Nilai lantai `>= 4` (mis. `9`) diseragamkan menjadi angka `4` (bebas auto-format tanggal di Excel) |
| `jumlah_fasilitas` | Total item fasilitas kamar tidur & kamar mandi yang tersedia | rasio | Hitungan bulat (`0`–`19`) | Penjumlahan 19 indikator fasilitas kamar & kamar mandi yang bernilai `1` |
| `periode_sewa` | Periode pembayaran sewa (`per bulan` atau `per tahun`) | nominal | Lowercase | |
| `sewa_tahunan` | Penanda kontrak sewa tahunan (`1` = tahunan, `0` = bulanan) | biner | `0` / `1` | |
| `harga_sewa` | Nominal harga sewa sesuai periode pembayaran | rasio | Rupiah (`Rp`, bulat) | Titik pemisah ribuan (`750.000`) dihapus; penulisan singkat diskalakan ke nominal Rupiah penuh |
| `harga_bulanan_norm` | Harga sewa ekuivalen bulanan (Target Pemodelan $Y$) | rasio | Rupiah/bulan (`Rp`) | Harga tahunan dibagi 12 dan dibulatkan; batas valid logis: $\text{Rp}150.000 \le \text{harga} \le \text{Rp}5.000.000$ |
| `status_harga` | Status keberlakuan harga sewa saat ini | nominal | Teks | `Ya, masih berlaku`, `Tidak, harga sudah berubah`, atau `Kos sudah tidak beroperasi` |
| `biaya_tambahan_rp` | Total biaya tambahan di luar harga sewa | rasio | Rupiah (`Rp`) | Akhiran `rb`/`ribu` (`100rb`) -> `100000`; wajib `0` bila `ada_biaya_tambahan == 'Tidak'` |
| `tipe_kamar_mandi` | Tipe kamar mandi | nominal | `dalam` / `luar` | Dinormalisasi dari jawaban sumber; `km_dalam = 1` bila bernilai `dalam` |
| `kelengkapan_kamar_mandi` | Deskripsi fasilitas kamar mandi | teks | Teks hasil trim | Digunakan untuk menurunkan `kloset_duduk`, `kloset_jongkok`, `ada_shower`, `ada_water_heater`, `ada_bak_mandi`, dan `ada_gayung` |
| `fasilitas_kamar_detail` | Deskripsi fasilitas di dalam kamar | teks | Teks hasil trim | Label `Kamar Kosong` dihapus bila fasilitas aktual tersedia; digunakan untuk menurunkan indikator fasilitas kamar |
| `skema_listrik` | Skema biaya listrik yang dilaporkan | nominal | Teks | Nilai aktual: `Biaya Kos sudah termasuk Listrik` atau `Token Mandiri`; diturunkan ke `listrik_termasuk` |
| `aturan_jam_malam` | Aturan akses malam kos | nominal | Teks | Nilai aktual: `Bebas 24 Jam` atau `Ada Batas Jam Malam`; diturunkan ke `bebas_24_jam` |
| `wifi` | Status Wi-Fi yang dilaporkan | nominal | Lowercase | Nilai aktual: `ada` atau `tidak ada`; diturunkan ke `is_wifi` |
| `harga_masih_berlaku` | Penanda harga masih berlaku | biner | `0` / `1` | `1` bila `status_harga` diawali `Ya`; dipakai sebagai salah satu syarat `model_ready` |
| `kos_aktif` | Penanda kos masih beroperasi | biner | `0` / `1` | `0` bila `status_harga` memuat `tidak beroperasi`; dipakai pada aturan accepted |
| `biaya_sewa_sudah_mencakup` | Komponen biaya yang sudah termasuk sewa | teks | Teks hasil trim | Tidak memakai domain tertutup; nilai kosong dinormalisasi menjadi `Tidak Disebutkan`; nilai aktual dapat berupa satu atau gabungan komponen biaya serta marker seperti `Tidak`, `Semua`, atau `Keseluruhan` |
| `ada_biaya_tambahan` | Penanda adanya biaya tambahan | nominal | `Ada` / `Tidak` | `Ada` bila `biaya_tambahan_rp > 0`; selain itu `Tidak` |

### Nama Header Jarak yang Konkret

| Kolom staging | Definisi / Satuan |
|---|---|
| `jarak_kampus_sekolah_tempatkerja_m` | Jarak kampus/sekolah/tempat kerja terdekat dalam meter |
| `jarak_pasar_minimarket_m` | Jarak pasar/minimarket dalam meter |
| `jarak_fasilitas_kesehatan_m` | Jarak fasilitas kesehatan dalam meter |
| `jarak_tempat_ibadah_m` | Jarak tempat ibadah dalam meter |
| `jarak_laundry_m` | Jarak laundry dalam meter |
| `jarak_pusat_kota_m` | Jarak pusat kota dalam meter |
| `jarak_jalan_raya_m` | Jarak masuk dari jalan raya utama dalam meter |
| `klasifikasi_jarak_kampus_sekolah_tempatkerja` | Kelas kedekatan kampus/sekolah/tempat kerja |
| `klasifikasi_jarak_pasar_minimarket` | Kelas kedekatan pasar/minimarket |
| `klasifikasi_jarak_fasilitas_kesehatan` | Kelas kedekatan fasilitas kesehatan |
| `klasifikasi_jarak_tempat_ibadah` | Kelas kedekatan tempat ibadah |
| `klasifikasi_jarak_laundry` | Kelas kedekatan laundry |
| `klasifikasi_jarak_pusat_kota` | Kelas kedekatan pusat kota |
| `klasifikasi_jarak_jalan_raya` | Kelas kedekatan jalan raya |

## Variabel Fasilitas, Aturan, & Ekspansi Biner (`0` / `1`)

Seluruh variabel kategori yang dapat dipecah telah diekspansi menjadi kolom biner `0`/`1` untuk analisis matriks korelasi $N \times N$ (`#88`) dan pemodelan *Multiple Linear Regression* (`#29`), sementara kolom kategori aslinya tetap dipertahankan untuk kebutuhan filter Dashboard:

| Kelompok | Kolom Biner `0` / `1` | Sumber & Aturan Ekstraksi |
|---|---|---|
| Fasilitas Kamar | `ac`, `ada_dipan`, `ada_kasur`, `ada_lemari`, `ada_meja_belajar`, `ada_tv`, `ada_cermin`, `ada_kulkas_pribadi`, `ada_ventilasi`, `ada_gorden`, `ada_rak_sepatu`, `ada_gantungan_baju` | Ekstraksi `0`/`1` dari fasilitas di dalam kamar (label kontradiktif `Kamar Kosong` otomatis dihapus bila furnitur tersedia) |
| Kamar Mandi | `km_dalam`, `kloset_duduk`, `kloset_jongkok`, `ada_shower`, `ada_water_heater`, `ada_bak_mandi`, `ada_gayung` | `km_dalam = 1` jika kamar mandi dalam; dual pilihan `Toilet duduk, Toilet Jongkok` diselesaikan konsisten dengan `km_dalam` |
| Kategori Penghuni | `penghuni_putra`, `penghuni_putri`, `penghuni_campur` | One-hot dari `kategori_penghuni` |
| Status Penyewa | `penyewa_mahasiswa`, `penyewa_pekerja`, `penyewa_pelajar`, `penyewa_keluarga` | One-hot dari `status_penyewa` |
| Tujuan Utama | `tujuan_kampus_it_del`, `tujuan_kampus`, `tujuan_sekolah`, `tujuan_kantor` | One-hot dari `tujuan_utama` |
| Keamanan Kos | `ada_penjaga`, `ada_cctv` | Ekstraksi dari `keamanan_kos` (`Penjaga/Satpam`, `CCTV`, `Penjaga & CCTV`, `Tidak Ada`) |
| Lahan Parkir | `parkir_mobil`, `parkir_motor` | Ekstraksi dari `lahan_parkir` (`Mobil & Motor`, `Motor Saja`, `Tidak Ada`) |
| Kapasitas Kamar | `kapasitas_1_orang`, `kapasitas_2_orang`, `kapasitas_3_lebih` | One-hot dari `kapasitas_kamar` |
| Sumber Air | `air_pdam`, `air_sumur_bor`, `air_sumur_gali`, `air_gunung` | One-hot dari `sumber_air` |
| Dapur & Kulkas | `dapur_pribadi`, `dapur_bersama`, `ada_kulkas` | Ekstraksi dari `fasilitas_dapur` dan `ada_kulkas_pribadi` |
| Cuci & Jemur | `ada_mesin_cuci`, `ada_area_jemur`, `ada_laundry_kos` | Ekstraksi dari `fasilitas_cuci_jemur` |
| Tempat Makan | `makan_sangat_dekat`, `makan_cukup_dekat`, `makan_jauh` | One-hot dari `area_tempat_makan` |
| Aturan & Biaya | `bebas_24_jam`, `is_wifi`, `listrik_termasuk`, `termasuk_air`, `termasuk_kebersihan`, `is_biaya_tambahan` | Indikator aturan jam malam, internet, komponen biaya yang sudah termasuk sewa, dan adanya biaya tambahan |

## Kolom Penilaian Kualitas Data

| Kolom | Definisi |
|---|---|
| `exact_duplicate` | Penanda duplikat persis pasca-deduplikasi (`0` pada seluruh **569 baris** staging bersih) |
| `duplicate_logis` | Penanda duplikat kunci kos pasca-deduplikasi (`0` pada seluruh **569 baris** staging bersih) |
| `price_anomaly_iqr` | Harga bulanan normalisasi di luar batas bawah/atas metode IQR (`Rp175.000` – `Rp1.175.000`) (`0`/`1`) |
| `rejection_reason` | Alasan penolakan baris dari analisis dasar (`harga bulanan tidak logis`, `luas kamar tidak logis`, `kos tidak beroperasi`); kosong pada 557 baris accepted berarti tidak ada alasan penolakan |
| `accepted_for_analysis` | Baris unik lolos validasi domain ketat dan kos aktif beroperasi (`1` = lolos, total **557 baris** di Warehouse) |
| `model_ready` | Subset konservatif siap pemodelan (`accepted_for_analysis == 1`, `harga_masih_berlaku == 1`, `price_anomaly_iqr == 0`, `duplicate_logis == 0`, total **523 baris**) |

## Daftar Lengkap 109 Kolom Staging

Tabel ini mencantumkan tipe dan domain aktual untuk seluruh header staging. Nilai yang
tidak disebutkan sebagai domain tertutup dapat berupa teks hasil normalisasi.

| Kolom | Tipe / format | Definisi dan nilai yang diperbolehkan | Sumber transformasi |
|---|---|---|---|
| `nama_kost` | string | Nama kos yang dinormalisasi | `normalize_kos_name`, standarisasi nama per kecamatan |
| `kecamatan` | string | Kecamatan Kabupaten Toba | Normalisasi Title Case |
| `desa_kelurahan` | string | Desa/kelurahan | `normalize_desa` |
| `kategori_penghuni` | string | `Putra`, `Putri`, `Campur` | Normalisasi Title Case |
| `status_penyewa` | string | `Pekerja`, `Mahasiswa`, `Keluarga`, `Pelajar` | Standarisasi siswa dan imputasi aturan/modus |
| `tujuan_utama` | string | `Kampus IT Del`, `Kampus`, `Kantor`, `Sekolah` | Ekstraksi jarak kampus/sekolah/kantor dan imputasi |
| `jarak_kampus_sekolah_tempatkerja_m` | float | Jarak dalam meter, >= 0 | `parse_campus_distance` |
| `jarak_pasar_minimarket_m` | float | Jarak pasar/minimarket dalam meter | `parse_distance_meters` dan median kecamatan |
| `jarak_fasilitas_kesehatan_m` | float | Jarak fasilitas kesehatan dalam meter | `parse_distance_meters` dan median kecamatan |
| `jarak_tempat_ibadah_m` | float | Jarak tempat ibadah dalam meter | `parse_distance_meters` dan median kecamatan |
| `jarak_laundry_m` | float | Jarak laundry dalam meter | `parse_distance_meters` dan median kecamatan |
| `jarak_pusat_kota_m` | float | Jarak pusat kota dalam meter | `parse_distance_meters` dan median kecamatan |
| `jarak_jalan_raya_m` | float | Jarak jalan raya dalam meter; nol valid | `parse_distance_meters(..., allow_zero=True)` |
| `klasifikasi_jarak_kampus_sekolah_tempatkerja` | string | `Sangat Dekat`, `Dekat`, `Sedang`, `Jauh` | `classify_distance_meters` |
| `klasifikasi_jarak_pasar_minimarket` | string | `Sangat Dekat`, `Dekat`, `Sedang`, `Jauh` | `classify_distance_meters` |
| `klasifikasi_jarak_fasilitas_kesehatan` | string | `Sangat Dekat`, `Dekat`, `Sedang`, `Jauh` | `classify_distance_meters` |
| `klasifikasi_jarak_tempat_ibadah` | string | `Sangat Dekat`, `Dekat`, `Sedang`, `Jauh` | `classify_distance_meters` |
| `klasifikasi_jarak_laundry` | string | `Sangat Dekat`, `Dekat`, `Sedang`, `Jauh` | `classify_distance_meters` |
| `klasifikasi_jarak_pusat_kota` | string | `Sangat Dekat`, `Dekat`, `Sedang`, `Jauh` | `classify_distance_meters` |
| `klasifikasi_jarak_jalan_raya` | string | `Sangat Dekat`, `Dekat`, `Sedang`, `Jauh` | `classify_distance_meters` |
| `jumlah_lantai` | float | Lantai numerik 1–4 | `parse_floor` |
| `kategori_lantai` | string | `1`, `2`, `3`, `4` | `parse_floor` |
| `luas_kamar_m2` | float | Luas kamar 4–36 m² | `parse_room_area` |
| `tipe_kamar_mandi` | string | `dalam`, `luar` | `normalize_bathroom_type` |
| `km_dalam` | integer 0/1 | `1` bila kamar mandi dalam | Turunan `tipe_kamar_mandi` |
| `kelengkapan_kamar_mandi` | string | Deskripsi fasilitas kamar mandi | Trim teks sumber |
| `kloset_duduk` | integer 0/1 | `1` bila kloset duduk tersedia | Ekstraksi teks kamar mandi |
| `kloset_jongkok` | integer 0/1 | `1` bila kloset jongkok tersedia | Ekstraksi teks kamar mandi |
| `ada_shower` | integer 0/1 | `1` bila shower tersedia | Ekstraksi teks kamar mandi |
| `ada_water_heater` | integer 0/1 | `1` bila water heater tersedia | Ekstraksi teks kamar mandi |
| `ada_bak_mandi` | integer 0/1 | `1` bila bak mandi tersedia | Ekstraksi teks kamar mandi |
| `ada_gayung` | integer 0/1 | `1` bila gayung tersedia | Ekstraksi teks kamar mandi |
| `fasilitas_kamar_detail` | string | Deskripsi fasilitas kamar | `clean_bedroom_facilities` |
| `ada_dipan` | integer 0/1 | `1` bila dipan tersedia | Ekstraksi fasilitas kamar |
| `ada_kasur` | integer 0/1 | `1` bila kasur tersedia | Ekstraksi fasilitas kamar |
| `ada_lemari` | integer 0/1 | `1` bila lemari tersedia | Ekstraksi fasilitas kamar |
| `ada_meja_belajar` | integer 0/1 | `1` bila meja/kursi tersedia | Ekstraksi fasilitas kamar |
| `ada_tv` | integer 0/1 | `1` bila televisi tersedia | Ekstraksi fasilitas kamar |
| `ada_cermin` | integer 0/1 | `1` bila cermin tersedia | Ekstraksi fasilitas kamar |
| `ada_kulkas_pribadi` | integer 0/1 | `1` bila kulkas pribadi tersedia | Ekstraksi fasilitas kamar |
| `ada_ventilasi` | integer 0/1 | `1` bila ventilasi tersedia | Ekstraksi fasilitas kamar |
| `ada_gorden` | integer 0/1 | `1` bila gorden tersedia | Ekstraksi fasilitas kamar |
| `ada_rak_sepatu` | integer 0/1 | `1` bila rak sepatu tersedia | Ekstraksi fasilitas kamar |
| `ada_gantungan_baju` | integer 0/1 | `1` bila gantungan baju tersedia | Ekstraksi fasilitas kamar |
| `ac` | integer 0/1 | `1` bila AC tersedia | Normalisasi jawaban AC |
| `skema_listrik` | string | `Biaya Kos sudah termasuk Listrik`, `Token Mandiri` | Trim teks sumber |
| `listrik_termasuk` | integer 0/1 | `1` bila listrik termasuk sewa | Ekstraksi `skema_listrik` |
| `periode_sewa` | string | `per bulan`, `per tahun` | Normalisasi teks periode |
| `sewa_tahunan` | integer 0/1 | `1` bila per tahun | Turunan `periode_sewa` |
| `harga_sewa` | float | Nominal Rupiah sesuai periode | `parse_rent_price` |
| `harga_bulanan_norm` | float | Ekuivalen bulanan Rp150.000–Rp5.000.000 | Konversi tahunan dan domain valid |
| `keamanan_kos` | string | `CCTV`, `Penjaga/Satpam`, `Penjaga & CCTV`, `Tidak Ada` | `normalize_security` |
| `lahan_parkir` | string | `Mobil & Motor`, `Motor Saja`, `Tidak Ada` | `normalize_parking` |
| `aturan_jam_malam` | string | `Bebas 24 Jam`, `Ada Batas Jam Malam` | `normalize_night_rule` |
| `kapasitas_kamar` | string | Nilai kapasitas yang dinormalisasi | Trim teks sumber |
| `wifi` | string | `ada`, `tidak ada` | Normalisasi lowercase |
| `is_wifi` | integer 0/1 | `1` bila Wi-Fi ada | Turunan `wifi` |
| `sumber_air` | string | Nilai sumber air yang dinormalisasi | Trim teks sumber |
| `fasilitas_dapur` | string | Deskripsi fasilitas dapur/kulkas | Trim teks sumber |
| `fasilitas_cuci_jemur` | string | Deskripsi fasilitas cuci/jemur | Trim teks sumber |
| `area_tempat_makan` | string | Deskripsi kedekatan tempat makan | Trim teks sumber |
| `status_harga` | string | `Ya, masih berlaku`, `Tidak, harga sudah berubah`, `Kos sudah tidak beroperasi` | Trim teks sumber |
| `harga_masih_berlaku` | integer 0/1 | `1` bila status diawali `Ya` | Turunan `status_harga` |
| `kos_aktif` | integer 0/1 | `0` bila status memuat tidak beroperasi | Turunan `status_harga` |
| `biaya_sewa_sudah_mencakup` | string | Komponen biaya atau marker tekstual; kosong menjadi `Tidak Disebutkan` | Trim teks sumber |
| `biaya_tambahan_rp` | float | Total biaya tambahan dalam Rupiah; 0 bila tidak ada | `parse_extra_cost` |
| `ada_biaya_tambahan` | string | `Ada`, `Tidak` | Turunan `biaya_tambahan_rp` |
| `penghuni_putra` | integer 0/1 | One-hot `kategori_penghuni` | Ekspansi one-hot |
| `penghuni_putri` | integer 0/1 | One-hot `kategori_penghuni` | Ekspansi one-hot |
| `penghuni_campur` | integer 0/1 | One-hot `kategori_penghuni` | Ekspansi one-hot |
| `penyewa_mahasiswa` | integer 0/1 | One-hot `status_penyewa` | Ekspansi one-hot |
| `penyewa_pekerja` | integer 0/1 | One-hot `status_penyewa` | Ekspansi one-hot |
| `penyewa_pelajar` | integer 0/1 | One-hot `status_penyewa` | Ekspansi one-hot |
| `penyewa_keluarga` | integer 0/1 | One-hot `status_penyewa` | Ekspansi one-hot |
| `tujuan_kampus_it_del` | integer 0/1 | One-hot `tujuan_utama` | Ekspansi one-hot |
| `tujuan_kampus` | integer 0/1 | One-hot `tujuan_utama` | Ekspansi one-hot |
| `tujuan_sekolah` | integer 0/1 | One-hot `tujuan_utama` | Ekspansi one-hot |
| `tujuan_kantor` | integer 0/1 | One-hot `tujuan_utama` | Ekspansi one-hot |
| `ada_penjaga` | integer 0/1 | `1` bila penjaga/satpam tersedia | Ekstraksi `keamanan_kos` |
| `ada_cctv` | integer 0/1 | `1` bila CCTV tersedia | Ekstraksi `keamanan_kos` |
| `parkir_mobil` | integer 0/1 | `1` bila parkir mobil tersedia | Ekstraksi `lahan_parkir` |
| `parkir_motor` | integer 0/1 | `1` bila parkir motor tersedia | Ekstraksi `lahan_parkir` |
| `kapasitas_1_orang` | integer 0/1 | One-hot kapasitas 1 orang | Ekspansi `kapasitas_kamar` |
| `kapasitas_2_orang` | integer 0/1 | One-hot kapasitas 2 orang | Ekspansi `kapasitas_kamar` |
| `kapasitas_3_lebih` | integer 0/1 | One-hot kapasitas 3 orang atau lebih | Ekspansi `kapasitas_kamar` |
| `air_pdam` | integer 0/1 | One-hot sumber air PDAM | Ekspansi `sumber_air` |
| `air_sumur_bor` | integer 0/1 | One-hot sumber air sumur bor | Ekspansi `sumber_air` |
| `air_sumur_gali` | integer 0/1 | One-hot sumber air sumur gali | Ekspansi `sumber_air` |
| `air_gunung` | integer 0/1 | One-hot sumber air gunung | Ekspansi `sumber_air` |
| `dapur_pribadi` | integer 0/1 | `1` bila dapur pribadi | Ekstraksi `fasilitas_dapur` |
| `dapur_bersama` | integer 0/1 | `1` bila dapur bersama | Ekstraksi `fasilitas_dapur` |
| `ada_kulkas` | integer 0/1 | `1` bila kulkas tersedia | Ekstraksi dapur atau kulkas pribadi |
| `ada_mesin_cuci` | integer 0/1 | `1` bila mesin cuci tersedia | Ekstraksi `fasilitas_cuci_jemur` |
| `ada_area_jemur` | integer 0/1 | `1` bila area jemur tersedia | Ekstraksi `fasilitas_cuci_jemur` |
| `ada_laundry_kos` | integer 0/1 | `1` bila laundry kos tersedia | Ekstraksi `fasilitas_cuci_jemur` |
| `makan_sangat_dekat` | integer 0/1 | One-hot area makan sangat dekat | Ekspansi `area_tempat_makan` |
| `makan_cukup_dekat` | integer 0/1 | One-hot area makan cukup dekat | Ekspansi `area_tempat_makan` |
| `makan_jauh` | integer 0/1 | One-hot area makan jauh | Ekspansi `area_tempat_makan` |
| `bebas_24_jam` | integer 0/1 | `1` bila bebas 24 jam | Ekstraksi `aturan_jam_malam` |
| `termasuk_air` | integer 0/1 | `1` bila air termasuk sewa | Ekstraksi `biaya_sewa_sudah_mencakup` |
| `termasuk_kebersihan` | integer 0/1 | `1` bila kebersihan termasuk sewa | Ekstraksi `biaya_sewa_sudah_mencakup` |
| `is_biaya_tambahan` | integer 0/1 | `1` bila ada biaya tambahan | Turunan `ada_biaya_tambahan` |
| `jumlah_fasilitas` | integer | Jumlah indikator fasilitas kamar/kamar mandi | Penjumlahan indikator 0/1 |
| `exact_duplicate` | integer 0/1 | `0` pada staging aktif | Flag duplikat persis pasca-deduplikasi |
| `duplicate_logis` | integer 0/1 | `0` pada staging aktif | Flag duplikat kunci kos pasca-deduplikasi |
| `price_anomaly_iqr` | integer 0/1 | `1` bila harga di luar batas IQR | Batas IQR aktif Rp175.000–Rp1.175.000 |
| `rejection_reason` | string | Alasan domain atau kosong | Kosong pada 557 accepted berarti tidak ditolak |
| `accepted_for_analysis` | integer 0/1 | `1` untuk 557 accepted | Turunan aturan harga, luas, dan kos aktif |
| `model_ready` | integer 0/1 | `1` untuk 523 model-ready | accepted + harga berlaku + bukan IQR + bukan duplikat |
