# Laporan EDA Survei Kos Toba (`SurveyKosTobaNew.csv` — 594 Baris)

## 1. Identitas dan Cakupan Dataset

- **Dataset mentah utama:** `data/raw/SurveyKosTobaNew.csv` (**594 baris**, **35 kolom** — memenuhi syarat $\ge 500$ baris data primer)
- **Dataset staging bersih:** `data/staging/survey_clean_v1.csv` (**594 baris**, **74 kolom** kanonik, klasifikasi jarak, & flag kualitas, **0 sel kosong**)
- **Warehouse survei skema bintang:** `data/tobakost_survey_warehouse.db` (**581 baris** pada `fact_sewa_kos`)
- **Subset siap pemodelan (`model_ready = 1`):** **509 baris** (`407 train` / `102 test`)
- **Notebook eksperimen:** `notebooks/01_profiling_survey.ipynb` dan `notebooks/02_eda_survey.ipynb`
- **Revisi laporan:** 1 Desember 2026

Harga sewa tahunan dinormalisasi menjadi setara bulanan (`harga_bulanan_norm = harga_sewa / 12`), sedangkan harga bulanan dipertahankan. Seluruh analisis eksploratif menggunakan subset valid `accepted_for_analysis = 1` (**581 baris** yang telah lolos validasi domain ketat: kamar kos aktif, luas kamar $4\text{–}36\text{ m}^2$, dan harga bulanan $\text{Rp}150.000\text{–}\text{Rp}5.000.000$), sementara seluruh 594 baris tetap tersimpan utuh beserta kolom `rejection_reason` di staging.

---

## 2. Distribusi Harga Bulanan Normalisasi (`harga_bulanan_norm`)

Pada **581 baris** unit kos yang lolos validasi dasar dan domain logis:
- **Median:** **Rp675.000 / bulan**
- **Rata-rata (Mean):** **Rp686.770 / bulan**
- **Kuartil Pertama (Q1):** **Rp550.000 / bulan**
- **Kuartil Ketiga (Q3):** **Rp800.000 / bulan** (Rentang IQR = Rp250.000; batas kewajaran IQR: **Rp175.000 – Rp1.175.000**)
- **Minimum – Maksimum (Valid):** **Rp166.667 – Rp1.550.000 / bulan**

---

## 3. Harga Berdasarkan Kecamatan (16 Kecamatan) dan Kategori Penghuni

| Kecamatan | Jumlah Unit (`n`) | Median Tarif (`Rp/Bulan`) | Rata-rata Tarif (`Rp/Bulan`) |
|---|---:|---:|---:|
| **Ajibata** | 28 | Rp725.000 | Rp778.720 |
| **Balige** | 232 | Rp725.000 | Rp751.207 |
| **Laguboti** | 145 | Rp725.000 | Rp738.218 |
| **Porsea** | 34 | Rp612.500 | Rp636.642 |
| **Tampahan** | 9 | Rp600.000 | Rp614.352 |
| **Parmaksian** | 11 | Rp600.000 | Rp606.439 |
| **Siantar Narumonda** | 12 | Rp600.000 | Rp595.833 |
| **Pintu Pohan Meranti** | 5 | Rp550.000 | Rp586.667 |
| **Silaen** | 19 | Rp550.000 | Rp560.965 |
| **Uluan** | 7 | Rp550.000 | Rp528.571 |
| **Nassau** | 7 | Rp550.000 | Rp514.286 |
| **Lumban Julu** | 12 | Rp537.500 | Rp527.083 |
| **Bonatua Lunasi** | 6 | Rp525.000 | Rp510.417 |
| **Sigumpar** | 10 | Rp487.500 | Rp498.750 |
| **Borbor** | 27 | Rp425.000 | Rp451.389 |
| **Habinsaran** | 17 | Rp375.000 | Rp437.500 |

Perbandingan berdasarkan **Kategori Penghuni**:
- **Campur (`n = 273`):** Median **Rp700.000** (Rata-rata Rp734.380)
- **Putri (`n = 160`):** Median **Rp700.000** (Rata-rata Rp695.823)
- **Putra (`n = 148`):** Median **Rp575.000** (Rata-rata Rp589.161)

---

## 4. Distribusi Luas Kamar (`luas_kamar_m2`) dan Kategori Lantai (`kategori_lantai`)

- **Median luas kamar:** **12,0 $\text{m}^2$** (rata-rata **11,64 $\text{m}^2$**, Q1 = **9,0 $\text{m}^2$**, Q3 = **13,0 $\text{m}^2$**).
- **Lantai `1` (`n = 407`):** Median **Rp604.167** (Rata-rata Rp647.396)
- **Lantai `2` (`n = 172`):** Median **Rp750.000** (Rata-rata Rp780.562)
- **Lantai `3` (`n = 1`):** Median **Rp666.667**
- **Lantai `4 - 5` (`n = 1`):** Median **Rp600.000**

---

## 5. Hubungan Fasilitas Kamar, Kamar Mandi, dan Keamanan dengan Harga

| Kelompok | Spesifikasi Fasilitas | Jumlah Unit (`n`) | Median Tarif (`Rp/Bulan`) | Selisih Median |
|---|---|---:|---:|---:|
| **Pendingin (AC)** | Ada AC | 33 | **Rp1.208.333** | **+Rp558.333** |
| | Tanpa AC | 548 | **Rp650.000** | — |
| **Internet Wi-Fi** | Ada Wi-Fi | 405 | **Rp725.000** | **+Rp200.000** |
| | Tanpa Wi-Fi | 176 | **Rp525.000** | — |
| **Kamar Mandi** | Kamar Mandi Dalam (`dalam`) | 512 | **Rp700.000** | **+Rp200.000** |
| | Kamar Mandi Luar (`luar`) | 69 | **Rp500.000** | — |
| **Keamanan Kos** | Penjaga & CCTV | 72 | **Rp850.000** | **+Rp275.000** |
| | Penjaga/Satpam | 78 | **Rp775.000** | **+Rp200.000** |
| | CCTV (gabungan `CCTV` & `CCTV Saja`) | 179 | **Rp650.000** | **+Rp75.000** |
| | Tidak Ada | 252 | **Rp575.000** | — |

---

## 6. Hubungan Jarak Fasilitas (Satuan Meter `_m`) dengan Harga

| Variabel Jarak (Meter) | Koefisien Spearman ($\rho$) | Interpretasi Arah Hubungan |
|---|---:|---|
| `jarak_jalan_raya_m` | **$-0,2484$** | Korelasi negatif signifikan: semakin dekat ke jalan raya utama, harga semakin tinggi |
| `jarak_tempat_ibadah_m` | **$-0,0444$** | Negatif sangat lemah |
| `jarak_kampus_sekolah_tempatkerja_m` | **$-0,0366$** | Negatif lemah: unit lebih dekat ke kampus/kantor cenderung lebih mahal |
| `jarak_laundry_m` | **$+0,0030$** | Mendekati nol |
| `jarak_pusat_kota_m` | **$+0,1317$** | Positif lemah (efek klaster kos mahasiswa Sitoluama, Laguboti) |
| `jarak_pasar_minimarket_m` | **$+0,1511$** | Positif lemah (efek klaster kos mahasiswa Sitoluama) |
| `jarak_fasilitas_kesehatan_m` | **$+0,1839$** | Positif lemah (efek klaster kos mahasiswa Sitoluama) |

---

## 7. Lima Temuan Utama EDA (Ringkasan Eksekutif)

1. **Standar Tarif Pasar Kabupaten Toba:** Dari 581 unit kos valid, tarif median berada di **Rp675.000/bulan** (rata-rata Rp686.770/bulan) dengan 50% pasar utama berada di rentang **Rp550.000 – Rp800.000/bulan**.
2. **Klaster Harga Wilayah & Gender:** Tiga kecamatan pusat aktivitas (**Ajibata, Balige, dan Laguboti = median Rp725.000**) mendominasi 70% sampel dan memiliki tarif hampir dua kali lipat kecamatan pinggiran (**Borbor = Rp425.000; Habinsaran = Rp375.000**). Kos Putri dan Campur (Rp700.000) secara konsisten lebih mahal Rp125.000 dibanding kos Putra (Rp575.000).
3. **Standar Luas Kamar & Premium Lantai 2:** Ukuran kamar standar adalah **12 $\text{m}^2$** ($3\times 4$ m, Q1 = 9 $\text{m}^2$, Q3 = 13 $\text{m}^2$), dan kamar di **Lantai 2 (median Rp750.000)** memiliki harga Rp145.833 lebih tinggi dibanding **Lantai 1 (Rp604.167)**.
4. **Dampak Signifikan Fasilitas & Keamanan:** Fasilitas AC (+Rp558.333), Wi-Fi (+Rp200.000), Kamar Mandi Dalam (+Rp200.000), dan kelengkapan keamanan (`Tidak Ada` Rp575.000 $\rightarrow$ `CCTV` Rp650.000 $\rightarrow$ `Penjaga/Satpam` Rp775.000 $\rightarrow$ `Penjaga & CCTV` Rp850.000) menaikkan tarif secara monoton.
5. **Kedekatan dengan Jalan Raya Utama:** Dalam satuan meter, kedekatan ke jalan raya utama (`jarak_jalan_raya_m`, $\rho = -0,2484$) menjadi faktor lokasi paling menentukan bagi kenaikan tarif kos.
