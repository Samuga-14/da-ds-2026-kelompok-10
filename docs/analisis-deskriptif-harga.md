# Analisis deskriptif harga kos menurut status penyewa dan kecamatan

## Latar belakang dan tujuan

Issue #89 mendeskripsikan variasi harga sewa kos menurut status penyewa dan kecamatan, serta kategori penghuni dan kecamatan. Analisis melengkapi EDA Issue #44: laporan EDA tersebut sudah menyajikan ringkasan harga keseluruhan, harga per kecamatan, dan kategori penghuni secara terpisah; dokumen ini menambahkan perbandingan silang dan visualisasi khusus tanpa mengubah hasil Issue #44.

Tujuannya adalah membandingkan jumlah observasi dan ringkasan distribusi harga antar-kelompok secara deskriptif. Hasil tidak digunakan untuk menyimpulkan hubungan sebab-akibat atau mewakili populasi di luar data survei.

## Sumber data dan kualitas

Sumber: `data/staging/survey_clean_v1.csv`. File memuat **569 baris staging** dan **109 kolom**. Analisis memakai seluruh baris dengan `accepted_for_analysis == 1`: **557 observasi**. Terdapat 12 baris rejected yang tidak disertakan.

Variabel yang digunakan adalah `accepted_for_analysis`, `status_penyewa`, `kategori_penghuni`, `kecamatan`, dan `harga_bulanan_norm`. Pada kolom tersebut tidak ditemukan nilai kosong di CSV. Seluruh harga accepted dapat dikonversi menjadi numerik; tidak ada harga nol atau negatif. Rentang harga adalah **Rp166.667 - Rp1.550.000 per bulan**. Tidak ada accepted row yang dikeluarkan karena harga tidak valid.

Kategori `status_penyewa` pada accepted: Keluarga 83, Mahasiswa 156, Pekerja 247, Pelajar 71. Kategori `kategori_penghuni`: Campur 258, Putra 145, Putri 154. Terdapat 16 kecamatan. `harga_bulanan_norm` digunakan sebagaimana tersedia di staging; untuk sewa tahunan nilainya merupakan ekuivalen bulanan yang telah dinormalisasi.

## Metode

Untuk setiap pasangan kategori, `n` adalah jumlah harga numerik yang teramati; median, rata-rata, minimum, dan maksimum dihitung atas observasi pasangan tersebut. Kategori tidak digabung. Semua kelompok dipertahankan pada tabel; kelompok dengan `n < 5` ditandai dan tidak ditekankan dalam interpretasi. Grafik mahasiswa menampilkan median menurut kecamatan, grafik status penyewa memilih lima kecamatan berdasarkan jumlah accepted keseluruhan, dan boxplot membandingkan sebaran harga menurut kategori penghuni.

## Hasil pivot: status penyewa x kecamatan

Tabel memuat **51 pasangan kategori**; jumlah `n` seluruh sel adalah 557. Sebanyak **25 sel** memiliki `n < 5` dan ditandai.

| status_penyewa | kecamatan | n | Median (Rp) | Rata-rata (Rp) | Minimum (Rp) | Maksimum (Rp) | Catatan |
|---|---|---|---|---|---|---|---|
| Keluarga | Ajibata | 7 | 725.000 | 852.381 | 550.000 | 1.350.000 |  |
| Keluarga | Balige | 44 | 725.000 | 714.488,6 | 312.500 | 1.200.000 |  |
| Keluarga | Borbor | 5 | 400.000 | 410.000 | 200.000 | 600.000 |  |
| Keluarga | Laguboti | 8 | 725.000 | 791.145,9 | 450.000 | 1.250.000 |  |
| Keluarga | Lumban Julu | 2 | 487.500 | 487.500 | 425.000 | 550.000 | n < 5 |
| Keluarga | Nassau | 2 | 575.000 | 575.000 | 550.000 | 600.000 | n < 5 |
| Keluarga | Porsea | 7 | 750.000 | 667.857,1 | 350.000 | 800.000 |  |
| Keluarga | Siantar Narumonda | 2 | 600.000 | 600.000 | 550.000 | 650.000 | n < 5 |
| Keluarga | Sigumpar | 2 | 600.000 | 600.000 | 550.000 | 650.000 | n < 5 |
| Keluarga | Silaen | 2 | 550.000 | 550.000 | 550.000 | 550.000 | n < 5 |
| Keluarga | Tampahan | 1 | 650.000 | 650.000 | 650.000 | 650.000 | n < 5 |
| Keluarga | Uluan | 1 | 600.000 | 600.000 | 600.000 | 600.000 | n < 5 |
| Mahasiswa | Ajibata | 8 | 637.500 | 648.437,5 | 550.000 | 750.000 |  |
| Mahasiswa | Balige | 42 | 750.000 | 741.170,6 | 166.667 | 1.250.000 |  |
| Mahasiswa | Bonatua Lunasi | 3 | 550.000 | 550.000 | 500.000 | 600.000 | n < 5 |
| Mahasiswa | Borbor | 1 | 650.000 | 650.000 | 650.000 | 650.000 | n < 5 |
| Mahasiswa | Habinsaran | 1 | 583.333 | 583.333 | 583.333 | 583.333 | n < 5 |
| Mahasiswa | Laguboti | 89 | 750.000 | 760.861,4 | 200.000 | 1.550.000 |  |
| Mahasiswa | Lumban Julu | 2 | 700.000 | 700.000 | 550.000 | 850.000 | n < 5 |
| Mahasiswa | Porsea | 6 | 625.000 | 637.500 | 525.000 | 750.000 |  |
| Mahasiswa | Silaen | 2 | 616.666,5 | 616.666,5 | 583.333 | 650.000 | n < 5 |
| Mahasiswa | Tampahan | 1 | 500.000 | 500.000 | 500.000 | 500.000 | n < 5 |
| Mahasiswa | Uluan | 1 | 500.000 | 500.000 | 500.000 | 500.000 | n < 5 |
| Pekerja | Ajibata | 13 | 800.000 | 819.230,8 | 550.000 | 1.350.000 |  |
| Pekerja | Balige | 113 | 700.000 | 750.354,0 | 333.333 | 1.350.000 |  |
| Pekerja | Bonatua Lunasi | 2 | 406.250 | 406.250 | 312.500 | 500.000 | n < 5 |
| Pekerja | Borbor | 8 | 362.500 | 382.812,5 | 250.000 | 541.667 |  |
| Pekerja | Habinsaran | 9 | 350.000 | 409.259,2 | 300.000 | 650.000 |  |
| Pekerja | Laguboti | 37 | 650.000 | 703.265,8 | 416.667 | 1.400.000 |  |
| Pekerja | Lumban Julu | 6 | 462.500 | 466.666,7 | 333.333 | 600.000 |  |
| Pekerja | Nassau | 4 | 512.500 | 500.000 | 375.000 | 600.000 | n < 5 |
| Pekerja | Parmaksian | 9 | 600.000 | 596.759,3 | 475.000 | 750.000 |  |
| Pekerja | Pintu Pohan Meranti | 4 | 587.500 | 595.833,2 | 458.333 | 750.000 | n < 5 |
| Pekerja | Porsea | 14 | 612.500 | 620.535,7 | 458.333 | 900.000 |  |
| Pekerja | Siantar Narumonda | 4 | 587.500 | 593.750 | 550.000 | 650.000 | n < 5 |
| Pekerja | Sigumpar | 4 | 475.000 | 471.875 | 437.500 | 500.000 | n < 5 |
| Pekerja | Silaen | 9 | 600.000 | 572.222,2 | 375.000 | 750.000 |  |
| Pekerja | Tampahan | 7 | 600.000 | 625.595,3 | 550.000 | 750.000 |  |
| Pekerja | Uluan | 4 | 512.500 | 512.500 | 350.000 | 675.000 | n < 5 |
| Pelajar | Balige | 22 | 900.000 | 873.787,9 | 166.667 | 1.475.000 |  |
| Pelajar | Bonatua Lunasi | 1 | 600.000 | 600.000 | 600.000 | 600.000 | n < 5 |
| Pelajar | Borbor | 11 | 500.000 | 520.454,5 | 325.000 | 700.000 |  |
| Pelajar | Habinsaran | 6 | 368.750 | 431.250 | 300.000 | 750.000 |  |
| Pelajar | Laguboti | 9 | 600.000 | 591.666,7 | 375.000 | 750.000 |  |
| Pelajar | Nassau | 1 | 450.000 | 450.000 | 450.000 | 450.000 | n < 5 |
| Pelajar | Pintu Pohan Meranti | 1 | 550.000 | 550.000 | 550.000 | 550.000 | n < 5 |
| Pelajar | Porsea | 6 | 591.666,5 | 651.388,8 | 550.000 | 850.000 |  |
| Pelajar | Siantar Narumonda | 5 | 600.000 | 595.000 | 450.000 | 725.000 |  |
| Pelajar | Sigumpar | 3 | 475.000 | 450.000 | 400.000 | 475.000 | n < 5 |
| Pelajar | Silaen | 5 | 550.000 | 525.000 | 350.000 | 675.000 |  |
| Pelajar | Uluan | 1 | 550.000 | 550.000 | 550.000 | 550.000 | n < 5 |

## Hasil pivot: kategori penghuni x kecamatan

Tabel memuat **48 pasangan kategori**; jumlah `n` seluruh sel adalah 557. Sebanyak **26 sel** memiliki `n < 5` dan ditandai.

| kategori_penghuni | kecamatan | n | Median (Rp) | Rata-rata (Rp) | Minimum (Rp) | Maksimum (Rp) | Catatan |
|---|---|---|---|---|---|---|---|
| Campur | Ajibata | 18 | 737.500 | 822.453,7 | 550.000 | 1.350.000 |  |
| Campur | Balige | 117 | 775.000 | 806.396,0 | 166.667 | 1.475.000 |  |
| Campur | Bonatua Lunasi | 3 | 550.000 | 487.500 | 312.500 | 600.000 | n < 5 |
| Campur | Borbor | 10 | 412.500 | 431.666,7 | 300.000 | 650.000 |  |
| Campur | Habinsaran | 7 | 350.000 | 417.261,9 | 300.000 | 750.000 |  |
| Campur | Laguboti | 52 | 725.000 | 798.157,1 | 425.000 | 1.550.000 |  |
| Campur | Lumban Julu | 4 | 575.000 | 631.250 | 525.000 | 850.000 | n < 5 |
| Campur | Nassau | 3 | 600.000 | 558.333,3 | 475.000 | 600.000 | n < 5 |
| Campur | Parmaksian | 5 | 625.000 | 649.166,8 | 600.000 | 750.000 |  |
| Campur | Pintu Pohan Meranti | 3 | 650.000 | 641.666,7 | 525.000 | 750.000 | n < 5 |
| Campur | Porsea | 13 | 750.000 | 708.333,3 | 525.000 | 900.000 |  |
| Campur | Siantar Narumonda | 2 | 600.000 | 600.000 | 550.000 | 650.000 | n < 5 |
| Campur | Sigumpar | 3 | 475.000 | 470.833,3 | 437.500 | 500.000 | n < 5 |
| Campur | Silaen | 9 | 550.000 | 600.925,9 | 500.000 | 750.000 |  |
| Campur | Tampahan | 6 | 620.833,5 | 621.527,8 | 500.000 | 750.000 |  |
| Campur | Uluan | 3 | 500.000 | 483.333,3 | 350.000 | 600.000 | n < 5 |
| Putra | Ajibata | 5 | 600.000 | 620.000 | 550.000 | 700.000 |  |
| Putra | Balige | 43 | 583.333 | 617.054,3 | 312.500 | 900.000 |  |
| Putra | Bonatua Lunasi | 2 | 500.000 | 500.000 | 500.000 | 500.000 | n < 5 |
| Putra | Borbor | 5 | 375.000 | 414.166,6 | 270.833 | 550.000 |  |
| Putra | Habinsaran | 4 | 412.500 | 418.750 | 300.000 | 550.000 | n < 5 |
| Putra | Laguboti | 51 | 625.000 | 643.709,2 | 375.000 | 950.000 |  |
| Putra | Lumban Julu | 4 | 420.833,5 | 412.500 | 333.333 | 475.000 | n < 5 |
| Putra | Nassau | 2 | 462.500 | 462.500 | 375.000 | 550.000 | n < 5 |
| Putra | Parmaksian | 3 | 500.000 | 508.333,3 | 475.000 | 550.000 | n < 5 |
| Putra | Pintu Pohan Meranti | 1 | 458.333 | 458.333 | 458.333 | 458.333 | n < 5 |
| Putra | Porsea | 10 | 537.500 | 555.416,7 | 350.000 | 750.000 |  |
| Putra | Siantar Narumonda | 3 | 650.000 | 641.666,7 | 550.000 | 725.000 | n < 5 |
| Putra | Sigumpar | 4 | 475.000 | 500.000 | 400.000 | 650.000 | n < 5 |
| Putra | Silaen | 4 | 425.000 | 443.750 | 375.000 | 550.000 | n < 5 |
| Putra | Tampahan | 2 | 600.000 | 600.000 | 550.000 | 650.000 | n < 5 |
| Putra | Uluan | 2 | 512.500 | 512.500 | 475.000 | 550.000 | n < 5 |
| Putri | Ajibata | 5 | 800.000 | 780.000 | 650.000 | 875.000 |  |
| Putri | Balige | 61 | 750.000 | 749.153,0 | 166.667 | 1.200.000 |  |
| Putri | Bonatua Lunasi | 1 | 600.000 | 600.000 | 600.000 | 600.000 | n < 5 |
| Putri | Borbor | 10 | 550.000 | 510.000 | 200.000 | 700.000 |  |
| Putri | Habinsaran | 5 | 425.000 | 451.666,6 | 300.000 | 650.000 |  |
| Putri | Laguboti | 40 | 787.500 | 776.458,3 | 200.000 | 1.250.000 |  |
| Putri | Lumban Julu | 2 | 500.000 | 500.000 | 450.000 | 550.000 | n < 5 |
| Putri | Nassau | 2 | 500.000 | 500.000 | 450.000 | 550.000 | n < 5 |
| Putri | Parmaksian | 1 | 600.000 | 600.000 | 600.000 | 600.000 | n < 5 |
| Putri | Pintu Pohan Meranti | 1 | 550.000 | 550.000 | 550.000 | 550.000 | n < 5 |
| Putri | Porsea | 10 | 612.500 | 633.333,3 | 458.333 | 750.000 |  |
| Putri | Siantar Narumonda | 6 | 587.500 | 570.833,3 | 450.000 | 650.000 |  |
| Putri | Sigumpar | 2 | 512.500 | 512.500 | 475.000 | 550.000 | n < 5 |
| Putri | Silaen | 5 | 650.000 | 585.000 | 350.000 | 675.000 |  |
| Putri | Tampahan | 1 | 600.000 | 600.000 | 600.000 | 600.000 | n < 5 |
| Putri | Uluan | 2 | 612.500 | 612.500 | 550.000 | 675.000 | n < 5 |

## Visualisasi dan interpretasi

### Median harga mahasiswa menurut kecamatan

![Median harga kos mahasiswa per kecamatan](../reports/figures/what-happened/01_median_mahasiswa_per_kecamatan.png)

Kelompok dengan `n >= 5` memiliki median tertinggi di Balige (n=42), Laguboti (n=89), sebesar **Rp750,000**. Median terendah di antara kelompok dengan `n >= 5` terdapat di Porsea (n=6), sebesar **Rp625,000**. Kelompok di bawah lima observasi tetap digambar dan diberi tanda bintang; nilainya tidak diperlakukan sebagai perbandingan kuat.

### Perbandingan status penyewa di lima kecamatan dengan observasi terbanyak

![Median harga menurut status penyewa pada lima kecamatan](../reports/figures/what-happened/02_median_status_lima_kecamatan.png)

Lima kecamatan yang dipilih berdasarkan jumlah accepted adalah Balige (221), Laguboti (143), Porsea (33), Ajibata (28), Borbor (25). Jumlahnya 450 dari 557 observasi. Tiap batang membandingkan median harga per status penyewa; label mencantumkan jumlah observasi untuk pasangan status-kecamatan. Sel tanpa observasi tidak ditampilkan sebagai nilai nol. Perbedaan median tetap deskriptif dan dapat berkaitan dengan komposisi unit serta faktor lain yang tidak dikendalikan.

### Distribusi harga menurut kategori penghuni

![Boxplot harga sewa menurut kategori penghuni](../reports/figures/what-happened/03_distribusi_harga_kategori_penghuni.png)

Ringkasan pendukung boxplot:

| Kategori penghuni | n | Median (Rp) | Q1 (Rp) | Q3 (Rp) | Minimum (Rp) | Maksimum (Rp) |
|---|---:|---:|---:|---:|---:|---:|
| Campur | 258 | 700.000 | 600.000 | 831.249,8 | 166.667 | 1.550.000 |
| Putra | 145 | 575.000 | 500.000 | 675.000 | 270.833 | 950.000 |
| Putri | 154 | 700.000 | 600.000 | 825.000 | 166.667 | 1.250.000 |

Median kategori Campur dan Putri lebih tinggi daripada Putra pada sampel ini. Boxplot juga memperlihatkan rentang harga yang berbeda. Perbandingan ini tidak mengontrol kecamatan, status penyewa, luas, fasilitas, atau periode sewa; karena itu tidak ditafsirkan sebagai efek kategori penghuni.

## Catatan ukuran sampel dan keterbatasan

- Seluruh hasil menggunakan kohort accepted staging yang sama dengan EDA aktif: 557 observasi. Angka ini tidak dicampur dengan snapshot historis atau subset `model_ready`.
- Sel dengan `n < 5` dipertahankan untuk transparansi, ditandai pada tabel/grafik, dan tidak digunakan untuk klaim perbandingan yang kuat.
- Statistik merangkum data survei yang tersedia; cakupan dan keterwakilan survei membatasi generalisasi.
- Analisis bersifat deskriptif. Tidak dilakukan pengujian signifikansi atau penyesuaian faktor perancu; tidak ada kesimpulan kausal.
- Notebook reproduksi: [`notebooks/06_analisis_deskriptif.ipynb`](../notebooks/06_analisis_deskriptif.ipynb).

## Kesimpulan

Pada 557 data accepted, harga mahasiswa memiliki median tertinggi yang sama di Balige dan Laguboti untuk kelompok mahasiswa dengan `n >= 5`; pada lima kecamatan dengan observasi terbanyak, status penyewa menunjukkan variasi median antar-kelompok. Median kategori penghuni Campur dan Putri pada sampel ini berada di atas Putra, sementara sebaran harganya juga berbeda. Temuan tersebut menggambarkan komposisi data survei dan bukan bukti bahwa status, lokasi, atau kategori penghuni menyebabkan perbedaan harga.
