# Laporan EDA Survei Kos Toba

## Cakupan dan sumber data

Seluruh analisis dalam laporan ini memakai kohort aktif yang sama dengan Overview dashboard dan
endpoint `GET /api/issue44/data`. Sumber primer adalah `data/raw/SurveyKosTobaNew.csv`; data yang
telah dinormalisasi ada di staging dan warehouse. Snapshot staging/warehouse historis tidak digunakan.

| Lapisan | Baris | Keterangan |
|---|---:|---|
| Raw `SurveyKosTobaNew.csv` | 594 | 35 kolom; tidak diubah oleh analisis |
| Staging `survey_clean_v1.csv` | 569 | 109 kolom; 557 sel kosong, semuanya `rejection_reason` pada accepted |
| Accepted (`accepted_for_analysis = 1`) | 557 | Satu kohort analisis untuk semua hasil di bawah |
| Rejected (`accepted_for_analysis = 0`) | 12 | Memiliki alasan penolakan pada staging |
| Warehouse `fact_sewa_kos` | 557 | Seluruh baris fact berstatus accepted |
| Model-ready (`model_ready = 1`) | 523 | Subset untuk kesiapan pemodelan, bukan kohort EDA |

Pipeline menstandarkan nama, membuang 1 baris entitas non-kos dan 24 baris kos duplikat sebelum
menghasilkan 569 baris staging. Pada staging akhir tidak ada duplikasi exact maupun logis.
Blank `rejection_reason` pada 557 baris accepted berarti tidak ada alasan penolakan dan bukan
missing yang tidak dijelaskan.
Sebanyak 12 baris ditolak oleh aturan domain; alasan baris dapat mencakup lebih dari satu kondisi.
Harga tahunan dinyatakan sebagai ekuivalen bulanan pada `harga_bulanan_norm`. Statistik deskriptif
tidak menghapus 27 baris yang ditandai sebagai kandidat anomali IQR; nilai tersebut tetap bagian
dari kohort accepted.

## Distribusi harga sewa

Semua 557 baris accepted memiliki harga bulanan normalisasi yang valid.

| Statistik | Nilai |
|---|---:|
| Mean | Rp688.833 |
| Median | Rp675.000 |
| Q1 | Rp550.000 |
| Q3 | Rp800.000 |
| Minimum | Rp166.667 |
| Maksimum | Rp1.550.000 |
| Batas kandidat anomali IQR | Rp175.000 - Rp1.175.000 |

Mean sedikit di atas median, sejalan dengan distribusi yang memiliki ekor pada harga tinggi.
Median dan rentang antarkuartil digunakan sebagai ringkasan utama karena tidak terlalu dipengaruhi
oleh nilai ekstrem.

## Tarif berdasarkan kecamatan

| Kecamatan | n | Median (Rp/bulan) | Mean (Rp/bulan) |
|---|---:|---:|---:|
| Balige | 221 | 725.000 | 753.756 |
| Laguboti | 143 | 725.000 | 737.005 |
| Ajibata | 28 | 725.000 | 778.720 |
| Porsea | 33 | 625.000 | 639.268 |
| Tampahan | 9 | 600.000 | 614.352 |
| Parmaksian | 9 | 600.000 | 596.759 |
| Siantar Narumonda | 11 | 600.000 | 595.455 |
| Pintu Pohan Meranti | 5 | 550.000 | 586.667 |
| Silaen | 18 | 550.000 | 561.574 |
| Uluan | 7 | 550.000 | 528.571 |
| Nassau | 7 | 550.000 | 514.286 |
| Lumban Julu | 10 | 500.000 | 517.500 |
| Bonatua Lunasi | 6 | 525.000 | 510.417 |
| Sigumpar | 9 | 475.000 | 493.056 |
| Borbor | 25 | 425.000 | 459.500 |
| Habinsaran | 16 | 362.500 | 428.385 |

Balige dan Laguboti menyumbang 364 dari 557 observasi. Ringkasan keseluruhan karena itu lebih
dipengaruhi dua kecamatan tersebut. Perbedaan median antarkecamatan bersifat deskriptif dan tidak
membuktikan pengaruh kausal lokasi.

## Hierarki kecamatan dan desa/kelurahan

Pengelompokan dilakukan berdasarkan pasangan `(kecamatan, desa_kelurahan)` agar nama desa yang
sama di kecamatan berbeda tidak digabung. Terdapat 122 pasangan dan 120 nama desa/kelurahan;
ukuran kelompok berkisar 1-73 observasi. Sebanyak 93 pasangan memiliki kurang dari 5 observasi
dan 110 memiliki kurang dari 10, sehingga statistik kelompok kecil perlu dibaca dengan hati-hati.

| Kecamatan | Desa/kelurahan | n | Median (Rp/bulan) | Mean (Rp/bulan) |
|---|---|---:|---:|---:|
| Laguboti | Sitoluama | 73 | 775.000 | 799.600 |
| Balige | Pardede Onan | 47 | 850.000 | 852.571 |
| Balige | Soposurung | 32 | 837.500 | 855.156 |
| Laguboti | Pintu Bosi | 26 | 650.000 | 632.372 |
| Balige | Balige III | 21 | 675.000 | 668.056 |
| Balige | Sangkar Nihuta | 16 | 662.500 | 683.854 |
| Balige | Balige I | 15 | 700.000 | 776.000 |
| Balige | Balige II | 15 | 650.000 | 603.333 |
| Laguboti | Pasar Laguboti | 13 | 900.000 | 919.231 |
| Balige | Napitupulu Bagasan | 13 | 700.000 | 701.923 |
| Ajibata | Pardamean Ajibata | 12 | 862.500 | 933.681 |
| Balige | Lumban Dolok Haume Bange | 11 | 575.000 | 586.364 |

Notebook menghitung tabel lengkap untuk seluruh pasangan dan menampilkan hierarki median harga
menurut kecamatan lalu desa/kelurahan. Desa dengan sampel besar tidak serta-merta mewakili seluruh
wilayah; interpretasi tetap dibatasi cakupan dan keterwakilan survei.

## Karakteristik penghuni

| Kategori penghuni | n | Median (Rp/bulan) | Mean (Rp/bulan) |
|---|---:|---:|---:|
| Putra | 145 | 575.000 | 587.902 |
| Putri | 154 | 700.000 | 696.742 |
| Campur | 258 | 700.000 | 740.837 |

Median kategori Putri dan Campur lebih tinggi daripada Putra pada sampel ini. Perbandingan tidak
mengendalikan perbedaan luas kamar, fasilitas, kontrak, dan konsentrasi lokasi; hasilnya bukan
estimasi efek kategori penghuni.

## Luas kamar dan kategori lantai

Luas kamar memiliki median 12 m2, mean 11,62 m2, Q1 9 m2, dan Q3 13 m2. Pengelompokan luas
untuk membandingkan tarif menghasilkan:

| Luas kamar | n | Median (Rp/bulan) | Mean (Rp/bulan) |
|---|---:|---:|---:|
| <= 8 m2 | 67 | 475.000 | 488.532 |
| > 8-12 m2 | 320 | 625.000 | 641.784 |
| > 12-16 m2 | 145 | 825.000 | 841.540 |
| > 16-24 m2 | 19 | 958.333 | 1.019.517 |
| > 24-36 m2 | 6 | 683.334 | 697.222 |

| Kategori lantai | n | Median (Rp/bulan) | Mean (Rp/bulan) |
|---|---:|---:|---:|
| 1 | 389 | 625.000 | 649.503 |
| 2 | 166 | 750.000 | 781.667 |
| 3 | 1 | 666.667 | 666.667 |
| 4 | 1 | 600.000 | 600.000 |

Visualisasi median lantai hanya menampilkan kategori dengan sedikitnya 2 observasi, sehingga
kategori 3 dan 4 tidak digambar dan jumlah observasinya dicatat sebagai kategori yang
disembunyikan. Perbedaan tarif antarlantai dan kelompok luas adalah asosiasi sampel, bukan sebab
akibat.

## Periode sewa

Harga tahunan telah dinormalisasi menjadi ekuivalen per bulan sebelum dibandingkan.

| Periode sewa | n | Median (Rp/bulan) | Mean (Rp/bulan) |
|---|---:|---:|---:|
| Per bulan | 473 | 700.000 | 701.490 |
| Per tahun | 84 | 625.000 | 617.560 |

Median yang berbeda tidak membuktikan bahwa kontrak tahunan menyebabkan potongan harga, karena
karakteristik unit dan lokasinya tidak dikontrol.

## Fasilitas dan aksesibilitas

Perbandingan deskriptif median tarif pada sebagian variabel fasilitas:

| Variabel | Kelompok | n | Median (Rp/bulan) |
|---|---|---:|---:|
| AC | Ada | 32 | 1.204.167 |
| AC | Tidak ada | 525 | 650.000 |
| Wi-Fi | Ada | 389 | 725.000 |
| Wi-Fi | Tidak ada | 168 | 525.000 |
| Kamar mandi | Dalam | 490 | 700.000 |
| Kamar mandi | Luar | 67 | 500.000 |
| Keamanan | Penjaga & CCTV | 68 | 850.000 |
| Keamanan | Penjaga/Satpam | 77 | 775.000 |
| Keamanan | CCTV | 163 | 666.667 |
| Keamanan | Tidak Ada | 249 | 575.000 |

### Uji statistik jumlah dan jenis fasilitas kamar

Analisis menggunakan 557 baris `accepted_for_analysis = 1`. Pemeriksaan menemukan 0 nilai kosong,
0 nilai tidak valid, dan 0 ketidaksesuaian antara `jumlah_fasilitas` dan jumlah indikatornya.
Sebanyak 19 indikator fasilitas kamar/kamar mandi membentuk `jumlah_fasilitas`; Wi-Fi diuji
terpisah karena tersedia sebagai fitur fasilitas, tetapi tidak termasuk dalam hitungan 19 indikator.
Harga yang dibandingkan adalah `harga_bulanan_norm` dalam Rp/bulan.

Korelasi Spearman antara jumlah fasilitas dan harga menghasilkan **ρ = 0,6361, p = 1,70 × 10⁻⁶⁴,
n = 557**. Hubungannya positif, kuat, dan signifikan secara statistik pada α = 0,05: kos dengan
jumlah fasilitas lebih banyak cenderung memiliki tarif bulanan lebih tinggi pada sampel ini.
Korelasi menunjukkan asosiasi peringkat, bukan bahwa penambahan fasilitas menyebabkan kenaikan
harga.

Setiap fasilitas dibandingkan antara kelompok ada dan tidak ada memakai uji Mann-Whitney U dua sisi.
Karena ada 20 pengujian, nilai p dikoreksi dengan prosedur Benjamini-Hochberg (BH); signifikansi
ditentukan dari q-BH < 0,05. Kolom `Δ median` adalah median kelompok ada dikurangi median kelompok
tidak ada. Nilai U dihitung dengan kelompok fasilitas ada sebagai kelompok pertama.
Ukuran efek rank-biserial positif berarti peringkat harga pada kelompok ada cenderung lebih tinggi;
besarannya menunjukkan arah/kekuatan perbedaan peringkat, bukan selisih rupiah.

| Fasilitas | n ada/tidak | Median ada (Rp) | Median tidak (Rp) | Δ median (Rp) | Rank-biserial | U | p | q-BH |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Pemanas air | 21/536 | 1.350.000 | 666.667 | +683.333 | +0,981 | 11.149 | 2,2e-14 | 4,4e-14 |
| AC | 32/525 | 1.204.167 | 650.000 | +554.167 | +0,932 | 16.232,5 | 7,4e-19 | 2,5e-18 |
| Shower | 126/431 | 850.000 | 625.000 | +225.000 | +0,775 | 48.201,5 | 4,1e-40 | 4,1e-39 |
| Wi-Fi | 389/168 | 725.000 | 525.000 | +200.000 | +0,707 | 55.775,5 | 3,8e-40 | 4,1e-39 |
| Televisi | 45/512 | 975.000 | 650.000 | +325.000 | +0,666 | 19.187 | 1,2e-13 | 2,2e-13 |
| Kamar mandi dalam | 490/67 | 700.000 | 500.000 | +200.000 | +0,657 | 27.196 | 2,5e-18 | 7,1e-18 |
| Dipan | 379/178 | 725.000 | 550.000 | +175.000 | +0,559 | 52.586,5 | 1,7e-26 | 1,1e-25 |
| Lemari | 461/96 | 700.000 | 500.000 | +200.000 | +0,501 | 33.204,5 | 1,1e-14 | 2,4e-14 |
| Kulkas pribadi | 21/536 | 1.050.000 | 675.000 | +375.000 | +0,498 | 8.428 | 1,1e-4 | 1,2e-4 |
| Kloset duduk | 106/451 | 818.750 | 650.000 | +168.750 | +0,497 | 35.786,5 | 1,5e-15 | 3,7e-15 |
| Kasur | 513/44 | 675.000 | 462.500 | +212.500 | +0,492 | 16.840 | 5,8e-8 | 8,4e-8 |
| Cermin | 242/315 | 750.000 | 600.000 | +150.000 | +0,490 | 56.790 | 3,2e-23 | 1,6e-22 |
| Rak sepatu | 182/375 | 775.000 | 625.000 | +150.000 | +0,467 | 50.045 | 3,7e-19 | 1,5e-18 |
| Bak mandi | 466/91 | 650.000 | 750.000 | -100.000 | -0,313 | 14.566 | 2,2e-6 | 2,8e-6 |
| Gantungan baju | 260/297 | 725.000 | 625.000 | +100.000 | +0,310 | 50.569 | 2,7e-10 | 4,5e-10 |
| Meja belajar | 419/138 | 700.000 | 600.000 | +100.000 | +0,307 | 37.796,5 | 5,8e-8 | 8,4e-8 |
| Gorden | 394/163 | 700.000 | 600.000 | +100.000 | +0,285 | 41.275 | 1,1e-7 | 1,5e-7 |
| Ventilasi | 459/98 | 687.500 | 600.000 | +87.500 | +0,284 | 28.877 | 9,9e-6 | 1,2e-5 |
| Gayung | 493/64 | 666.667 | 704.167 | -37.500 | -0,220 | 12.305 | 0,0041 | 0,0041 |
| Kloset jongkok | 214/343 | 625.000 | 700.000 | -75.000 | -0,190 | 29.714,5 | 1,5e-4 | 1,6e-4 |

Semua **20 dari 20** perbandingan tetap signifikan setelah koreksi BH. Efek rank-biserial paling
kuat terlihat pada pemanas air (0,981); selisih median absolut terbesarnya juga pada pemanas air,
sekitar Rp683.333/bulan. Perbandingan AC menunjukkan median Rp1.204.167 saat tersedia dan
Rp650.000 saat tidak tersedia (selisih Rp554.167/bulan). Wi-Fi dan kamar mandi dalam masing-masing
memiliki selisih median Rp200.000/bulan. Sebaliknya, median kelompok dengan bak mandi, gayung, dan
kloset jongkok lebih rendah. Uji Mann-Whitney membandingkan peringkat/distribusi kelompok; median
di tabel adalah ringkasan deskriptif dan bukan ukuran tunggal yang diuji secara langsung.

Temuan ini menggambarkan bahwa pada survei kos Kabupaten Toba, jumlah fasilitas yang lebih banyak
serta beberapa fasilitas tertentu berasosiasi dengan tarif yang lebih tinggi. Perbedaan tidak
membuktikan fasilitas tersebut menyebabkan tarif naik atau turun: analisis satu per satu ini tidak
mengendalikan luas kamar, kecamatan, periode sewa, maupun kombinasi fasilitas lain. Kelompok
pemanas air, kulkas pribadi, dan AC juga relatif kecil (masing-masing n ada 21, 21, dan 32), sehingga
estimasi kelompok tersebut perlu dibaca dengan hati-hati.

Visualisasi gabungan tersedia di
[`reports/figures/why-happened/01_pengaruh_fasilitas_kamar.png`](../reports/figures/why-happened/01_pengaruh_fasilitas_kamar.png);
hasil lengkap dan dapat direproduksi disimpan di
[`reports/figures/why-happened/01_pengaruh_fasilitas_kamar.json`](../reports/figures/why-happened/01_pengaruh_fasilitas_kamar.json).
Jalankan `python reports/analisis_pengaruh_fasilitas.py` untuk mengulang analisis.

Korelasi peringkat Spearman harga dengan jarak menunjukkan hubungan yang bervariasi dan umumnya
lemah:

| Variabel jarak (meter) | Spearman rho |
|---|---:|
| Kampus/sekolah/tempat kerja | -0,0421 |
| Pasar/minimarket | 0,1405 |
| Fasilitas kesehatan | 0,1827 |
| Tempat ibadah | -0,0421 |
| Laundry | 0,0120 |
| Pusat kota | 0,1230 |
| Jalan raya | -0,2476 |

Korelasi ini tidak menunjukkan sebab-akibat dan dapat dipengaruhi klaster wilayah serta
karakteristik kos lainnya.

## Kesimpulan dan batasan

1. Median harga bulanan kohort accepted adalah Rp675.000; 50% observasi berada antara Rp550.000
   dan Rp800.000.
2. Observasi terkonsentrasi di Balige dan Laguboti; hasil agregat tidak menggambarkan semua
   kecamatan secara merata.
3. Tarif median berbeda menurut kategori penghuni, ukuran kamar, lantai, periode sewa, dan
   fasilitas, tetapi perbandingan ini tidak mengontrol faktor perancu.
4. Banyak pasangan kecamatan-desa dan kategori lantai memiliki sampel kecil. Median kategori
   lantai dengan n < 2 sengaja tidak ditampilkan pada grafik.
5. Hasil merupakan EDA deskriptif atas 557 baris accepted, bukan estimasi kausal dan bukan
   jaminan keterwakilan seluruh kos di Kabupaten Toba.

Untuk reproduksi, jalankan seluruh sel pada `notebooks/02_eda_survey.ipynb`. Notebook membaca
staging dan warehouse aktif, memverifikasi jumlah serta identitas unit, dan tidak mengubah CSV
mentah, staging, maupun database.
