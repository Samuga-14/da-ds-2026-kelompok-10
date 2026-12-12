# Analisis Diagnostik Asosiasi Tarif Sewa Kos

## Cakupan dan cara membaca hasil

Laporan ini merangkum hasil analisis yang telah tersedia; tidak ada uji statistik baru
yang dihitung. Seluruh analisis memakai kohort **557 baris accepted**
(`accepted_for_analysis = 1`) dan target `harga_bulanan_norm` dalam Rupiah per bulan.
Dari alur data, 594 baris mentah menjadi 569 baris staging, termasuk 12 baris rejected.
Subset `model_ready = 523` tidak dipakai karena laporan ini bukan analisis pemodelan.
Harga sewa tahunan dibandingkan sebagai ekuivalen bulanan. Baris accepted yang ditandai
sebagai kandidat anomali tetap termasuk dalam ringkasan.

Untuk keluaran agregat, nilai Rupiah dibulatkan ke Rp5.000 sesuai kebijakan akses data.
Kelompok publik dijaga sekurang-kurangnya 10 observasi dan kategori kecil digabung bila
perlu untuk mencegah pengungkapan komplemen. Angka dan p-value yang disebut di bawah
berasal dari hasil tercatat pada sumber yang dirujuk, bukan estimasi sebab-akibat.

| Ringkasan tarif accepted | Nilai |
|---|---:|
| N | 557 |
| Median | Rp675.000/bulan |
| Rata-rata (dibulatkan) | Rp690.000/bulan |
| Q1–Q3 | Rp550.000–Rp800.000/bulan |
| Rentang teramati, dibulatkan ke Rp5.000 | Rp165.000–Rp1.550.000/bulan |

## 1. Mengapa harga sewa berbeda antarunit?

Data menunjukkan variasi tarif beriringan dengan beberapa karakteristik unit dan lokasi:
kelengkapan fasilitas, luas kamar, jumlah lantai, keamanan, parkir, aturan akses, dan jarak
ke tujuan. Ini adalah ringkasan asosiasi dan perbedaan kelompok satu per satu; analisis yang
dirujuk tidak mengendalikan seluruh karakteristik tersebut secara bersamaan. Karena itu,
hasil belum dapat memisahkan kontribusi independen masing-masing faktor.

Konsentrasi lokasi juga penting saat membaca ringkasan: Balige memiliki 221 observasi dan
Laguboti 143, atau 364 dari 557 observasi. Median tarif keduanya Rp725.000/bulan pada
ringkasan kecamatan. Angka ini menjelaskan komposisi sampel, bukan bukti bahwa lokasi
tertentu menyebabkan tarif lebih tinggi. Sumber: [laporan EDA](laporan-eda.md).

## 2. Bagaimana hubungan fasilitas kamar dengan harga?

Pada 557 observasi, jumlah 19 indikator fasilitas kamar dan kamar mandi memiliki korelasi
peringkat Spearman positif dengan tarif (`rho = 0,6361`, `p = 1,70e-64`, `N = 557`).
Wi-Fi diuji terpisah dari hitungan 19 indikator. Untuk 20 perbandingan fasilitas ada/tidak
ada, digunakan uji Mann–Whitney U dua sisi dengan koreksi Benjamini–Hochberg (BH); seluruh
20 perbandingan tercatat signifikan pada `q_BH < 0,05`.

Contoh perbandingan dengan kedua kelompok berukuran sedikitnya 10:

| Fasilitas | N ada/tidak ada | Median ada | Median tidak ada | Selisih median | U Mann–Whitney | p nominal | q-BH |
|---|---:|---:|---:|---:|---:|---:|---:|
| Pemanas air | 21/536 | Rp1.350.000 | Rp665.000 | +Rp685.000 | 11.149 | 2,22e-14 | 4,43e-14 |
| AC | 32/525 | Rp1.205.000 | Rp650.000 | +Rp555.000 | 16.232,5 | 7,38e-19 | 2,46e-18 |
| Wi-Fi | 389/168 | Rp725.000 | Rp525.000 | +Rp200.000 | 55.775,5 | 3,82e-40 | 4,11e-39 |
| Kamar mandi dalam | 490/67 | Rp700.000 | Rp500.000 | +Rp200.000 | 27.196 | 2,48e-18 | 7,09e-18 |

Nilai Rupiah pada tabel dibulatkan ke Rp5.000. Uji Mann–Whitney membandingkan peringkat
atau distribusi dua kelompok, bukan menguji selisih median secara langsung. Hasilnya
menunjukkan asosiasi/perbedaan kelompok; fasilitas tidak dapat dinyatakan menyebabkan
tarif naik. Kelompok AC dan pemanas air lebih kecil dibandingkan kelompok fasilitas
umum, sehingga estimasinya lebih tidak pasti. Sumber: [laporan EDA](laporan-eda.md)
dan [ringkasan statistik fasilitas](../reports/figures/why-happened/01_pengaruh_fasilitas_kamar.json).

Visual agregat median fasilitas yang tersedia:
[perbandingan median tarif berdasarkan fasilitas](../reports/figures/issue-15/04_fasilitas_vs_harga.png).

## 3. Bagaimana hubungan luas kamar dan jumlah lantai dengan harga?

### Luas kamar

Korelasi luas kamar dengan tarif positif pada dua ukuran yang telah dihitung: Spearman
`rho = 0,5940` (`p = 2,08e-54`, `N = 557`) dan Pearson `r = 0,4924`
(`p = 2,37e-35`, `N = 557`). Spearman merangkum asosiasi monotonik; Pearson merangkum
asosiasi linear. Keduanya bukan ukuran pengaruh kausal.

Median tarif meningkat pada kelompok luas yang cukup terwakili. Kelas ekor atas digabung
menjadi `>16 m²` agar tidak menerbitkan kategori kecil. Pengelompokan terlindungi dan
hasil uji lantai di bawah ini mengikuti revisi agregasi pada
[PR #157](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/157), yang telah
merged ke `develop` (commit `0cf0a8b`). Angka tersebut diverifikasi pada laporan
diagnostik terintegrasi di `origin/develop`; laporan sumber itu belum ada pada checkout
`develop-2`.

| Luas kamar | N | Median tarif/bulan |
|---|---:|---:|
| ? 8 m² | 67 | Rp475.000 |
| >8–12 m² | 320 | Rp625.000 |
| >12–16 m² | 145 | Rp825.000 |
| >16 m² | 25 | Rp875.000 |

### Jumlah lantai

Untuk menghindari pelaporan kategori lantai yang sangat kecil secara terpisah, perbandingan
menggabungkan lantai 2 ke atas. Pada seluruh 557 observasi, uji Mann–Whitney U antara
lantai 1 dan lantai ? 2 menghasilkan `U = 19.279,5` dan `p = 1,46e-14`. Median
lantai 1 adalah Rp625.000/bulan (`N = 389`); median gabungan lantai ? 2 adalah
Rp750.000/bulan (`N = 168`). Hasil ini merupakan perbedaan distribusi tarif dalam sampel,
bukan bukti bahwa penambahan lantai mengubah harga.

Sebagai jejak metode, notebook EDA juga memuat uji Kruskal–Wallis untuk empat kategori
lantai asal (`H = 60,548521`, `p = 4,487975e-13`, `N = 557`). Ini uji omnibus yang
berbeda dari Mann–Whitney U pada dua kelompok terlindungi di atas, bukan pengujian kedua
atas pasangan yang sama. Karena kategori asal mencakup kelompok sangat kecil, laporan
publik menggunakan hasil kelompok gabungan dari PR #157; statistik notebook dicatat untuk
rekonsiliasi, bukan untuk menafsirkan kategori kecil.

Grafik ruang/lantai yang tersedia di repository memuat titik observasi individual dan
kategori berukuran sangat kecil; karena itu grafik tersebut tidak ditautkan sebagai visual
publik dalam laporan ini. Visual agregat korelasi fitur yang tersedia adalah
[heatmap korelasi Pearson](../reports/figures/correlation/01_heatmap_nxn.png).

## 4. Bagaimana hubungan keamanan, parkir, aksesibilitas, dan fasilitas pendukung dengan harga?

### Keamanan

Perbedaan distribusi tarif di antara empat kategori keamanan diuji dengan Kruskal–Wallis:
`H = 180,902012`, `p = 5,632097e-39`, `N = 557`. Median tertinggi secara deskriptif
terdapat pada kelompok penjaga dan CCTV, sedangkan median terendah pada kelompok tanpa
keamanan.

| Kategori keamanan | N | Median tarif/bulan |
|---|---:|---:|
| Tidak ada | 249 | Rp575.000 |
| CCTV | 163 | Rp665.000 |
| Penjaga/satpam | 77 | Rp775.000 |
| Penjaga dan CCTV | 68 | Rp850.000 |

Enam perbandingan berpasangan Mann–Whitney U dengan koreksi Holm tercatat signifikan;
rentang `p_Holm` adalah 1,06e-24 hingga 1,32e-04. Koreksi Holm pada laporan keamanan
berbeda dari koreksi BH yang dipakai dalam analisis fasilitas.

### Parkir dan akses 24 jam

Laporan keamanan membandingkan tiap variabel biner pada total `N = 557` dengan satu uji
Mann–Whitney U. Setiap baris berikut adalah satu pengujian; pasangan N dan median
ditampilkan bersama agar statistik U dan p-value tidak terbaca sebagai pengujian terpisah.
Nilai Rupiah dibulatkan ke Rp5.000.

| Variabel | N tersedia/tidak tersedia | Median tersedia/tidak tersedia | U Mann–Whitney | p setelah Holm |
|---|---:|---:|---:|---:|
| Parkir mobil | 352/205 | Rp725.000/Rp585.000 | 54.421,5 | <0,001 |
| Parkir motor | 485/72 | Rp700.000/Rp500.000 | 29.715 | <0,001 |
| Akses 24 jam | 351/206 | Rp700.000/Rp625.000 | 44.682 | <0,001 |

Median yang berbeda tidak membuktikan bahwa parkir atau kebijakan akses menyebabkan
perbedaan tarif. N kelompok parkir motor tanpa fasilitas lebih kecil daripada kelompok
tersedia; hasil kelompok yang lebih kecil perlu dibaca dengan kehati-hatian.

### Aksesibilitas jarak

Korelasi Spearman dihitung secara terpisah untuk tujuh jarak pada 557 pasangan valid.
Nilai p pada sumber adalah nominal dan belum dikoreksi untuk tujuh pengujian.

| Tujuan jarak | N | Median jarak | rho Spearman | p nominal |
|---|---:|---:|---:|---:|
| Jalan raya utama | 557 | 50 m | -0,2476 | 3,15399e-09 |
| Tempat ibadah | 557 | 400 m | -0,0421 | 0,320883 |
| Kampus/sekolah/tempat kerja | 557 | 500 m | -0,0421 | 0,321297 |
| Laundry | 557 | 300 m | +0,0120 | 0,777155 |
| Pusat kota | 557 | 700 m | +0,1230 | 0,00364661 |
| Pasar/minimarket | 557 | 600 m | +0,1405 | 0,000881944 |
| Fasilitas kesehatan | 557 | 1.000 m | +0,1827 | 1,43151e-05 |

Hubungan jarak umumnya lemah. Korelasi positif untuk jarak ke pasar, pusat kota, dan
fasilitas kesehatan sensitif terhadap komposisi lokasi: pada pemeriksaan deskriptif
Sitoluama (`N = 73`, median tarif Rp775.000/bulan) dibanding lokasi lainnya (`N = 484`,
median Rp650.000/bulan), korelasi tersebut melemah ketika Sitoluama dikeluarkan. Ini
menunjukkan sensitivitas terhadap klaster lokasi, bukan penjelasan sebab-akibat.

Visual agregat yang sudah tersedia:
[korelasi Spearman tujuh jarak](../reports/figures/issue-30/01_korelasi_spearman_7_jarak_meter.png).
Grafik perbandingan klasifikasi jarak yang tersedia memuat beberapa kelas kecil dan tidak
ditautkan sebagai visual publik dalam laporan ini. Sumber metode, statistik, dan batasan:
[analisis jarak dan aksesibilitas](analisis-jarak-aksesibilitas.md).

Visual agregat keamanan, parkir, dan akses tersedia di
[perbandingan tarif menurut keamanan, parkir, dan akses 24 jam](../reports/figures/why-happened/03_keamanan_dan_parkir_vs_harga.png).
Untuk uji, tabel kelompok, dan batasan, lihat
[laporan keamanan, parkir, dan akses 24 jam](laporan-keamanan-parkir-akses-24-jam.md).

## 5. Keterbatasan analisis dan penggunaan hasil

- **Asosiasi bukan sebab-akibat.** Korelasi Spearman/Pearson menunjukkan hubungan antarvariabel;
  Kruskal–Wallis dan Mann–Whitney menguji perbedaan distribusi kelompok. Tidak satu pun
  mengisolasi efek kausal fasilitas, luas, lantai, keamanan, parkir, atau akses.
- **Perancu tidak dikendalikan bersama.** Analisis fasilitas dan kelompok dilakukan satu per
  satu, tanpa penyesuaian serentak untuk luas, lokasi, periode sewa, kualitas bangunan, dan
  karakteristik lain.
- **Ukuran kelompok tidak seimbang.** Estimasi pada kelompok yang lebih kecil, termasuk
  ketersediaan AC/pemanas air dan kategori parkir yang lebih jarang, lebih tidak pasti.
  Kategori sangat kecil digabung atau tidak ditafsirkan; angka kategori tersembunyi tidak
  dapat dipulihkan dari tabel laporan ini.
- **Lokasi terbatas.** Data mencatat kecamatan/desa dan tujuh jarak, bukan seluruh aspek
  kualitas mikro-lokasi. Sebagian jarak atau klasifikasi dapat dipengaruhi imputasi ETL.
  Balige dan Laguboti menyumbang 364 dari 557 observasi; korelasi jarak juga berubah saat
  klaster Sitoluama dikeluarkan.
- **Representativitas survei.** Kohort accepted adalah data survei, bukan bukti sampel acak
  yang mewakili semua unit kos di Kabupaten Toba. Pengulangan unit/properti dan
  pengelompokan geografis tidak disesuaikan dalam p-value yang dilaporkan.
- **Koreksi uji berganda berbeda.** Analisis fasilitas memakai BH; laporan keamanan
  menggunakan Holm untuk perbandingan yang dinyatakan di sana; p-value jarak pada laporan
  sumber belum dikoreksi. Nilai-nilai tersebut tidak boleh dibandingkan seolah-olah
  memakai satu prosedur koreksi yang sama.
- **Grafik lama dan privasi.** Grafik ruang/lantai memuat titik observasi dan kategori kecil;
  grafik klasifikasi jarak juga menampilkan kelas kecil. Keduanya hanya menjadi petunjuk
  audit dan bukan dasar interpretasi kelompok kecil. Laporan ini tidak menduplikasi atau
  mengubah aset grafik yang ada.

Gunakan hasil sebagai pembanding eksploratif untuk memahami rentang harga dan menyusun
pertanyaan lanjutan, bukan sebagai tarif baku, valuasi unit tertentu, atau rekomendasi
menaikkan harga. Sebelum memakai hasil untuk keputusan, cocokkan unit dengan lokasi,
ukuran, kondisi, fasilitas, dan periode sewa yang sebanding; jangan menganggap selisih
kelompok sebagai premi yang disebabkan satu fasilitas.

## Sumber dan visualisasi

- [Notebook EDA survei](../notebooks/02_eda_survey.ipynb) dan
  [laporan EDA](laporan-eda.md): kohort, deskriptif tarif, luas/lantai, fasilitas, serta
  korelasi jarak.
- [Analisis jarak dan aksesibilitas](analisis-jarak-aksesibilitas.md): tujuh jarak, p-value
  nominal, klasifikasi jarak, dan pemeriksaan sensitivitas Sitoluama.
- [Laporan keamanan, parkir, dan akses 24 jam](laporan-keamanan-parkir-akses-24-jam.md):
  kategori, uji Kruskal–Wallis/Mann–Whitney, dan koreksi Holm.
- [Ringkasan JSON uji fasilitas](../reports/figures/why-happened/01_pengaruh_fasilitas_kamar.json):
  audit kohort dan hasil Spearman/Mann–Whitney fasilitas.
- [Kebijakan publikasi dan hak akses](kebijakan-akses-data.md): perlindungan agregat dan
  batas publikasi kelompok kecil.
- [PR #157](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/157), merged ke
  `develop`: sumber pengelompokan terlindungi luas/lantai yang belum tersedia di checkout
  lokal `develop-2`.
