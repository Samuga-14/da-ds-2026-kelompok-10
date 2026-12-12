# Audit integrasi kewajaran harga, simulator, dan storytelling

Audit #22 per 12 Desember 2026 pada snapshot `dc8cb18` dari `develop`.

| Komponen | Hasil pemeriksaan | Tindak lanjut |
| --- | --- | --- |
| Kewajaran harga (#28) | Backend dan kategori Tab 8 memakai selisih relatif terhadap prediksi. Rentang ?6% hingga +6%, termasuk kedua batas, masuk kategori wajar. API membulatkan persentase ke dua desimal sebelum klasifikasi. Tab 8 membandingkan persentase tanpa pembulatan, sehingga selisih yang sangat dekat dengan batas dapat menghasilkan kategori berbeda. Warna teks selisih di Tab 8 memakai batas Rp40.000. | Deskripsi #22 masih menyebut `?max(15%, MAE model)`. Persentase dan MAE dalam Rupiah memerlukan konversi sebelum dibandingkan. Tim perlu menyepakati satu aturan dan memperbarui kontrak yang berlaku. |
| Simulator fasilitas (#33) | Tab 8 memanggil `POST /api/simulate` dan memakai harga dasar serta dampak gabungan dari respons. `POST /api/predict` dan `POST /api/simulate` mengembalikan `fair_price_evaluation` saat tarif aktual disertakan. | Kontrak aktif dicatat dalam [dokumentasi API](dokumentasi-api-simulasi.md). Contoh endpoint pada issue perlu mengikuti kontrak aktif. |
| Rekomendasi (#39) | Respons API memuat `alasan_rekomendasi`. Tab 8 menghitung statusnya sendiri dan menampilkan kalimat tetap. | Esthefany menangani integrasi penjelasan ke UI dan sinkronisasi indikator di #39. |
| Storytelling (#45) | `GET /api/storytelling` terdaftar. Narasi di `get_storytelling_insights` masih menyebut 923 unit, sedangkan warehouse aktif berisi 557 observasi accepted. | Esthefany memvalidasi narasi terhadap 557 observasi dan memasangnya di Tab 6 melalui #45. |

Ambang yang tercatat di sini adalah perilaku prototipe yang diverifikasi. Kesepakatan atas aturan #22 dan integrasi #39/#45 masih diperlukan sebelum checklist induk selesai.
