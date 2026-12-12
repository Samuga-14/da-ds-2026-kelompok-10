# Dokumentasi API Prediksi dan Simulasi TobaKost

## 1. Pendahuluan

Dokumentasi ini menjelaskan penggunaan API Machine Learning pada aplikasi TobaKost untuk melakukan prediksi harga sewa kos dan simulasi penambahan fasilitas berdasarkan model regresi.

API menggunakan metode HTTP POST dengan format request dan response JSON.

[Kebijakan #22](klasifikasi-harga-wajar.md) menetapkan model manifest aktif (`Gradient Boosting (Tuned)`) sebagai referensi kewajaran standar dan ±6,00% inklusif (setelah pembulatan dua desimal di server) sebagai toleransi operasional. Kontrak di bawah sudah diselaraskan penuh untuk `#28`, `#33`, dan `#39`.

## 2. Endpoint API

| Endpoint | Method | Fungsi |
|---|---|---|
| `/api/predict` | POST | Prediksi harga sewa kos menggunakan model Machine Learning. |
| `/api/simulate` | POST | Simulasi perubahan estimasi harga akibat penambahan fasilitas dan evaluasi kewajaran harga. |

## 3. Endpoint Prediksi Harga

### URL
`POST /api/predict`

### Deskripsi
Endpoint ini digunakan untuk memprediksi harga sewa bulanan kos berdasarkan karakteristik fasilitas, ukuran kamar, dan aksesibilitas lokasi.

### Contoh Request

```json
{
  "algorithm": "Ridge Regression (L2 Tuned)",
  "luas_kamar_m2": 12,
  "jumlah_lantai": 1,
  "km_dalam": 1,
  "is_ac": 0,
  "is_wifi": 1,
  "ada_tv": 0,
  "ada_meja_belajar": 1,
  "parkir_mobil": 0,
  "dapur_pribadi": 0,
  "dapur_bersama": 1,
  "keamanan_penjaga": 0,
  "keamanan_cctv": 1,
  "bebas_24jam": 1,
  "listrik_termasuk": 0,
  "is_tahunan": 0,
  "jarak_ke_kampus_kantor_sekolah_terdekat_km": 0.5,
  "jarak_ke_pasar_km": 0.6,
  "jarak_krusial_km": 0.9,
  "jarak_ke_jalan_raya_m": 50
}
```

### Response

Respons prediksi mencakup:
- `status`
- `selected_algorithm` (algoritma pilihan pengguna untuk eksperimen)
- `predicted_monthly_rp` & `predicted_yearly_rp` (prediksi dari `selected_algorithm`)
- `reference_algorithm` & `reference_monthly_rp` (referensi kewajaran standar dari model manifest aktif, yaitu `Gradient Boosting (Tuned)`)
- `range_min_rp`, `range_max_rp`, `mae_rp`
- `skor_kelengkapan_fasilitas`, `indeks_aksesibilitas_lokasi`
- `best_algorithm`, `all_predictions`

Jika `actual_monthly_rp` (angka positif finite) dikirimkan, respons menyertakan `fair_price_evaluation` yang dihitung terhadap `reference_monthly_rp` (model manifest aktif) dengan field: `actual_monthly_rp`, `predicted_monthly_rp`, `reference_monthly_rp`, `reference_model`, `selisih_rp`, `selisih_persen` (dibulatkan 2 desimal), `threshold_persen` (`6.0`), `kategori_harga` (`murah` | `wajar` | `mahal`), `status_kewajaran`, `warna_indikator` (`emerald` | `blue` | `rose`), dan `alasan_rekomendasi`. Jika model referensi tidak tersedia, `fair_price_evaluation` bernilai `null` dan `fair_price_error` diisi penjelasan.

## 4. Endpoint Simulasi Fasilitas

### URL
`POST /api/simulate`

### Deskripsi
Endpoint ini digunakan untuk menghitung perubahan estimasi tarif kos setelah penambahan fasilitas menggunakan model Machine Learning.

Endpoint juga mendukung evaluasi kewajaran harga berdasarkan harga aktual dan prediksi model.

### Contoh Request

```json
{
  "algorithm": "Ridge Regression (L2 Tuned)",
  "luas_kamar_m2": 12,
  "jumlah_lantai": 1,
  "km_dalam": 1,
  "is_ac": 0,
  "is_wifi": 1,
  "ada_tv": 0,
  "ada_meja_belajar": 1,
  "parkir_mobil": 0,
  "dapur_pribadi": 0,
  "dapur_bersama": 1,
  "keamanan_penjaga": 0,
  "keamanan_cctv": 1,
  "bebas_24jam": 1,
  "listrik_termasuk": 0,
  "is_tahunan": 0,
  "jarak_ke_kampus_kantor_sekolah_terdekat_km": 0.5,
  "jarak_ke_pasar_km": 0.6,
  "jarak_krusial_km": 0.9,
  "jarak_ke_jalan_raya_m": 50,
  "actual_monthly_rp": 600000,
  "upgrades": [
    "is_ac",
    "km_dalam"
  ]
}
```

### Parameter Utama

| Parameter | Tipe | Keterangan |
|---|---|---|
| `algorithm` | String | Algoritma yang digunakan. Jika tidak dikirim, backend menggunakan best algorithm. |
| `luas_kamar_m2` | Number | Luas kamar dalam meter persegi. |
| `jumlah_lantai` | Integer | Jumlah lantai. |
| `actual_monthly_rp` | Number | Harga aktual bulanan untuk evaluasi kewajaran harga. Opsional. |
| `upgrades` | Array | Daftar fasilitas yang ingin disimulasikan. Opsional. |

Fitur upgrade yang didukung:
- `km_dalam`
- `is_ac`
- `is_wifi`
- `ada_tv`
- `ada_meja_belajar`
- `parkir_mobil`
- `dapur_pribadi`
- `dapur_bersama`
- `keamanan_penjaga`
- `keamanan_cctv`
- `bebas_24jam`
- `listrik_termasuk`

### Struktur Response

Respons simulasi mencakup:
- `status`
- `simulation_algorithm` & `selected_algorithm` (estimator yang sama dipakai untuk baseline, tiap upgrade individual, dan kombinasi upgrade)
- `reference_algorithm` & `reference_monthly_rp` (referensi kewajaran standar dari model manifest aktif)
- `baseline_monthly_rp`
- `combined_upgrade_monthly_rp`
- `combined_delta_rp`
- `simulations` (kosong jika `upgrades: []`; fasilitas yang sudah aktif bernilai `previously_active: true` dan `delta_monthly_rp: 0`)
- `fair_price_evaluation` (opsional bila `actual_monthly_rp` dikirim; dievaluasi terhadap `reference_monthly_rp` dengan aturan ±6,00% inklusif)
- `limitations`

Setiap elemen dalam `simulations` mencakup:
- `feature`
- `label`
- `previously_active`
- `simulated_monthly_rp`
- `delta_monthly_rp`
- `delta_pct`
- `recommendation`

Jika `actual_monthly_rp` disertakan, respons juga memuat `fair_price_evaluation`.

## 5. Evaluasi Kewajaran Harga

Objek `fair_price_evaluation` berisi:
- `actual_monthly_rp`
- `predicted_monthly_rp`
- `selisih_rp`
- `selisih_persen`
- `threshold_persen`
- `kategori_harga`
- `status_kewajaran`
- `alasan_rekomendasi`

Kategori kewajaran harga:
- `murah`: harga aktual lebih rendah dari prediksi melebihi ambang toleransi.
- `wajar`: harga berada dalam ambang toleransi.
- `mahal`: harga aktual lebih tinggi dari prediksi melebihi ambang toleransi.

Ambang toleransi default adalah ±6%.

## 6. Alasan Rekomendasi

Field `alasan_rekomendasi` menjelaskan alasan klasifikasi harga berdasarkan perbandingan harga aktual dan prediksi model.

Field `recommendation` menjelaskan dampak estimasi harga dari penambahan fasilitas tertentu.

Kedua informasi tersebut ditampilkan pada halaman Evaluasi Kewajaran Harga dan Simulasi Nilai Tambah Upgrade Fasilitas.

## 7. Validasi dan Penanganan Error

Request harus:
- Menggunakan HTTP POST.
- Mengirim body JSON UTF-8 yang valid.
- Menggunakan JSON object sebagai root payload.
- Memiliki ukuran request maksimal 1 MB.

| HTTP Status | Kondisi |
|---|---|
| 200 | Request berhasil diproses. |
| 400 | Request tidak valid, JSON salah, atau parameter tidak sesuai. |
| 404 | Endpoint tidak ditemukan. |
| 503 | Model Machine Learning tidak tersedia. |
| 500 | Terjadi kesalahan internal server. |

Contoh response error:

```json
{
  "status": "error",
  "message": "Body JSON harus berupa object."
}
```

## 8. Catatan Keterbatasan

Hasil simulasi merupakan perubahan prediksi berdasarkan pola data survei dan model Machine Learning. Hasil tersebut tidak menjamin bahwa penambahan fasilitas akan menghasilkan kenaikan pendapatan aktual dengan nilai yang sama.

Estimasi harga digunakan sebagai alat bantu analisis dan pengambilan keputusan, bukan sebagai jaminan harga pasar.
