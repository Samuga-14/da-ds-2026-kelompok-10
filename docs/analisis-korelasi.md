# Analisis Korelasi TobaKost

## Cakupan dan versi data

- Dataset: `data/staging/survey_clean_v1.csv` (versi `survey_clean_v1.csv`).
- SHA-256 dataset: `cec945ec76ac39f3bfbce50b760871e27c57b24596762f41cf962dcadc7f0d13`.
- Jumlah baris sebelum filter: **594**; sesudah filter `accepted_for_analysis == 1`: **581**.
- Target analisis harga: `harga_bulanan_norm` (Rupiah per bulan).
- Random seed: **tidak digunakan**, karena tidak ada sampling acak.
- Fitur numerik/biner kandidat (31): `jarak_kampus_sekolah_tempatkerja_m`, `jarak_pasar_minimarket_m`, `jarak_fasilitas_kesehatan_m`, `jarak_tempat_ibadah_m`, `jarak_laundry_m`, `jarak_pusat_kota_m`, `jarak_jalan_raya_m`, `jumlah_lantai`, `luas_kamar_m2`, `biaya_tambahan_rp`, `km_dalam`, `kloset_duduk`, `kloset_jongkok`, `ada_shower`, `ada_water_heater`, `ada_bak_mandi`, `ada_gayung`, `ada_dipan`, `ada_kasur`, `ada_lemari`, `ada_meja_belajar`, `ada_tv`, `ada_cermin`, `ada_kulkas_pribadi`, `ada_ventilasi`, `ada_gorden`, `ada_rak_sepatu`, `ada_gantungan_baju`, `ac`, `listrik_termasuk`, `is_wifi`.
- Fitur konstan yang tidak dapat dikorelasikan: tidak ada.
- Artefak: `notebooks/05_correlation_matrix.ipynb`, `reports/figures/correlation/01_heatmap_nxn.png`, `reports/figures/correlation/02_penghuni_vs_penyewa.png`, dan `docs/analisis-korelasi.md`.

## Metode

Baris diterima dipilih dengan `accepted_for_analysis == 1`. Matriks dan korelasi fitur-target menggunakan koefisien Pearson (`pandas.DataFrame.corr`, observasi lengkap per pasangan). Fitur yang dipilih eksplisit berupa jarak, ukuran/posisi kamar, biaya tambahan, dan indikator biner fasilitas. ID, nama, timestamp, variabel kategori nominal (di luar analisis kontingensi tersendiri), kolom kualitas/seleksi, serta `harga_sewa`, `periode_sewa`, dan `sewa_tahunan` dikeluarkan. Harga sewa dan periode/tanda tahunan tidak dipakai karena berkaitan langsung dengan pembentukan `harga_bulanan_norm`, sehingga berisiko membocorkan target.

Hubungan kategori `kategori_penghuni` dan `status_penyewa` dievaluasi menggunakan tabel kontingensi dan `scipy.stats.chi2_contingency`. Ukuran efek dihitung dengan Cramer's V. Semua interpretasi bersifat asosiasional, bukan kausal.

## Hubungan kategori penghuni dan status penyewa

Jumlah observasi pada uji: **581**; baris kategori kosong yang dikeluarkan: **0**.

| kategori_penghuni | Keluarga | Mahasiswa | Pekerja | Pelajar | Tidak Disebutkan |
| --- | --- | --- | --- | --- | --- |
| Campur | 40 | 72 | 129 | 31 | 1 |
| Putra | 30 | 41 | 62 | 15 | 0 |
| Putri | 16 | 49 | 63 | 30 | 2 |

- Chi-square: **15.811486**.
- p-value: **0.0451592**.
- Derajat kebebasan: **8**.
- Frekuensi harapan minimum: **0.764200**; jumlah sel dengan frekuensi harapan < 5: **3 dari 15**. Frekuensi harapan minimum di bawah 5; interpretasi pendekatan Chi-Square perlu kehati-hatian.
- Cramer's V: **0.116650**.

Nilai tersebut menunjukkan kekuatan asosiasi relatif rendah secara deskriptif; batas kategori kekuatan ini hanya panduan deskriptif dan tidak universal.

Pada ambang signifikansi 0,05, hasil uji menunjukkan bukti asosiasi antara kategori penghuni dan status penyewa pada sampel ini. Hasil ini tidak menunjukkan hubungan sebab-akibat.

## Korelasi dengan harga bulanan normalisasi

Korelasi absolut tertinggi pada hasil ini adalah `ac` dengan r = **0.6025** (arah positif; n = 581). Ini menunjukkan keeratan hubungan linear pada sampel, bukan efek kausal atau jaminan prediksi.

### 10 fitur terkuat berdasarkan |r|

| fitur | korelasi_pearson | n |
| --- | --- | --- |
| ac | 0.6025 | 581 |
| ada_shower | 0.5743 | 581 |
| ada_water_heater | 0.5459 | 581 |
| luas_kamar_m2 | 0.4937 | 581 |
| is_wifi | 0.4891 | 581 |
| ada_tv | 0.4575 | 581 |
| ada_dipan | 0.4098 | 581 |
| ada_cermin | 0.3736 | 581 |
| kloset_duduk | 0.3701 | 581 |
| ada_rak_sepatu | 0.3567 | 581 |

### Kandidat multikolinearitas untuk ditinjau Esthefany

Pasangan berikut memiliki korelasi absolut > 0.7 dan disajikan sebagai kandidat untuk peninjauan; korelasi tinggi saja tidak membuktikan redundansi substantif.

| fitur_1 | fitur_2 | korelasi_pearson | n |
| --- | --- | --- | --- |
| jarak_pasar_minimarket_m | jarak_fasilitas_kesehatan_m | 0.8590 | 581 |

## Visualisasi

- Matriks Pearson NxN: `reports/figures/correlation/01_heatmap_nxn.png`.
- Tabel kontingensi: `reports/figures/correlation/02_penghuni_vs_penyewa.png`.

## Keterbatasan dan rekomendasi

- Pearson hanya mengukur hubungan linear dan sensitif terhadap pencilan; korelasi tidak membuktikan sebab-akibat dan tidak menggantikan evaluasi model.
- Analisis hanya mencakup baris yang lolos kriteria `accepted_for_analysis`; hasilnya tidak otomatis mewakili semua kos atau survei di luar dataset ini.
- Fitur kategorikal nominal lain tidak diberi kode ordinal demi menghindari asumsi urutan; hubungan kategori yang diuji terbatas pada pasangan yang ditentukan.
- Nilai kosong ditangani per pasangan untuk korelasi dan dikeluarkan dari uji kategori; n kategori dan n korelasi target ditampilkan agar perubahan cakupan terlihat.
- Frekuensi harapan minimum di bawah 5; interpretasi pendekatan Chi-Square perlu kehati-hatian.
- Tinjau kandidat multikolinearitas bersama Esthefany sebelum pemilihan fitur model. Lanjutkan dengan pemeriksaan pencilan, bentuk hubungan, ukuran sampel, dan validasi pada data uji; jangan menghapus fitur hanya berdasarkan korelasi bivariat.
- Karena terdapat sel dengan frekuensi harapan < 5, perlakukan p-value Chi-Square sebagai indikasi dengan kehati-hatian; pertimbangkan uji exact/Monte Carlo atau pengelompokan kategori yang dibenarkan secara substantif sebagai pemeriksaan lanjutan.

## Reproduksibilitas

Jalankan semua sel notebook `notebooks/05_correlation_matrix.ipynb` dari awal. Notebook membuat direktori keluaran bila belum ada, tidak menulis ke dataset sumber, dan menulis ulang laporan serta kedua gambar berdasarkan nilai hasil eksekusi.
