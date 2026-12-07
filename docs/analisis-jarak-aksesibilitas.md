# Analisis Hubungan Jarak dan Aksesibilitas terhadap Tarif Kos

Issue #30 / #20-B — analisis eksploratif; korelasi tidak membuktikan sebab-akibat.

- **Visualisasi interaktif:** [Korelasi Spearman](../reports/figures/issue-30/01_korelasi_spearman_7_jarak_meter.html) · [Perbandingan tarif](../reports/figures/issue-30/02_tarif_berdasarkan_klasifikasi_jarak.html)
- Grafik HTML memuat Plotly dari CDN; koneksi internet diperlukan saat membuka visualisasi.

## Data dan metode

- **Sumber:** `data/staging/survey_clean_v1.csv` (keluaran normalisasi proyek).
- **Populasi analisis:** tepat baris dengan `accepted_for_analysis = 1`, sebanyak **557** dari 569 baris staging.
- **Target bulanan:** `harga_bulanan_norm` (Rupiah per bulan).
- **Fitur jarak:** seluruh tujuh kolom `jarak_*_m` yang ada pada staging; satuan meter.
- Nilai target dikonversi numerik dan harus finite serta > 0; jarak harus finite serta >= 0. Nilai kosong, nonnumerik, tak hingga, dan di luar domain dikeluarkan hanya dari pasangan/perhitungan terkait, bukan mengganti flag valid.
- Spearman mengukur arah dan kekuatan hubungan monotonik. Nilai p adalah p nominal (belum dikoreksi untuk tujuh pengujian). Klasifikasi kekuatan bersifat deskriptif.
- **Pemeriksaan hitungan:** dokumen analisis sebelumnya menyebut 581 record; data staging dan quality JSON saat ini mengonfirmasi 557 accepted record (-24 dari angka terdahulu).

### Kualitas nilai numerik pada baris accepted

| Kolom | Valid numerik | Kosong | Tidak valid / di luar domain | Median | Rata-rata | SD | Min | Maks |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `harga_bulanan_norm` | 557 | 0 | 0 | Rp675.000 | Rp688.833 | Rp216.857 | Rp166.667 | Rp1.550.000 |
| `jarak_jalan_raya_m` (Jalan raya utama) | 557 | 0 | 0 | 50.0 m | 146.54 m | 334.95 m | 0.0 m | 5000.0 m |
| `jarak_tempat_ibadah_m` (Tempat ibadah) | 557 | 0 | 0 | 400.0 m | 442.57 m | 332.64 m | 10.0 m | 3500.0 m |
| `jarak_kampus_sekolah_tempatkerja_m` (Kampus / sekolah / tempat kerja) | 557 | 0 | 0 | 500.0 m | 679.78 m | 683.2 m | 30.0 m | 8000.0 m |
| `jarak_laundry_m` (Laundry) | 557 | 0 | 0 | 300.0 m | 358.3 m | 267.6 m | 30.0 m | 3000.0 m |
| `jarak_pusat_kota_m` (Pusat kota) | 557 | 0 | 0 | 700.0 m | 1341.56 m | 1669.06 m | 50.0 m | 12000.0 m |
| `jarak_pasar_minimarket_m` (Pasar / minimarket) | 557 | 0 | 0 | 600.0 m | 1089.86 m | 1164.56 m | 50.0 m | 8000.0 m |
| `jarak_fasilitas_kesehatan_m` (Fasilitas kesehatan) | 557 | 0 | 0 | 1000.0 m | 1433.48 m | 1227.49 m | 50.0 m | 8000.0 m |

## Korelasi Spearman

| Jarak | n pasangan | Median jarak (m) | ρ Spearman | p-value | Interpretasi arah dan signifikansi |
|---|---:|---:|---:|---:|---|
| `jarak_jalan_raya_m` (Jalan raya utama) | 557 | 50 | -0.2476 | 3.15399e-09 | Korelasi lemah; jarak yang lebih jauh cenderung terkait dengan tarif lebih rendah (atau jarak lebih dekat dengan tarif lebih tinggi); signifikan secara statistik pada ambang 0,05 (p belum dikoreksi). |
| `jarak_tempat_ibadah_m` (Tempat ibadah) | 557 | 400 | -0.0421 | 0.320883 | Korelasi sangat lemah; tidak menunjukkan pola monotonik yang berarti; tidak signifikan pada ambang 0,05. |
| `jarak_kampus_sekolah_tempatkerja_m` (Kampus / sekolah / tempat kerja) | 557 | 500 | -0.0421 | 0.321297 | Korelasi sangat lemah; tidak menunjukkan pola monotonik yang berarti; tidak signifikan pada ambang 0,05. |
| `jarak_laundry_m` (Laundry) | 557 | 300 | +0.0120 | 0.777155 | Korelasi sangat lemah; tidak menunjukkan pola monotonik yang berarti; tidak signifikan pada ambang 0,05. |
| `jarak_pusat_kota_m` (Pusat kota) | 557 | 700 | +0.1230 | 0.00364661 | Korelasi lemah; jarak yang lebih jauh cenderung terkait dengan tarif lebih tinggi; signifikan secara statistik pada ambang 0,05 (p belum dikoreksi). |
| `jarak_pasar_minimarket_m` (Pasar / minimarket) | 557 | 600 | +0.1405 | 0.000881944 | Korelasi lemah; jarak yang lebih jauh cenderung terkait dengan tarif lebih tinggi; signifikan secara statistik pada ambang 0,05 (p belum dikoreksi). |
| `jarak_fasilitas_kesehatan_m` (Fasilitas kesehatan) | 557 | 1,000 | +0.1827 | 1.43151e-05 | Korelasi lemah; jarak yang lebih jauh cenderung terkait dengan tarif lebih tinggi; signifikan secara statistik pada ambang 0,05 (p belum dikoreksi). |

[Buka grafik interaktif korelasi Spearman tujuh jarak dalam meter](../reports/figures/issue-30/01_korelasi_spearman_7_jarak_meter.html)

Korelasi negatif berarti jarak yang lebih jauh cenderung berpasangan dengan tarif lebih rendah; korelasi positif berarti jarak lebih jauh cenderung berpasangan dengan tarif lebih tinggi. Hubungan ini tidak mengisolasi pengaruh jarak dari lokasi, fasilitas, tipe penyewa, maupun faktor lain.

## Tarif menurut klasifikasi jarak

Setiap tabel menyajikan jumlah unit, median, rata-rata, dan rentang kuartil tarif pada empat klasifikasi. Kategori dengan nol sampel tetap dicantumkan sebagai `n=0`; data tanpa klasifikasi valid tidak masuk ke perbandingan kategori.

[Buka grafik interaktif perbandingan tarif menurut klasifikasi jarak untuk tujuh tujuan](../reports/figures/issue-30/02_tarif_berdasarkan_klasifikasi_jarak.html)

### Jalan raya utama (`klasifikasi_jarak_jalan_raya`)

| Klasifikasi | n | Median tarif | Rata-rata | Q1 | Q3 | Min | Maks |
|---|---:|---:|---:|---:|---:|---:|---:|
| Sangat Dekat (<= 500 m) | 535 | Rp675.000 | Rp689.900 | Rp550.000 | Rp800.000 | Rp166.667 | Rp1.550.000 |
| Dekat (501 - 1000 m) | 16 | Rp683.334 | Rp622.917 | Rp487.500 | Rp700.000 | Rp333.333 | Rp1.000.000 |
| Sedang (1001 - 3000 m) | 5 | Rp700.000 | Rp803.333 | Rp700.000 | Rp750.000 | Rp666.667 | Rp1.200.000 |
| Jauh (> 3000 m) | 1 | Rp600.000 | Rp600.000 | Rp600.000 | Rp600.000 | Rp600.000 | Rp600.000 |

Record accepted tanpa klasifikasi yang cocok: **0**.

### Tempat ibadah (`klasifikasi_jarak_tempat_ibadah`)

| Klasifikasi | n | Median tarif | Rata-rata | Q1 | Q3 | Min | Maks |
|---|---:|---:|---:|---:|---:|---:|---:|
| Sangat Dekat (<= 500 m) | 478 | Rp681.250 | Rp700.237 | Rp550.000 | Rp825.000 | Rp225.000 | Rp1.550.000 |
| Dekat (501 - 1000 m) | 64 | Rp650.000 | Rp622.135 | Rp550.000 | Rp700.000 | Rp166.667 | Rp1.250.000 |
| Sedang (1001 - 3000 m) | 14 | Rp675.000 | Rp628.571 | Rp525.000 | Rp737.500 | Rp200.000 | Rp900.000 |
| Jauh (> 3000 m) | 1 | Rp350.000 | Rp350.000 | Rp350.000 | Rp350.000 | Rp350.000 | Rp350.000 |

Record accepted tanpa klasifikasi yang cocok: **0**.

### Kampus / sekolah / tempat kerja (`klasifikasi_jarak_kampus_sekolah_tempatkerja`)

| Klasifikasi | n | Median tarif | Rata-rata | Q1 | Q3 | Min | Maks |
|---|---:|---:|---:|---:|---:|---:|---:|
| Sangat Dekat (<= 500 m) | 285 | Rp675.000 | Rp700.754 | Rp550.000 | Rp825.000 | Rp200.000 | Rp1.475.000 |
| Dekat (501 - 1000 m) | 193 | Rp675.000 | Rp672.042 | Rp550.000 | Rp750.000 | Rp166.667 | Rp1.550.000 |
| Sedang (1001 - 3000 m) | 73 | Rp700.000 | Rp707.340 | Rp575.000 | Rp825.000 | Rp200.000 | Rp1.250.000 |
| Jauh (> 3000 m) | 6 | Rp375.000 | Rp437.500 | Rp331.250 | Rp550.000 | Rp250.000 | Rp700.000 |

Record accepted tanpa klasifikasi yang cocok: **0**.

### Laundry (`klasifikasi_jarak_laundry`)

| Klasifikasi | n | Median tarif | Rata-rata | Q1 | Q3 | Min | Maks |
|---|---:|---:|---:|---:|---:|---:|---:|
| Sangat Dekat (<= 500 m) | 470 | Rp675.000 | Rp691.858 | Rp550.000 | Rp800.000 | Rp166.667 | Rp1.550.000 |
| Dekat (501 - 1000 m) | 81 | Rp700.000 | Rp670.864 | Rp550.000 | Rp800.000 | Rp166.667 | Rp1.350.000 |
| Sedang (1001 - 3000 m) | 6 | Rp683.334 | Rp694.444 | Rp654.167 | Rp737.500 | Rp600.000 | Rp800.000 |
| Jauh (> 3000 m) | 0 | — | — | — | — | — | — |

Record accepted tanpa klasifikasi yang cocok: **0**.

### Pusat kota (`klasifikasi_jarak_pusat_kota`)

| Klasifikasi | n | Median tarif | Rata-rata | Q1 | Q3 | Min | Maks |
|---|---:|---:|---:|---:|---:|---:|---:|
| Sangat Dekat (<= 500 m) | 202 | Rp650.000 | Rp667.442 | Rp550.000 | Rp793.750 | Rp225.000 | Rp1.350.000 |
| Dekat (501 - 1000 m) | 172 | Rp670.834 | Rp675.087 | Rp550.000 | Rp750.000 | Rp166.667 | Rp1.475.000 |
| Sedang (1001 - 3000 m) | 100 | Rp700.000 | Rp697.042 | Rp550.000 | Rp806.250 | Rp200.000 | Rp1.250.000 |
| Jauh (> 3000 m) | 83 | Rp750.000 | Rp759.488 | Rp604.167 | Rp850.000 | Rp166.667 | Rp1.550.000 |

Record accepted tanpa klasifikasi yang cocok: **0**.

### Pasar / minimarket (`klasifikasi_jarak_pasar_minimarket`)

| Klasifikasi | n | Median tarif | Rata-rata | Q1 | Q3 | Min | Maks |
|---|---:|---:|---:|---:|---:|---:|---:|
| Sangat Dekat (<= 500 m) | 244 | Rp650.000 | Rp666.342 | Rp550.000 | Rp750.000 | Rp166.667 | Rp1.350.000 |
| Dekat (501 - 1000 m) | 162 | Rp650.000 | Rp672.999 | Rp550.000 | Rp750.000 | Rp166.667 | Rp1.475.000 |
| Sedang (1001 - 3000 m) | 84 | Rp712.500 | Rp701.786 | Rp595.833 | Rp806.250 | Rp200.000 | Rp1.250.000 |
| Jauh (> 3000 m) | 67 | Rp775.000 | Rp792.786 | Rp637.500 | Rp850.000 | Rp350.000 | Rp1.550.000 |

Record accepted tanpa klasifikasi yang cocok: **0**.

### Fasilitas kesehatan (`klasifikasi_jarak_fasilitas_kesehatan`)

| Klasifikasi | n | Median tarif | Rata-rata | Q1 | Q3 | Min | Maks |
|---|---:|---:|---:|---:|---:|---:|---:|
| Sangat Dekat (<= 500 m) | 113 | Rp600.000 | Rp615.487 | Rp500.000 | Rp700.000 | Rp200.000 | Rp1.350.000 |
| Dekat (501 - 1000 m) | 176 | Rp700.000 | Rp702.145 | Rp550.000 | Rp825.000 | Rp166.667 | Rp1.475.000 |
| Sedang (1001 - 3000 m) | 179 | Rp675.000 | Rp685.326 | Rp575.000 | Rp787.500 | Rp166.667 | Rp1.350.000 |
| Jauh (> 3000 m) | 89 | Rp750.000 | Rp762.687 | Rp604.167 | Rp850.000 | Rp350.000 | Rp1.550.000 |

Record accepted tanpa klasifikasi yang cocok: **0**.

## Pemeriksaan klaster Sitoluama

Sebanyak **73** baris accepted berlokasi di desa/kelurahan yang memuat nama Sitoluama; sisanya **484**. Pemeriksaan ini menelaah pola pada `jarak_fasilitas_kesehatan_m` ($\rho = +0,1827$), `jarak_pasar_minimarket_m` ($\rho = +0,1405$), dan `jarak_pusat_kota_m` ($\rho = +0,1230$). Statistik ini adalah pemeriksaan deskriptif, bukan bukti bahwa klaster menyebabkan pola korelasi.

| Kelompok | n | Median tarif/bulan | Median jarak kampus (m) | Median jarak pasar (m) | Median jarak kesehatan (m) |
|---|---:|---:|---:|---:|---:|
| Sitoluama | 73 | Rp775.000 | 500 | 3.200 | 3.450 |
| Lokasi lainnya | 484 | Rp650.000 | 550 | 550 | 950 |

### Perbandingan korelasi setelah mengecualikan Sitoluama

| Jarak | ρ seluruh accepted | ρ tanpa Sitoluama |
|---|---:|---:|
| `jarak_jalan_raya_m` | -0.2476 | -0.1883 |
| `jarak_tempat_ibadah_m` | -0.0421 | -0.0244 |
| `jarak_kampus_sekolah_tempatkerja_m` | -0.0421 | -0.0016 |
| `jarak_laundry_m` | +0.0120 | -0.0142 |
| `jarak_pusat_kota_m` | +0.1230 | +0.0271 |
| `jarak_pasar_minimarket_m` | +0.1405 | +0.0101 |
| `jarak_fasilitas_kesehatan_m` | +0.1827 | +0.0769 |

Perubahan koefisien setelah subset Sitoluama dikeluarkan dapat menunjukkan sensitivitas pola terhadap komposisi lokasi, tetapi tidak menguji sebab-akibat dan tidak mengontrol faktor perancu. Hasilnya sebaiknya dibaca sebagai eksplorasi untuk analisis lanjutan.

## Kesimpulan

Korelasi absolut terbesar pada data ini adalah `jarak_jalan_raya_m` ($\rho = -0,2476$, n=557, p=3.15e-09). Interpretasi arah: Korelasi lemah; jarak yang lebih jauh cenderung terkait dengan tarif lebih rendah (atau jarak lebih dekat dengan tarif lebih tinggi); signifikan secara statistik pada ambang 0,05 (p belum dikoreksi). Temuan ini bersifat asosiasional dan tidak menunjukkan bahwa jarak menyebabkan perubahan tarif.

Ringkasan ini tidak menetapkan efek kausal. Kesimpulan dibatasi pada data accepted yang tersedia; perbedaan komposisi kecamatan, kualitas fasilitas, tujuan penyewa, dan variabel lain dapat berhubungan dengan jarak sekaligus tarif.

## Artefak reproducible

- Skrip: `reports/analisis_jarak_meter.py`
- Ringkasan terstruktur: `reports/figures/issue-30/ringkasan_jarak_meter.json`
- Visualisasi interaktif: `reports/figures/issue-30/`
