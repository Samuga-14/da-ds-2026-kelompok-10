# Eksperimen hedonik grouped OLS dan Ridge (#29)

Eksperimen ini menggunakan **40 fitur hedonik** untuk menjelaskan hubungan kondisional dengan tarif bulanan. Model produksi #112 mempertahankan **21 fitur** dan artefak rilisnya. [Laporan MLR sebelumnya](../../../docs/laporan-multiple-linear-regression.md), [notebook historis](../../../notebooks/04_multiple_linear_regression.ipynb), dan [JSON historis](../../../models/mlr_coefficients.json) menyimpan hasil split acak sebagai arsip.

## Data, preprocessing, dan pemilihan model

- Baseline `865100d` memakai kohort primer #132 dengan 523 observasi. Manifest split menetapkan **418 latih, 105 holdout, dan lima fold CV per grup properti** pada partisi latih. Grup ditentukan dari proksi nama kos ternormalisasi, kecamatan, dan desa/kelurahan. Identitas fisik yang ambigu masih menjadi keterbatasan.
- Set fitur memuat 25 kolom dasar hedonik historis dan 15 dummy kecamatan. Nama dan ID kos, kode grup, label partisi, target serta kolom prediksi model dikeluarkan dari prediktor. Periode sewa, jarak dalam meter, ukuran kamar, fasilitas, dan kontrol kategoris dipertahankan.
- Setiap fold mengisi jarak dengan median kecamatan dari bagian latih, lalu median global latih. Status penyewa yang kosong atau di luar kategori terdukung memakai modus kecamatan latih, lalu modus global latih. Dummy kecamatan ditentukan dari bagian latih. Pada fit akhir, aturan yang sama dipelajari dari 418 data latih. Holdout tidak memiliki kecamatan yang absen dari data latih.
- Cakupan kategori referensi pada fit akhir meliputi Balige, Putra, Pekerja, keamanan dan parkir tanpa fasilitas, tanpa fasilitas dapur, serta ada batas jam malam. Matriks akhir memiliki rank 41 saat intercept disertakan.
- OLS memakai konfigurasi standar. Ridge memakai StandardScaler yang di-fit hanya pada bagian latih dan menguji alpha 0,5, 1, 2, 5, dan 10 pada lima fold yang sama. Model dan alpha dipilih berdasarkan mean CV MAE sebelum evaluasi holdout. **Ridge dengan alpha 10** memiliki mean CV MAE terendah di antara dua kandidat hedonik.

| Model hedonik | CV MAE (Rp) | Holdout MAE (Rp) | Holdout RMSE (Rp) | Holdout MAPE | Holdout R² |
| --- | ---: | ---: | ---: | ---: | ---: |
| OLS | 78.727,88 | 74.556,66 | 91.986,50 | 11,03% | 0,6793 |
| Ridge (alpha 10) | 78.302,84 | 74.303,62 | 91.771,73 | 10,99% | 0,6808 |

Selisih holdout MAE sekitar Rp253 pada snapshot ini. Angka itu menggambarkan perbedaan pada holdout yang diperiksa, tanpa menyimpulkan bahwa keunggulan tersebut akan bertahan pada populasi lain.

## Persamaan dan interpretasi

Untuk kedua model, `prediksi tarif bulanan = intercept + Σ(slope × nilai fitur)`. Intercept OLS **Rp300.388,38** dan Ridge **Rp301.922,11**. Keduanya menyatakan titik dasar matematis pada vektor prediktor nol dan kategori referensi. Nilai tersebut tidak mewakili harga kos yang bisa diasumsikan tersedia karena, misalnya, luas kamar nol tidak realistis. Koefisien Ridge dikembalikan dari skala standardisasi ke satuan input asal. Prediksi dari persamaan yang dikembalikan sudah dicocokkan dengan output pipeline Ridge.

[JSON agregat](mlr_coefficients_grouped.json) memuat seluruh 40 slope OLS dan Ridge, intercept, metrik, hash sumber/split, serta versi paket. Enam contoh berikut menahan seluruh prediktor lain tetap, termasuk total fasilitas bila relevan. Koefisien menunjukkan asosiasi kondisional dan tidak menetapkan efek kausal.

| Perubahan input | OLS (Rp/bulan) | Ridge (Rp/bulan) |
| --- | ---: | ---: |
| Luas kamar bertambah 1 m² | +8.364,13 | +8.191,62 |
| Ada AC dibanding tanpa AC | +219.999,91 | +215.415,44 |
| Kamar mandi dalam dibanding kategori tanpa kamar mandi dalam | +39.280,58 | +37.822,22 |
| Ada Wi-Fi dibanding tanpa Wi-Fi | +66.345,30 | +65.769,84 |
| Penyewa mahasiswa dibanding pekerja | −18.900,72 | −17.662,00 |
| Jarak ke jalan raya bertambah 1 meter | −46,31 | −44,91 |

## Reproduksi dan handoff #38

Dari root repo, dengan data survei dan warehouse melalui jalur internal yang berizin, jalankan:

```powershell
python -m models.mlr_grouped_candidate
```

Keluaran default berada di `models/artifacts/issue-29-grouped/` dan diabaikan Git. Runner menolak menimpa folder keluaran yang sudah ada. [Notebook grouped](../../../notebooks/04b_mlr_grouped.ipynb) membaca artefak agregat yang tercatat untuk meninjau persamaan, tabel, dan metrik.

`holdout_predictions.csv` disiapkan untuk #38. File internal ini berisi **210 baris** yang mencakup 105 kasus per model, dengan kolom `id_kost`, `model`, `actual_rp`, `predicted_rp`, dan `residual_rp` (aktual dikurangi prediksi). ID cocok dengan partisi uji #132. Tidak ada overlap grup antara latih dan holdout. Metrik yang dihitung ulang dari CSV cocok dengan JSON agregat. Bagikan CSV hanya melalui jalur internal sesuai [kebijakan #42](../../../docs/kebijakan-akses-data.md). Untuk regresi historis, gunakan artefak historis dan labeli split acaknya secara terpisah.

Kandidat awal berasal dari paket V2 Esthefany. Samuel menyesuaikan kandidat dengan repository pada baseline ini, menyiapkan pengujian train-only, menjalankan eksperimen, dan mendokumentasikan hasil. Pekerjaan MLR historis yang sudah terintegrasi dipertahankan.
