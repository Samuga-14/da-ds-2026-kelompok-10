# Ablation fitur dan validasi antar-kecamatan (#133)

Random Forest dengan parameter tetap diuji pada partisi latih dari snapshot data `6f027fe`. Eksperimen memakai scikit-learn 1.9.1 dan parameter `n_estimators=150`, `max_depth=6`, `min_samples_leaf=2`, `random_state=42` dan `n_jobs=1`. Imputasi jarak pada setiap fold memakai median kecamatan dari bagian latih dan median latih keseluruhan sebagai cadangan. Indeks aksesibilitas dihitung kembali setelah imputasi.

| Kohort | Observasi | Latih | Holdout untuk #112 | Ukuran lima fold validasi |
| --- | ---: | ---: | ---: | --- |
| Utama dengan filter IQR survei | 523 | 418 | 105 | 84, 84, 84, 83, 83 |
| Sensitivitas tanpa filter IQR survei | 544 | 435 | 109 | 87, 87, 87, 87, 87 |

Skenario memakai model, parameter dan fold yang sama. Blok fasilitas mencakup fasilitas, keamanan, aturan, utilitas, dan skor kelengkapan. Blok jarak mencakup empat jarak dan indeks aksesibilitas. Daftar fitur persis dan hash input tersedia di [protokol 523](cohort-523/protocol.json) dan [protokol 544](cohort-544/protocol.json). Kedua holdout disimpan untuk #112.

## Ablation

| Kohort | Skenario | Fitur | Rerata MAE CV | SD antar-fold | Δ MAE vs lengkap |
| --- | --- | ---: | ---: | ---: | ---: |
| 523 | Lengkap | 21 | Rp82.414 | Rp4.590 | Rp0 |
| 523 | Tanpa blok fasilitas dan skor | 8 | Rp98.446 | Rp12.010 | +Rp16.032 |
| 523 | Tanpa blok jarak dan indeks | 16 | Rp80.799 | Rp5.111 | −Rp1.615 |
| 544 | Lengkap | 21 | Rp87.779 | Rp10.063 | Rp0 |
| 544 | Tanpa blok fasilitas dan skor | 8 | Rp120.551 | Rp19.305 | +Rp32.771 |
| 544 | Tanpa blok jarak dan indeks | 16 | Rp84.840 | Rp9.241 | −Rp2.939 |

Menghapus blok fasilitas menaikkan MAE pada kelima fold di kedua kohort. Menghapus blok jarak menurunkan MAE pada empat dari lima fold di kedua kohort. Efek blok jarak bervariasi antar-fold. Rerata dari satu model dengan parameter tetap membantu menentukan eksperimen lanjutan. Kontrak produksi tetap 21 fitur sampai tim menyepakati perubahan.

## Validasi antar-kecamatan

Setiap fold menahan satu kecamatan utuh dari partisi latih dan memakai 21 fitur. MAE agregat berbobot menghitung kontribusi tiap kecamatan sesuai jumlah observasinya. Seluruh observasi berasal dari satu periode survei. Perbandingan kecamatan perlu memperhatikan ukuran sampel masing-masing, terutama fold kecil.

| Kecamatan | n validasi 523 | MAE 523 | n validasi 544 | MAE 544 |
| --- | ---: | ---: | ---: | ---: |
| Ajibata | 21 | Rp53.614 | 20 | Rp55.951 |
| Balige | 159 | Rp99.503 | 172 | Rp98.810 |
| Bonatua Lunasi | 6 | Rp35.392 | 5 | Rp39.879 |
| Borbor | 20 | Rp132.481 | 19 | Rp133.527 |
| Habinsaran | 13 | Rp100.802 | 14 | Rp94.793 |
| Laguboti | 103 | Rp85.644 | 108 | Rp93.991 |
| Lumban Julu | 10 | Rp57.534 | 8 | Rp45.735 |
| Nassau | 4 | Rp56.867 | 6 | Rp55.687 |
| Parmaksian | 8 | Rp53.098 | 4 | Rp56.629 |
| Pintu Pohan Meranti | 5 | Rp56.074 | 5 | Rp68.258 |
| Porsea | 28 | Rp65.021 | 28 | Rp68.919 |
| Siantar Narumonda | 10 | Rp66.501 | 8 | Rp71.597 |
| Sigumpar | 4 | Rp40.881 | 8 | Rp68.259 |
| Silaen | 15 | Rp71.083 | 16 | Rp94.331 |
| Tampahan | 9 | Rp71.258 | 7 | Rp97.679 |
| Uluan | 3 | Rp47.081 | 7 | Rp51.113 |
| **MAE berbobot** | **418** | **Rp85.997** | **435** | **Rp90.106** |

## Reproduksi dan handoff #112

Gunakan versi dependensi pada `requirements.txt`. Jalankan dari akar repositori dan pilih direktori hasil baru agar hasil lama tetap dapat diperiksa.

```powershell
$split544 = Join-Path $env:TEMP "tobakost-issue133-split-sensitivitas-544.csv"
python -m models.grouped_evaluation $split544 --include-price-outliers
python reports/ablation_issue133.py --split data/split_ids_ablation.csv --output "$env:TEMP/tobakost-issue133-replay-523"
python reports/ablation_issue133.py --split $split544 --output "$env:TEMP/tobakost-issue133-replay-544" --include-price-outliers
```

Rujuk hasil lengkap [523](cohort-523/) dan [544](cohort-544/). #112 memakai versi split yang disepakati dari #132, mempertimbangkan temuan ablation saat menyusun evaluasi empat model, dan memilih model dari MAE CV sebelum mengakses holdout. Jika bukti baru mengubah pengelompokan, ulangi evaluasi dengan split hasil revisi.
