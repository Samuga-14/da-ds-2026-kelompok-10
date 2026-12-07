# Analisis Hubungan Jarak Fasilitas (Meter) dan Aksesibilitas terhadap Tarif Sewa Kos (Issue #30 / #20-B)

- **Dataset sumber:** `data/staging/survey_clean_v1.csv` (`accepted_for_analysis = 1`, **n = 557 unit kos valid**)
- **Skrip analisis reproducible:** `reports/analisis_jarak_meter.py`
- **Visualisasi interaktif:** [Korelasi Spearman](../reports/figures/issue-30/01_korelasi_spearman_7_jarak_meter.html) · [Perbandingan tarif](../reports/figures/issue-30/02_tarif_berdasarkan_klasifikasi_jarak.html)
- Grafik HTML memuat Plotly dari CDN; koneksi internet diperlukan saat membuka visualisasi.

---

## 1. Korelasi Peringkat Spearman (7 Variabel Jarak dalam Satuan Meter `_m`)

Seluruh 7 jarak telah diseragamkan ke satuan **meter (`m`)**, dengan 13 baris anomali `jarak_laundry_m = 0` m telah diimputasi menggunakan median kecamatan setempat (sedangkan `0` m pada `jarak_jalan_raya_m` dipertahankan karena valid bagi kos di pinggir jalan raya).

| Variabel Jarak (Meter) | Median Jarak (`m`) | Spearman ($\rho$) | $p$-value | Interpretasi |
|---|---:|---:|---:|---|
| `jarak_jalan_raya_m` (Jalan Raya Utama) | 50 m | **-0.2476** | 0.0000 | Negatif signifikan (p < 0,05): semakin dekat ke jalan raya utama, tarif kos semakin mahal |
| `jarak_tempat_ibadah_m` (Tempat Ibadah) | 400 m | **-0.0421** | 0.3209 | Negatif lemah (tidak signifikan secara statistik): unit lebih dekat cenderung sedikit lebih mahal |
| `jarak_kampus_sekolah_tempatkerja_m` (Kampus / Sekolah / Kantor) | 500 m | **-0.0421** | 0.3213 | Negatif lemah (tidak signifikan secara statistik): unit lebih dekat cenderung sedikit lebih mahal |
| `jarak_laundry_m` (Laundry Terdekat) | 300 m | **+0.0120** | 0.7772 | Mendekati nol (tidak signifikan secara statistik): jarak tidak menjadi pembeda tarif utama |
| `jarak_pusat_kota_m` (Pusat Kota) | 700 m | **+0.1230** | 0.0036 | Positif lemah (signifikan (p < 0,05)): dipengaruhi klaster kos mahasiswa Sitoluama (Laguboti) yang berjarak ~2–3 km dari pusat kota/pasar/puskesmas namun bertarif tinggi |
| `jarak_pasar_minimarket_m` (Pasar / Minimarket) | 600 m | **+0.1405** | 0.0009 | Positif lemah (signifikan (p < 0,05)): dipengaruhi klaster kos mahasiswa Sitoluama (Laguboti) yang berjarak ~2–3 km dari pusat kota/pasar/puskesmas namun bertarif tinggi |
| `jarak_fasilitas_kesehatan_m` (Fasilitas Kesehatan) | 1,000 m | **+0.1827** | 0.0000 | Positif lemah (signifikan (p < 0,05)): dipengaruhi klaster kos mahasiswa Sitoluama (Laguboti) yang berjarak ~2–3 km dari pusat kota/pasar/puskesmas namun bertarif tinggi |

[Buka grafik interaktif korelasi Spearman 7 jarak meter](../reports/figures/issue-30/01_korelasi_spearman_7_jarak_meter.html)

---

## 2. Perbandingan Tarif Berdasarkan Klasifikasi Jarak (`klasifikasi_jarak_*`)

### A. Jarak Masuk dari Jalan Raya Utama (`klasifikasi_jarak_jalan_raya`)

| Klasifikasi Jarak | Jumlah Unit (`n`) | Median Tarif (`Rp/Bulan`) | Rata-rata Tarif (`Rp/Bulan`) |
|---|---:|---:|---:|
| `Sangat Dekat (<= 500 m)` | 535 | **Rp675,000** | Rp689,900 |
| `Dekat (501 - 1000 m)` | 16 | **Rp683,334** | Rp622,917 |
| `Sedang (1001 - 3000 m)` | 5 | **Rp700,000** | Rp803,333 |
| `Jauh (> 3000 m)` | 1 | **Rp600,000** | Rp600,000 |

### B. Jarak ke Kampus / Sekolah / Tempat Kerja (`klasifikasi_jarak_kampus_sekolah_tempatkerja`)

| Klasifikasi Jarak | Jumlah Unit (`n`) | Median Tarif (`Rp/Bulan`) | Rata-rata Tarif (`Rp/Bulan`) |
|---|---:|---:|---:|
| `Sangat Dekat (<= 500 m)` | 285 | **Rp675,000** | Rp700,754 |
| `Dekat (501 - 1000 m)` | 193 | **Rp675,000** | Rp672,042 |
| `Sedang (1001 - 3000 m)` | 73 | **Rp700,000** | Rp707,340 |
| `Jauh (> 3000 m)` | 6 | **Rp375,000** | Rp437,500 |

[Buka grafik interaktif perbandingan tarif berdasarkan klasifikasi jarak](../reports/figures/issue-30/02_tarif_berdasarkan_klasifikasi_jarak.html)

---

## 3. Penjelasan Fenomena Lokal: Efek Klaster Mahasiswa Sitoluama (Laguboti)

Mengapa `jarak_fasilitas_kesehatan_m` ($\rho = +0,1827$), `jarak_pasar_minimarket_m` ($\rho = +0,1405$), dan `jarak_pusat_kota_m` ($\rho = +0,1230$) berkorelasi positif lemah dengan harga? Berdasarkan data lapangan di **Desa Sitoluama (sekitar Kampus IT Del, Kec. Laguboti)** dengan **`n = 73` unit kos**:
- Median tarif kos di Sitoluama tergolong tinggi (**Rp775,000/bulan**),
- Median jaraknya ke kampus sangat dekat (**500 m**),
- Namun jaraknya ke pasar (**3,200 m**) dan fasilitas kesehatan (**3,450 m**) lebih jauh dibanding kos di pusat Balige.

## 4. Kesimpulan Utama (Issue #30)

1. **Faktor Aksesibilitas Paling Kuat:** Jalan raya utama memiliki asosiasi negatif terkuat di antara variabel jarak (`jarak_jalan_raya_m`, $\rho = -0,2476$, $p < 0,0001$); dalam data, kos yang lebih dekat ke jalan raya cenderung memiliki tarif lebih tinggi.
2. **Efek Klaster Aktivitas Utama:** Permintaan tinggi di sekitar Kampus IT Del (Sitoluama) menjaga tarif tetap premium meskipun jaraknya relatif jauh dari pasar dan puskesmas kota.
3. **Implikasi Pemodelan ML:** Fitur jarak tidak bersifat linear tunggal terhadap harga; model berbasis pohon (*Random Forest* & *Gradient Boosting*) lebih tepat menangkap interaksi antara `kecamatan` dan `jarak_*_m`.
