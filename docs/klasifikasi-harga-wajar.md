# Kebijakan kewajaran harga dan simulasi (#22)

## Keputusan tim 12 Desember 2026

Gunakan model produksi yang ditunjuk oleh manifest aktif sebagai referensi kewajaran standar. Pada baseline `bd27f64`, modelnya **Gradient Boosting (Tuned)**. Kalkulator tetap dapat menampilkan prediksi algoritma pilihan pengguna untuk eksperimen. Nama algoritma, nilai prediksi pilihan, dan referensi kewajaran standar harus dapat dibedakan pada API dan tampilan.

Normalisasikan tarif aktual dan prediksi referensi ke Rupiah bulanan utuh. Hitung `(aktual - referensi) / referensi × 100`, lalu bulatkan persentase ke dua desimal sebelum menentukan kategori di server. Harga referensi harus positif dan valid agar dapat dipakai. Uji harga aktual yang hilang atau tidak valid dan referensi yang gagal dimuat, sehingga API tidak mengeluarkan kategori yang tidak bermakna.

| Selisih persen setelah pembulatan | Kategori |
| --- | --- |
| Di bawah −6,00% | Murah |
| −6,00% sampai +6,00%, termasuk kedua batas | Wajar |
| Di atas +6,00% | Mahal |

Sebagai contoh, jika referensi Rp100.000, Rp94.000 dan Rp106.000 sama-sama wajar. Angka ±6% adalah toleransi operasional terhadap estimasi model. Interval prediksi dan kesimpulan empiris tentang batas harga pasar memerlukan evaluasi tersendiri.

Gunakan satu implementasi klasifikasi di server untuk analytics, prediksi, simulator, dan storytelling. UI menampilkan kategori, warna, dan alasan rekomendasi dari kontrak API yang sama. Hapus hitung ulang kategori di browser dan aturan warna berbasis selisih Rp40.000. Simulator menggunakan estimator yang sama untuk baseline dan seluruh skenario upgrade dalam satu permintaan. Tampilkan model yang digunakan dan perubahan tarif sebagai estimasi model.

### Metrik holdout

`within_6pct_pct` pada Tab 9 adalah persentase kasus dengan `abs(aktual - prediksi) / aktual × 100 ≤ 6`. Bandingkan galat relatif tanpa pembulatan per kasus. Agregat publik dibulatkan ke 0,5 poin persentase. Klasifikasi kewajaran memakai **harga referensi** sebagai penyebut dan persentase per kasus yang dibulatkan dua desimal. Gunakan label terpisah. Pada holdout model produksi baseline, hasilnya **31/105** untuk galat relatif terhadap aktual (publik **29,5%**) dan **33/105** untuk simulasi aturan kewajaran terhadap referensi bulanan. Perhitungan ulang memakai artefak yang tersedia.

### Handoff ke Esthefany

| Issue | Pekerjaan yang perlu diverifikasi pada PR implementasi |
| --- | --- |
| #28 | Satukan aturan server, gunakan model manifest pada analytics dan uji batas inklusif, kasus sesudah pembulatan, tarif invalid, serta referensi model yang tidak tersedia. |
| #33 | Gunakan estimator yang sama untuk baseline dan upgrade. Verifikasi kombinasi kosong, fasilitas yang sudah aktif, input invalid, serta kesesuaian baseline dan delta dengan Tab 8. |
| #39 | Pisahkan prediksi eksperimen dari referensi standar. Gunakan kategori, warna, dan alasan API di UI. Hapus aturan Rp40.000 serta perbarui [dokumen API](dokumentasi-api-simulasi.md) setelah kontrak terintegrasi. |
| #45 | Selaraskan storytelling dengan klasifikasi referensi standar dan 557 observasi accepted atau subset berlabel. Periksa angka historis 923, klaim kausal/ROI, serta pengungkapan kelompok kecil sesuai [kebijakan #42](kebijakan-akses-data.md). |

Pada `bd27f64`, uji lokal mengonfirmasi batas ±6% inklusif. Analytics masih memakai `pred_rf`, sedangkan API prediksi dan simulator menggunakan prediksi atau baseline algoritma pilihan pengguna sebagai referensi. Tab 8 masih punya aturan warna Rp40.000. #22 tetap terbuka sampai jalur tersebut mengikuti keputusan yang sama, dan bukti integrasi API/UI untuk #28, #33, #39, serta #45 sudah diverifikasi.

## Audit historis sebelum keputusan

Audit #22 per 12 Desember 2026 pada snapshot `dc8cb18` dari `develop`.

| Komponen | Hasil pemeriksaan | Tindak lanjut |
| --- | --- | --- |
| Kewajaran harga (#28) | Backend dan kategori Tab 8 memakai selisih relatif terhadap prediksi. Rentang ?6% hingga +6%, termasuk kedua batas, masuk kategori wajar. API membulatkan persentase ke dua desimal sebelum klasifikasi. Tab 8 membandingkan persentase tanpa pembulatan, sehingga selisih yang sangat dekat dengan batas dapat menghasilkan kategori berbeda. Warna teks selisih di Tab 8 memakai batas Rp40.000. | Deskripsi #22 masih menyebut `?max(15%, MAE model)`. Persentase dan MAE dalam Rupiah memerlukan konversi sebelum dibandingkan. Tim perlu menyepakati satu aturan dan memperbarui kontrak yang berlaku. |
| Simulator fasilitas (#33) | Tab 8 memanggil `POST /api/simulate` dan memakai harga dasar serta dampak gabungan dari respons. `POST /api/predict` dan `POST /api/simulate` mengembalikan `fair_price_evaluation` saat tarif aktual disertakan. | Kontrak aktif dicatat dalam [dokumentasi API](dokumentasi-api-simulasi.md). Contoh endpoint pada issue perlu mengikuti kontrak aktif. |
| Rekomendasi (#39) | Respons API memuat `alasan_rekomendasi`. Tab 8 menghitung statusnya sendiri dan menampilkan kalimat tetap. | Esthefany menangani integrasi penjelasan ke UI dan sinkronisasi indikator di #39. |
| Storytelling (#45) | `GET /api/storytelling` terdaftar. Narasi di `get_storytelling_insights` masih menyebut 923 unit, sedangkan warehouse aktif berisi 557 observasi accepted. | Esthefany memvalidasi narasi terhadap 557 observasi dan memasangnya di Tab 6 melalui #45. |

Tabel historis di atas merekam perilaku prototipe sebelum keputusan tim. Gunakan keputusan di bagian atas untuk integrasi sekarang.
