# Analisis Hubungan Keamanan, Parkir, dan Akses 24 Jam terhadap Tarif Kos

**Kontributor Analisis (`#47`, PR `#156`):** `@intansrg30`  
**Penyelarasan Kebijakan Privasi `#42` & Konsistensi Koreksi Berganda:** `@esthefanysipahutar`  

Issue `#47` — analisis eksploratif; perbedaan tarif tidak membuktikan hubungan sebab-akibat.

> **Kebijakan Privasi (`#42`):** Seluruh angka tarif publik (rata-rata dan median) pada tabel di bawah ini dibulatkan ke kelipatan **Rp5.000** dengan ukuran setiap kelompok `n >= 10` (tanpa komplemen `< 10` pada total `n = 557`). Angka eksak sebelum pembulatan disimpan hanya pada artefak internal non-publik.



## Data dan metode



- **Sumber data:** `data/staging/survey_clean_v1.csv`.

- **Notebook analisis:** `notebooks/02_eda_survey.ipynb`.

- **Populasi analisis:** 557 baris dengan `accepted_for_analysis = 1`.

- **Target:** `harga_bulanan_norm` (Rupiah per bulan).

- **Variabel keamanan:** penjaga, CCTV, serta kombinasi penjaga dan CCTV.

- **Variabel parkir:** ketersediaan parkir mobil dan parkir motor.

- **Variabel akses:** akses bebas 24 jam atau adanya batas jam malam.



Analisis dilakukan dengan membandingkan median dan rata-rata tarif (dibulatkan ke Rp5.000 untuk publikasi sesuai `#42`) pada setiap kelompok. Uji Kruskal-Wallis digunakan untuk membandingkan distribusi tarif pada lebih dari dua kelompok keamanan. Uji Mann-Whitney U digunakan untuk membandingkan dua kelompok dan pengujian berpasangan antarkategori keamanan. **Koreksi Holm-Bonferroni** digunakan pada laporan `#47` ini untuk mengendalikan *family-wise error rate* (FWER) akibat pengujian berganda dalam domain keamanan/parkir/jam malam.

> **Perbedaan Koreksi Holm vs Benjamini-Hochberg (BH):** Laporan terpisah `@intansrg30` ini menggunakan **koreksi Holm-Bonferroni (FWER)** yang lebih konservatif untuk 6 uji berpasangan keamanan dan 5 uji biner `#47`. Sementara itu, laporan konsolidasi lintas domain [`docs/laporan-diagnostik-why-happened.md`](laporan-diagnostik-why-happened.md) (`#34`, `#20`) menggunakan **koreksi Benjamini-Hochberg (`q_BH`, FDR)** untuk mengendalikan proporsi temuan palsu di seluruh kumpulan uji lintas fasilitas, ruang, keamanan, dan jarak. Kedua metode menghasilkan kesimpulan yang konsisten (`p_Holm < 0,001` dan `q_BH < 0,001`).



Seluruh hasil merupakan analisis hubungan statistik pada data survei, bukan pengukuran pengaruh kausal.



## Hubungan kategori keamanan dengan tarif kos



Keamanan dikelompokkan menjadi empat kategori, yaitu tidak ada keamanan, CCTV, penjaga, serta kombinasi penjaga dan CCTV.



| Kategori keamanan | n | Rata-rata tarif (bulat Rp5.000) | Median tarif (bulat Rp5.000) |
|---|---:|---:|---:|
| Tidak Ada | 249 | Rp580.000 | Rp575.000 |
| CCTV | 163 | Rp705.000 | Rp665.000 |
| Penjaga | 77 | Rp790.000 | Rp775.000 |
| Penjaga + CCTV | 68 | Rp940.000 | Rp850.000 |



Kelompok dengan penjaga dan CCTV memiliki median tarif tertinggi, yaitu Rp850.000 per bulan. Sementara itu, kelompok tanpa fasilitas keamanan memiliki median terendah, yaitu Rp575.000 per bulan.



### Uji Kruskal-Wallis



Hasil pengujian menunjukkan:



- H-statistic: 180,902012

- p-value: 5,632097 × 10⁻³⁹

- Jumlah observasi: 557

- Jumlah kelompok: 4



Nilai p lebih kecil dari 0,05. Dengan demikian, terdapat perbedaan distribusi tarif yang signifikan secara statistik di antara kategori keamanan.



### Uji perbandingan berpasangan



Pengujian Mann-Whitney U dilanjutkan dengan koreksi Holm. Keenam pasangan kategori keamanan menunjukkan perbedaan yang signifikan setelah koreksi.



| Perbandingan | U-statistic | p-value setelah Holm |

|---|---:|---:|

| Tidak Ada vs CCTV | 12.339,0 | 4,768180e-11 |

| Tidak Ada vs Penjaga | 2.701,5 | 7,678831e-21 |

| Tidak Ada vs Penjaga + CCTV | 1.482,5 | 1,057466e-24 |

| CCTV vs Penjaga | 3.944,5 | 6,653814e-06 |

| CCTV vs Penjaga + CCTV | 2.286,0 | 7,466732e-12 |

| Penjaga vs Penjaga + CCTV | 1.655,0 | 1,323910e-04 |



Hasil tersebut menunjukkan bahwa distribusi tarif berbeda secara statistik pada seluruh pasangan kategori keamanan yang diuji.



## Hubungan ketersediaan fasilitas dengan tarif kos



Selain kategori keamanan, dilakukan perbandingan tarif berdasarkan ketersediaan penjaga, CCTV, parkir mobil, parkir motor, dan akses 24 jam.



| Variabel | Kelompok | n | Rata-rata tarif (bulat Rp5.000) | Median tarif (bulat Rp5.000) |
|---|---|---:|---:|---:|
| Penjaga | Tidak tersedia | 412 | Rp630.000 | Rp600.000 |
| Penjaga | Tersedia | 145 | Rp860.000 | Rp825.000 |
| CCTV | Tidak tersedia | 326 | Rp630.000 | Rp625.000 |
| CCTV | Tersedia | 231 | Rp770.000 | Rp725.000 |
| Parkir mobil | Tidak tersedia | 205 | Rp580.000 | Rp585.000 |
| Parkir mobil | Tersedia | 352 | Rp750.000 | Rp725.000 |
| Parkir motor | Tidak tersedia | 72 | Rp495.000 | Rp500.000 |
| Parkir motor | Tersedia | 485 | Rp720.000 | Rp700.000 |
| Akses 24 jam | Ada batas jam malam | 206 | Rp630.000 | Rp625.000 |
| Akses 24 jam | Bebas 24 jam | 351 | Rp720.000 | Rp700.000 |



Secara deskriptif, kelompok yang memiliki penjaga, CCTV, parkir mobil, parkir motor, dan akses bebas 24 jam mempunyai median tarif lebih tinggi dibandingkan kelompok pembandingnya.



### Uji Mann-Whitney U



Mann-Whitney U digunakan untuk menguji perbedaan distribusi tarif pada masing-masing variabel biner.



| Variabel | U-statistic | Hasil setelah koreksi Holm |

|---|---:|---|

| Penjaga | 49.325,5 | Signifikan |

| CCTV | 51.223,0 | Signifikan |

| Parkir mobil | 54.421,5 | Signifikan |

| Parkir motor | 29.715,0 | Signifikan |

| Akses 24 jam | 44.682,0 | Signifikan |



Kelima pengujian menunjukkan nilai p setelah koreksi Holm di bawah 0,001. Artinya, terdapat perbedaan distribusi tarif yang signifikan secara statistik pada setiap perbandingan fasilitas tersebut.



## Visualisasi hasil



Visualisasi agregat publik perbandingan keamanan, parkir, dan jam malam (`#42`) tersedia pada:

`reports/figures/why-happened/public/03_keamanan_parkir_jam_malam_agregat.png`



Grafik digunakan untuk memperlihatkan perbedaan tarif berdasarkan kategori keamanan dan ketersediaan fasilitas parkir.



## Interpretasi dan temuan



Berdasarkan hasil analisis, beberapa temuan dapat disimpulkan:



1\. Kos dengan kombinasi penjaga dan CCTV memiliki median tarif tertinggi di antara empat kategori keamanan.

2\. Ketersediaan penjaga dan CCTV berhubungan dengan perbedaan distribusi tarif yang signifikan.

3\. Kos dengan fasilitas parkir mobil dan motor memiliki median tarif lebih tinggi dibandingkan kelompok yang tidak menyediakan fasilitas tersebut.

4\. Kos dengan akses bebas 24 jam memiliki median tarif lebih tinggi dibandingkan kos yang menerapkan batas jam malam.

5\. Seluruh perbandingan fasilitas biner yang diuji tetap signifikan setelah koreksi Holm.



Temuan ini menunjukkan bahwa aspek keamanan, fasilitas parkir, dan fleksibilitas akses merupakan karakteristik yang berkaitan dengan variasi tarif kos dalam data survei.



## Batasan analisis



Hasil analisis perlu dibaca dengan memperhatikan beberapa batasan:



- Data berasal dari survei dan belum tentu mewakili seluruh kos di Kabupaten Toba.

- Jumlah observasi setiap kelompok berbeda, terutama pada kategori penjaga dan kombinasi penjaga dengan CCTV.

- Perbedaan tarif belum mengendalikan faktor lain seperti luas kamar, lokasi, kondisi bangunan, dan fasilitas tambahan.

- Uji statistik menunjukkan perbedaan distribusi, bukan besarnya pengaruh kausal suatu fasilitas terhadap tarif.

- Hasil pengujian bergantung pada kualitas pencatatan dan pengelompokan fasilitas dalam dataset.



## Kesimpulan



Pada 557 observasi kos yang dianalisis, kategori keamanan, ketersediaan parkir, dan akses bebas 24 jam menunjukkan hubungan statistik yang signifikan dengan distribusi tarif sewa bulanan. Kelompok dengan fasilitas keamanan lebih lengkap, fasilitas parkir, dan akses bebas 24 jam cenderung memiliki median tarif lebih tinggi.



Hasil ini dapat digunakan sebagai bahan analisis diagnostik dalam memahami variasi harga kos. Namun, penentuan harga tetap perlu mempertimbangkan karakteristik lain dan tidak dapat didasarkan pada fasilitas tersebut saja.


