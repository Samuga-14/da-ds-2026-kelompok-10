# Data Dictionary

Dataset utama: `data/raw/SurveyKosTobaNew.csv` (**594 baris, 35 kolom**)

File raw survey tidak diubah oleh pipeline. Output staging bersih dibuat oleh
`python etl/normalize_survey.py` di `data/staging/survey_clean_v1.csv` (**569 baris unik, 109 kolom**, `0` sel kosong, tanpa kolom `timestamp_survei`).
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
| `tujuan_utama` | Tujuan aktivitas utama terdekat (`Kampus IT Del`, `Kampus`, `Kantor`, `Sekolah`) | nominal | Teks | Diekstrak dari jawaban jarak kampus/sekolah/kantor & diimputasi berbasis `status_penyewa`/lokasi (`0` `Tidak Disebutkan`); diekspansi ke `tujuan_kampus_it_del`, `tujuan_kampus`, `tujuan_sekolah`, `tujuan_kantor` |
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
| `rejection_reason` | Alasan penolakan baris dari analisis dasar (`harga bulanan tidak logis`, `luas kamar tidak logis`, `kos tidak beroperasi`) |
| `accepted_for_analysis` | Baris unik lolos validasi domain ketat dan kos aktif beroperasi (`1` = lolos, total **557 baris** di Warehouse) |
| `model_ready` | Subset konservatif siap pemodelan (`accepted_for_analysis == 1`, `harga_masih_berlaku == 1`, `price_anomaly_iqr == 0`, `duplicate_logis == 0`, total **523 baris**) |
