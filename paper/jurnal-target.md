# Jurnal Target Publikasi — Proyek TobaKost Analytics & ML

**Status:** Ditetapkan (Menunggu konfirmasi akhir tim & submit ke OJS)  
**Penanggung jawab:** Epelina Oktavia Pangaribuan (`@EpelinaPangaribuan`) & Tim Kelompok 10  

---

## 1. Pilihan Jurnal Target Utama

| Aspek | Keterangan |
|---|---|
| **Nama Jurnal** | *Journal of Applied Informatics and Computing* (**JAIC**) |
| **Penerbit** | Politeknik Negeri Batam, Indonesia |
| **Jalur Akreditasi** | **SINTA 3** (Terakreditasi Nasional Kemdiktisaintek / SINTA; terindeks DOAJ) |
| **Laman Resmi (OJS)** | `https://jurnal.polibatam.ac.id/index.php/JAIC` |
| **Bukti Verifikasi Peringkat & Status Aktif** | Terdaftar aktif pada portal SINTA Kemdiktisaintek (SINTA 3) dan DOAJ; volume terbitan aktif termasuk artikel terindeks DOI `10.30871/jaic.*` (seperti *Vol. 7, No. 2, 2023* yang tersimpan pada `referensi/2023_Christian_prediksi-harga-kos-batam.pdf`). |
| **Bahasa Naskah** | Bahasa Inggris (diutamakan) atau Bahasa Indonesia |
| **Panjang / Batas Naskah** | **4 – 15 halaman** termasuk teks, tabel, gambar, dan daftar pustaka (format `.doc`/`.docx`/`.rtf` mengikuti template resmi OJS JAIC) |
| **Gaya Sitasi & Referensi** | **IEEE Style** (sitasi bernomor dalam kurung siku `[1]`, `[2]`, disarankan dikelola menggunakan Mendeley / Zotero / EndNote) |
| **Biaya Publikasi (APC)** | **Rp500.000** (~USD 35), dibayarkan hanya setelah naskah dinyatakan *Accepted* |
| **Template Resmi** | Tersedia di menu sidebar OJS JAIC (*"JAIC Article Template"* / *"Download Template JAIC"*) |

### Alternatif Cadangan (SINTA 2)
- **Jurnal Teknologi Informasi dan Ilmu Komputer (JTIIK)** — Fakultas Ilmu Komputer, Universitas Brawijaya (`https://jtiik.ub.ac.id/`, SINTA 2; panjang 8–12 halaman `.doc`/`.docx`; minimal >10 rujukan dengan ≥80% jurnal ilmiah; APC Rp2.000.000 untuk naskah accepted per ketentuan April 2026).

---

## 2. Scope dan Kesesuaian Author Guidelines

Scope JAIC mencakup bidang:
- *Applied Informatics* & *Applied Computing* (termasuk sistem informasi berbasis web, analitik data, dan *decision support*);
- *Applied Mathematics* & komputasi statistik;
- *Machine Learning* terapan dan pemodelan prediktif.

Topik proyek **TobaKost** (*Analisis Faktor Penentu Tarif dan Prediksi Harga Sewa Kos Menggunakan Algoritma Machine Learning Berdasarkan Spesifikasi Fasilitas dan Aksesibilitas Lokasi di Kabupaten Toba*) masuk langsung ke fokus *Applied Informatics and Computing* karena menggabungkan rekayasa pipeline ETL & *star schema* SQLite, analisis statistik non-parametrik (Spearman, Mann-Whitney U + koreksi Benjamini–Hochberg, Chi-Square), pemodelan regresi (Linear, Ridge, Random Forest, Gradient Boosting), serta implementasi sistem web REST API.

---

## 3. Dua Artikel Contoh yang Relevan (Terverifikasi di `referensi/`)

1. **Contoh dari JAIC langsung:**  
   Jerry, Y. Christian, and Herman, *"Rental Price Prediction of Boarding Houses in Batam City Using Linear Regression and Random Forest Algorithms,"* *Journal of Applied Informatics and Computing (JAIC)*, vol. 7, no. 2, pp. 263–270, 2023. DOI: `10.30871/jaic.v7i2.6732`.  
   - **Berkas lokal:** [2023_Christian_prediksi-harga-kos-batam.pdf](../referensi/2023_Christian_prediksi-harga-kos-batam.pdf)  
   - **Relevansi:** Membandingkan Linear Regression dan Random Forest untuk prediksi harga sewa kos di tingkat kota/kabupaten menggunakan fitur fasilitas dan lokasi.

2. **Contoh pembanding dari jurnal nasional terakreditasi (JTIIK — SINTA 2):**  
   B. Wisnuadhi and I. Setiawan, *"Rekomendasi Fitur yang Mempengaruhi Harga Sewa Menggunakan Pendekatan Machine Learning,"* *Jurnal Teknologi Informasi dan Ilmu Komputer (JTIIK)*, vol. 8, no. 4, 2021. DOI: `10.25126/jtiik.2021843305`.  
   - **Berkas lokal:** [2021_Wisnuadhi_fitur-harga-sewa-airbnb.pdf](../referensi/2021_Wisnuadhi_fitur-harga-sewa-airbnb.pdf)  
   - **Relevansi:** Menggunakan pendekatan *machine learning* untuk mengidentifikasi fitur fasilitas dan lokasi yang paling berpengaruh terhadap tarif sewa hunian.

*(Referensi pendukung tambahan dari jurnal SINTA/DOAJ lainnya sudah dikumpulkan pada [referensi/README.md](../referensi/README.md), dengan memastikan artikel yang ditarik oleh penerbit tidak dikutip.)*

---

## 4. Alasan Kesesuaian dengan Topik TobaKost

1. **Kesamaan Domain Penelitian:** JAIC telah menerbitkan penelitian sejenis mengenai prediksi harga sewa kos berbasis algoritma regresi dan *Random Forest* (Jerry dkk., 2023), sehingga editor dan reviewer familier dengan struktur fitur fasilitas, luas kamar, dan aksesibilitas lokasi.
2. **Kombinasi Data Analitik & Sistem Terapan:** JAIC menerima artikel yang memadukan eksperimen *machine learning* dengan implementasi sistem web (*applied computing*), sesuai dengan arsitektur TobaKost (ETL Star Schema + REST API + Dashboard Interaktif).
3. **Kesesuaian Jadwal & Biaya Mahasiswa:** Batas halaman 4–15 halaman, format IEEE yang ringkas, dukungan bahasa Indonesia/Inggris, serta APC Rp500.000 sangat realistis untuk luaran tugas proyek terintegrasi semester 5.
