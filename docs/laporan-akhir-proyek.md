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
| Validasi | Clean build lokal dari paket produksi, 141 tes Python dan 57 tes JavaScript lulus, serta smoke publik/admin lulus. |

Peta menampilkan agregat kecamatan dengan batas BIG. Ukuran sampel antarkecamatan tidak merata. Asosiasi pada sampel tidak menetapkan hubungan sebab-akibat. Kategori kewajaran memakai toleransi operasional ±6,00% inklusif terhadap prediksi referensi model.

[QA integrasi](qa-integrasi-end-to-end-119.md) · [Laporan diagnostik agregat](laporan-diagnostik-why-happened.md) · [Kontrak kewajaran harga](klasifikasi-harga-wajar.md)

## Kontribusi

| Anggota | Kontribusi yang tercatat |
|---|---|
| Samuel Bona Tua Hutagaol | Koordinasi proyek, ETL, audit split, ablation, analisis hedonik, penerimaan aplikasi, dan kompilasi laporan. |
| Esthefany Christin Sipahutar | Model produksi, evaluasi holdout, integrasi dashboard, dan persiapan UAT. |
| Epelina Pangaribuan | EDA, analisis dan integrasi grafik, referensi, serta penyusunan jurnal. |
| Intan Sonia Siregar | Diagnostik lantai, luas, lokasi, keamanan dan parkir, persiapan Render, serta dokumentasi diagnostik. |
| Novsiana Silalahi | Warehouse dan visualisasi, audit kualitas data dan analisis fasilitas. |

[Laporan mingguan](../reports/weekly/minggu-14.md) · [Pembagian tahap akhir](issue-task-map.md)

## Penerimaan akhir

Feature freeze dan UI freeze berlaku. Kandidat integrasi ke main sudah diuji secara lokal. Bukti deployment, audit akses live, dan UAT akan ditambahkan setelah hasil aktual tersedia. Samuel memakai bantuan Codex untuk penyelarasan draf dan verifikasi konsistensi bukti. Tim memeriksa hasil serta atribusi sebelum pengumpulan.
