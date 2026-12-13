# Ringkasan publik laporan akhir TobaKost

TobaKost menganalisis asosiasi fasilitas dan aksesibilitas dengan tarif sewa kos di Kabupaten Toba. Dashboard menyajikan KPI, perbandingan kecamatan, kalkulator harga, simulasi fasilitas, dan evaluasi model agregat. Laporan akademik lengkap disimpan melalui jalur internal.

## Data dan evaluasi

| Bukti | Hasil |
|---|---|
| Alur kohort | 594 respons mentah, 569 staging, 557 diterima untuk analisis, dan 523 siap model. |
| Tarif bulanan | Median Rp675.000 dan rata-rata yang dibulatkan Rp690.000 pada 557 observasi. |
| Protokol produksi | Split berkelompok 418 latih dan 105 holdout, lima fold CV pada bagian latih, serta imputasi yang dipelajari dari data latih. |
| Empat kandidat | MLR, Ridge Regression, Random Forest, dan Gradient Boosting. |
| Model produksi | Gradient Boosting (Tuned) dengan 21 fitur. CV MAE Rp80.621, holdout MAE Rp74.756, RMSE Rp92.338, MAPE 11,22%, dan R² 0,6769. |
| Sensitivitas | Kohort 544 dievaluasi terpisah dari model produksi. Eksperimen hedonik 40 fitur juga dilaporkan secara terpisah. |
| Validasi | Validasi hotfix PR #177 lulus 154 tes Python dan 58 tes JavaScript. Smoke publik dan admin production lulus pada `9e6415f` dan `84febd3` (14 Desember 2026 pukul 00.30 WIB). |

Peta menampilkan agregat kecamatan dengan batas BIG. Ukuran sampel antarkecamatan tidak merata. Asosiasi pada sampel tidak menetapkan hubungan sebab-akibat. Kategori kewajaran memakai toleransi operasional ±6,00% inklusif terhadap prediksi referensi model.

[QA integrasi](qa-integrasi-end-to-end-119.md) · [Laporan diagnostik agregat](laporan-diagnostik-why-happened.md) · [Kontrak kewajaran harga](klasifikasi-harga-wajar.md)

## Kontribusi

| Anggota | Kontribusi yang tercatat |
|---|---|
| Samuel Bona Tua Hutagaol | Koordinasi proyek, ETL, audit split, ablation, analisis hedonik, penerimaan aplikasi, dan kompilasi laporan. |
| Esthefany Christin Sipahutar | Model produksi, evaluasi holdout, integrasi dashboard, dan pelaksanaan UAT. |
| Epelina Pangaribuan | EDA, analisis dan integrasi grafik, referensi, serta penyusunan jurnal. |
| Intan Sonia Siregar | Diagnostik lantai, luas, lokasi, keamanan dan parkir, persiapan Render, serta dokumentasi diagnostik. |
| Novsiana Silalahi | Warehouse dan visualisasi, audit kualitas data dan analisis fasilitas. |

[Laporan mingguan](../reports/weekly/minggu-14.md) · [Pembagian tahap akhir](issue-task-map.md)

## Deployment dan UAT

[Production Render](https://tobakost-analytics.onrender.com/) pada commit `9e6415f` lolos smoke publik dan admin pada 13 Desember 2026 pukul 22.58 WIB. Health mengonfirmasi 557 accepted, 523 model-ready, empat algoritma, dan katalog berizin 557 entri. Paket produksi tetap `grouped-523-503226fc5cc8`. Akses riset individual serta ekspor dibatasi. [Bukti deployment](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/58) · [Penerimaan akses](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/42)

UAT pada commit `9e6415f` melibatkan tiga calon pengguna dan 12 evaluasi tugas. Sebelas lulus penuh (91,7%), satu selesai dengan hambatan saat membaca Tab 9 dan Tab 10, dan nol gagal. Durasi 15 menit per peserta dan skor kemudahan rata-rata 3,67 dari 5. [Rekap anonim](hasil-uji-pengguna-uat.md) · [PR UAT](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/175)

Hotfix filter global masuk `main` melalui [PR #178](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/178) pada `84febd3`. Retest teknis 1440 dan 390 piksel menghasilkan 86 listing untuk Balige, Rp500.000–Rp850.000, luas minimum 10 m² dan Wi-Fi. Reset mengembalikan 557; 10 tab, 32 grafik, peta BIG, Kos Finder (termasuk perbandingan tiga kos), empat prediktor, dan simulator tetap berfungsi, serta launcher lokal sudah diperbaiki. SHA Source Render cocok dengan main. HTML, JavaScript, dan CSS live cocok dengan blob Git. Retest Chrome production pada kedua ukuran layar mengonfirmasi hasil 86 listing dan perlindungan kelompok kecil. Smoke publik/admin gabungan lulus pada 14 Desember 2026 pukul 00.30 WIB untuk SHA yang sama. [Rincian retest](qa-dashboard-117.md)

## Dokumen pengumpulan

Program Studi D4 Teknologi Rekayasa Perangkat Lunak, Fakultas Vokasi, Institut Teknologi Del. Laporan utama tersedia dalam PDF 20 halaman dan Word yang dapat disunting. Bukti layar disimpan melalui jalur privat. [Laporan pendukung Epelina](Laporan_Proyek_DA_DS_10.pdf) serta [jurnal dan bukti kemiripan](../paper/Jurnal_Similarity_Kelompok10-.pdf) tetap membawa atribusi penyusunnya melalui [PR #176](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/176).

Penyelarasan laporan dan verifikasi konsistensi bukti dibantu Codex. Data primer, hasil pengujian, kontribusi, dan penerimaan dinilai dari bukti aktual tim. [Checklist pengumpulan](checklist-pengumpulan-62.md)
