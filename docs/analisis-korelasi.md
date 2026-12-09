# Analisis Korelasi TobaKost

## Cakupan dan versi data

- Dataset: `data/staging/survey_clean_v1.csv` (versi `survey_clean_v1.csv`).
- SHA-256 dataset: `22a8a338ae7a3fc749d64f63f2f6a5dee1b52b334c49f1475685f26903830108`.
- Jumlah baris sebelum filter: **569**; sesudah filter `accepted_for_analysis == 1`: **557**.
- Target analisis harga: `harga_bulanan_norm` (Rupiah per bulan).
- Random seed: **tidak digunakan**, karena tidak ada sampling acak.
- Fitur numerik/biner kandidat (31): `jarak_kampus_sekolah_tempatkerja_m`, `jarak_pasar_minimarket_m`, `jarak_fasilitas_kesehatan_m`, `jarak_tempat_ibadah_m`, `jarak_laundry_m`, `jarak_pusat_kota_m`, `jarak_jalan_raya_m`, `jumlah_lantai`, `luas_kamar_m2`, `biaya_tambahan_rp`, `km_dalam`, `kloset_duduk`, `kloset_jongkok`, `ada_shower`, `ada_water_heater`, `ada_bak_mandi`, `ada_gayung`, `ada_dipan`, `ada_kasur`, `ada_lemari`, `ada_meja_belajar`, `ada_tv`, `ada_cermin`, `ada_kulkas_pribadi`, `ada_ventilasi`, `ada_gorden`, `ada_rak_sepatu`, `ada_gantungan_baju`, `ac`, `listrik_termasuk`, `is_wifi`.
- Fitur konstan yang tidak dapat dikorelasikan: tidak ada.
- Artefak: `notebooks/05_correlation_matrix.ipynb`, `reports/figures/correlation/01_heatmap_nxn.png`, `reports/figures/correlation/02_penghuni_vs_penyewa.png`, dan `docs/analisis-korelasi.md`.

## Metode

Baris diterima dipilih dengan `accepted_for_analysis == 1`. Matriks dan korelasi fitur-target menggunakan koefisien Pearson (`pandas.DataFrame.corr`, observasi lengkap per pasangan). Fitur yang dipilih eksplisit berupa jarak, ukuran/posisi kamar, biaya tambahan, dan indikator biner fasilitas. ID, nama, timestamp, variabel kategori nominal (di luar analisis kontingensi tersendiri), kolom kualitas/seleksi, serta `harga_sewa`, `periode_sewa`, dan `sewa_tahunan` dikeluarkan. Harga sewa dan periode/tanda tahunan tidak dipakai karena berkaitan langsung dengan pembentukan `harga_bulanan_norm`, sehingga berisiko membocorkan target.

Hubungan kategori `kategori_penghuni` dan `status_penyewa` dievaluasi menggunakan tabel kontingensi dan `scipy.stats.chi2_contingency`. Ukuran efek dihitung dengan Cramer's V. Semua interpretasi bersifat asosiasional, bukan kausal.

## Hubungan kategori penghuni dan status penyewa

Jumlah observasi pada uji: **557**; baris kategori kosong yang dikeluarkan: **0**.

| kategori_penghuni | Keluarga | Mahasiswa | Pekerja | Pelajar |
| --- | --- | --- | --- | --- |
| Campur | 38 | 71 | 121 | 28 |
| Putra | 30 | 38 | 62 | 15 |
| Putri | 15 | 47 | 64 | 28 |

- Chi-square: **12.237726**.
- p-value: **0.0568708**.
- Derajat kebebasan: **6**.
- Frekuensi harapan minimum: **18.482944**; jumlah sel dengan frekuensi harapan < 5: **0 dari 12**. Frekuensi harapan minimum setidaknya 5 pada tabel ini.
- Cramer's V: **0.104811**.

Nilai tersebut menunjukkan kekuatan asosiasi relatif rendah secara deskriptif; batas kategori kekuatan ini hanya panduan deskriptif dan tidak universal.

Pada ambang signifikansi 0,05, sampel ini tidak memberikan bukti statistik yang cukup untuk menyatakan asosiasi antara kategori penghuni dan status penyewa. Hasil ini bukan bukti bahwa kedua variabel pasti tidak berhubungan dan tidak menunjukkan hubungan sebab-akibat.

## Korelasi dengan harga bulanan normalisasi

Korelasi absolut tertinggi pada hasil ini adalah `ac` dengan r = **0.5986** (arah positif; n = 557). Ini menunjukkan keeratan hubungan linear pada sampel, bukan efek kausal atau jaminan prediksi.

### 10 fitur terkuat berdasarkan |r|

| fitur | korelasi_pearson | n |
| --- | --- | --- |
| ac | 0.5986 | 557 |
| ada_shower | 0.5691 | 557 |
| ada_water_heater | 0.5556 | 557 |
| is_wifi | 0.5005 | 557 |
| luas_kamar_m2 | 0.4924 | 557 |
| ada_tv | 0.4538 | 557 |
| ada_dipan | 0.4162 | 557 |
| kloset_duduk | 0.3687 | 557 |
| ada_cermin | 0.3672 | 557 |
| ada_rak_sepatu | 0.3509 | 557 |

### Kandidat multikolinearitas untuk ditinjau Esthefany

Pasangan berikut memiliki korelasi absolut > 0.7 dan disajikan sebagai kandidat untuk peninjauan; korelasi tinggi saja tidak membuktikan redundansi substantif.

| fitur_1 | fitur_2 | korelasi_pearson | n |
| --- | --- | --- | --- |
| jarak_pasar_minimarket_m | jarak_fasilitas_kesehatan_m | 0.8601 | 557 |

## Visualisasi

- Matriks Pearson NxN: `reports/figures/correlation/01_heatmap_nxn.png`.
- Tabel kontingensi: `reports/figures/correlation/02_penghuni_vs_penyewa.png`.

## Keterbatasan dan rekomendasi

- Pearson hanya mengukur hubungan linear dan sensitif terhadap pencilan; korelasi tidak membuktikan sebab-akibat dan tidak menggantikan evaluasi model.
- Analisis hanya mencakup baris yang lolos kriteria `accepted_for_analysis`; hasilnya tidak otomatis mewakili semua kos atau survei di luar dataset ini.
- Fitur kategorikal nominal lain tidak diberi kode ordinal demi menghindari asumsi urutan; hubungan kategori yang diuji terbatas pada pasangan yang ditentukan.
- Nilai kosong ditangani per pasangan untuk korelasi dan dikeluarkan dari uji kategori; n kategori dan n korelasi target ditampilkan agar perubahan cakupan terlihat.
- Frekuensi harapan minimum setidaknya 5 pada tabel ini.
- Tinjau kandidat multikolinearitas bersama Esthefany sebelum pemilihan fitur model. Lanjutkan dengan pemeriksaan pencilan, bentuk hubungan, ukuran sampel, dan validasi pada data uji; jangan menghapus fitur hanya berdasarkan korelasi bivariat.

## Reproduksibilitas

Jalankan semua sel notebook `notebooks/05_correlation_matrix.ipynb` dari awal. Notebook membuat direktori keluaran bila belum ada, tidak menulis ke dataset sumber, dan menulis ulang laporan serta kedua gambar berdasarkan nilai hasil eksekusi.
