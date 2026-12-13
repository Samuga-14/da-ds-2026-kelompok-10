# Laporan Diagnostik Asosiasi Faktor Tarif Kos — Why Did It Happen (`#15`, `#26`, `#43`, `#47`, `#34`, `#20`)

**Atribusi Kontribusi:**
- Paket analisis & tes kualitas/EDA/fasilitas (`#15`, `#26`): `@NovsianaSilalahi` (`reports/finalisasi_eda_novsi.py`)
- Paket analisis & tes ruang/lantai/keamanan/parkir/aksesibilitas/penggabungan (`#43`, `#47`, `#34`, `#20`): `@intansrg30` (`reports/finalisasi_diagnostik_intan.py`, `reports/assemble_diagnostics_intan.py`)
- Eksekusi integrasi terpadu, verifikasi privasi `#42`, dan penyelarasan Storytelling `#45`: `@esthefanysipahutar`

> **Kebijakan Privasi (`#42`):** Versi publik ini hanya menyajikan statistik agregat untuk kelompok dengan **`n >= 10` observasi** beserta **perlindungan komplemen** (seluruh kategori kecil digabung ke kelas tetangga agar tidak ada komplemen `< 10` yang dapat dihitung dari total `n = 557`), dan seluruh angka Rupiah dibulatkan ke **Rp5.000**. Rincian eksak, kelompok kecil terpisah, dan scatter individual disimpan pada folder internal di luar repository (`../TobaKost-private/diagnostic-final-01`).

---

## 1. Verifikasi Snapshot & Kualitas Data (`#15`)

Seluruh analisis `#15`, `#26`, `#43`, `#47`, `#34`, dan `#20` dijalankan pada snapshot data yang identik (`raw_sha256: 618caa3c...`, `staging_sha256: e4222b7e...`, cocok dengan hash terverifikasi `#112` dan warehouse `data/tobakost_survey_warehouse.db` dengan `PRAGMA integrity_check = ok`, `0` pelanggaran foreign key):
- **Funnel data:** `594` baris mentah → `569` staging (`0` duplikat eksak, `0` duplikat logis) → **`557` observasi `accepted_for_analysis = 1`** (kohort EDA/diagnostik) → `523` `model_ready = 1` (kohort ML `#112`).
- **Empat dimensi kualitas:** Completeness (50 sel kosong mentah; 557 `rejection_reason` kosong pada accepted sesuai definisi), Validity (557 accepted valid domain Rp150 rb–Rp5 jt & 4–36 m², 22 flag IQR pada accepted dipertahankan untuk EDA), Consistency (`0` mismatch konversi tahunan/bulanan), Uniqueness (`0` duplikat eksak/logis di staging).
- **Lima temuan EDA utama (`n = 557`, bulat Rp5.000):**
  1. Median tarif keseluruhan **Rp675.000/bulan** (rata-rata bulat **Rp690.000/bulan**).
  2. Kecamatan dengan respons terbanyak adalah **Balige** (`n = 221`, median **Rp725.000/bulan**).
  3. Kategori penghuni: Campur (`n = 258`, median **Rp700.000**), Putri (`n = 154`, median **Rp700.000**), Putra (`n = 145`, median **Rp575.000**).
  4. Skema kontrak: Bulanan (`n = 473`, median **Rp700.000**) vs Tahunan ekuivalen bulanan (`n = 84`, median **Rp625.000**).
  5. Fasilitas pembeda terkuat: AC (`n = 32/525`, selisih median bulat **+Rp555.000**) dan kamar mandi dalam (`n = 490/67`, selisih median **+Rp200.000**).

---

## 2. Lima Jawaban Diagnostik Asosiasi Faktor Tarif (`#26`, `#43`, `#47`, `#34`, `#20`)

Seluruh uji statistik bersifat **eksploratif (asosiasi deskriptif, bukan sebab-akibat)** dengan koreksi *Benjamini-Hochberg* (`q_BH`).

### 2.1 Jumlah Lantai vs Tarif (`#43`)
- Untuk melindungi komplemen kelompok kecil (`#42`), lantai 2 ke atas digabung menjadi satu kelas publik sehingga total terpublikasi genap `n = 557` tanpa komplemen `< 10`:
  - `Lantai 1` (`n = 389`): median bulat **Rp625.000/bulan**
  - `Lantai >= 2` (`n = 168`): median bulat **Rp750.000/bulan**
- **Bukti statistik:** Uji Mann-Whitney U (`Lantai 1` vs `Lantai >= 2`) menunjukkan `U = 19.279,5`, `p = 1,46e-14` (`n = 557`), konsisten dengan analisis Kruskal-Wallis internal.

### 2.2 Luas Kamar vs Tarif (`#43`)
- **Bukti statistik:** Korelasi positif kuat antara luas kamar (m²) dan tarif — Spearman `rho = 0,5940` (`p = 2,08e-54`, `n = 557`), Pearson `r = 0,4924` (`p = 2,37e-35`).
- Kelompok publik terlindungi komplemen (`n >= 10`, bulat Rp5.000, ekor atas digabung menjadi `>16 m²` agar jumlah total genap `n = 557` tanpa komplemen `< 10`):
  - `<=8 m²` (`n = 67`): median **Rp475.000**
  - `>8–12 m²` (`n = 320`): median **Rp625.000**
  - `>12–16 m²` (`n = 145`): median **Rp825.000**
  - `>16 m²` (`n = 25`): median **Rp875.000**
- Visual pendukung: [`01_lantai_dan_luas_agregat.png`](../reports/figures/why-happened/public/01_lantai_dan_luas_agregat.png).

### 2.3 Kelengkapan & Jenis Fasilitas vs Tarif (`#26`)
- **Bukti statistik:** Jumlah fasilitas (19 indikator) berasosiasi kuat dengan tarif — Spearman `rho = 0,6361` (`p = 1,70e-64`, `n = 557`). Uji Mann-Whitney U (`20` uji termasuk Wi-Fi terpisah, terkoreksi BH):
  - **Pemanas air** (`n = 21/536`): median **Rp1.350.000** vs **Rp665.000** (delta **+Rp685.000**, `q_BH = 4,43e-14`)
  - **AC** (`n = 32/525`): median **Rp1.205.000** vs **Rp650.000** (delta **+Rp555.000**, `q_BH = 2,46e-18`)
  - **Shower** (`n = 126/431`): median **Rp850.000** vs **Rp625.000** (delta **+Rp225.000**, `q_BH = 4,11e-39`)
  - **Kamar mandi dalam** (`n = 490/67`): median **Rp700.000** vs **Rp500.000** (delta **+Rp200.000**, `q_BH = 7,09e-18`)
  - **Wi-Fi** (`n = 389/168`): median **Rp725.000** vs **Rp525.000** (delta **+Rp200.000**, `q_BH = 4,11e-39`)
  - **Meja belajar** (`n = 419/138`): median **Rp700.000** vs **Rp600.000** (delta **+Rp100.000**, `q_BH = 8,35e-08`)
- Visual pendukung: [`02_fasilitas_delta_median_agregat.png`](../reports/figures/why-happened/public/02_fasilitas_delta_median_agregat.png).

### 2.4 Keamanan, Parkir, dan Aturan Jam Malam vs Tarif (`#47`)
- **Keamanan (`H = 180,9`, `q_BH = 1,13e-38`, `n = 557`):** Tidak Ada (`n = 249`, median **Rp575.000**) → CCTV (`n = 163`, **Rp665.000**) → Penjaga/Satpam (`n = 77`, **Rp775.000**) → Penjaga & CCTV (`n = 68`, **Rp850.000**).
- **Lahan parkir (`H = 128,4`, `q_BH = 1,30e-28`, `n = 557`):** Tidak Ada (`n = 72`, median **Rp500.000**) → Motor Saja (`n = 133`, **Rp600.000**) → Mobil & Motor (`n = 352`, **Rp725.000**).
- **Aturan jam malam (`n = 557`):** Ada Batas Jam Malam (`n = 206`, median **Rp625.000**) vs Bebas 24 Jam (`n = 351`, median **Rp700.000**).
- **Catatan koreksi berganda (Holm vs BH):** Laporan terpisah `@intansrg30` pada [`laporan-keamanan-parkir-akses-24-jam.md`](laporan-keamanan-parkir-akses-24-jam.md) menerapkan **koreksi Holm-Bonferroni** (mengendalikan *family-wise error rate* / FWER pada uji berpasangan keamanan & 5 uji biner `#47`), sedangkan laporan konsolidasi ini memakai **koreksi Benjamini-Hochberg (`q_BH`)** (mengendalikan *false discovery rate* / FDR lintas seluruh domain `#34/#20`). Kedua koreksi menghasilkan kesimpulan konsisten (`p_Holm < 0,001` dan `q_BH < 0,001`).
- Visual pendukung: [`03_keamanan_parkir_jam_malam_agregat.png`](../reports/figures/why-happened/public/03_keamanan_parkir_jam_malam_agregat.png).

### 2.5 Aksesibilitas Jarak & Zona Lokasi vs Tarif (`#43`, `#30`)
- **Korelasi 7 jarak meter (`n = 557`, BH-corrected):** Kedekatan dengan **jalan raya utama** memiliki asosiasi negatif terkuat (`rho = −0,2476`, `q_BH = 2,21e-08`; sensitivitas tanpa Laguboti–Sitoluama `rho = −0,1883`). Jarak ke fasilitas kesehatan (`rho = +0,1827`, `q_BH = 5,01e-05`), pasar (`rho = +0,1405`, `q_BH = 2,06e-03`), dan pusat kota (`rho = +0,1230`, `q_BH = 6,38e-03`) menunjukkan arah positif deskriptif yang melemah saat klaster Laguboti–Sitoluama (`n = 73`) dikecualikan.
- **Zona tujuan kampus (`n >= 10`):** Tujuan kampus `<=500 m` (`n = 46`, median **Rp800.000**), tujuan kampus `>500 m` (`n = 45`, median **Rp725.000**), bukan tujuan kampus/tidak diketahui (`n = 466`, median **Rp650.000**).
- Visual pendukung: [`04_aksesibilitas_dan_zona_kampus_agregat.png`](../reports/figures/why-happened/public/04_aksesibilitas_dan_zona_kampus_agregat.png).

---

## 3. Implikasi & Batasan

- **Bagi Penyewa:** Bandingkan tarif dengan kelompok fasilitas, luas kamar, keamanan, dan zona yang cukup terwakili (`n >= 10`), serta gunakan kalkulator prediksi (`Gradient Boosting (Tuned)`, toleransi ±6,00% inklusif `#22`) sebagai pembanding awal sebelum survei lokasi langsung.
- **Bagi Pemilik Kos:** Gunakan perbedaan median kelompok dan simulator Tab 8 sebagai referensi kondisional pola survei, **bukan** jaminan kenaikan tarif pasar ataupun estimasi ROI pasti.
- **Batasan:** Seluruh temuan bersifat eksploratif (bukan kausal), observasi dapat berasal dari properti yang sama (clustering tidak dikoreksi pada p-value nominal/BH), sebagian jarak/kategori melalui imputasi ETL, dan kohort `557 accepted` berbeda dari `523 model-ready`.
