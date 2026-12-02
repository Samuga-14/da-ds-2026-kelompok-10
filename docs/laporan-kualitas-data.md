# Laporan Kualitas Data Survei Kos Toba (`SurveyKosTobaNew.csv`)

## Ringkasan

Dataset mentah utama yang dianalisis adalah `data/raw/SurveyKosTobaNew.csv` dengan **594 baris** dan
**35 kolom** (telah melampaui syarat minimum $\ge 500$ baris data primer baik pada level data mentah,
data warehouse, maupun subset pelatihan model). File raw tidak diubah. Pipeline preprocessing &
pembersihan logis ketat (`etl/normalize_survey.py`) menghasilkan dataset staging bersih pada
`data/staging/survey_clean_v1.csv` (**594 baris**, **74 kolom** fitur & metadata kualitas) serta
laporan audit terstruktur pada `data/quality/survey_quality_v1.json`.

## Temuan Utama

| Pemeriksaan | Hasil |
|---|---:|
| Jumlah baris raw (`SurveyKosTobaNew.csv`) | **594** |
| Jumlah baris staging (`survey_clean_v1.csv`) | **594** |
| Exact duplicate | 0 |
| Duplikasi logis (`duplicate_logis`) | 39 baris terlibat (**555 baris unik murni**) |
| Kandidat outlier IQR (`price_anomaly_iqr`) | 29 (`Rp175.000` – `Rp1.175.000`) |
| Lolos analisis dasar & validasi logis (`accepted_for_analysis`) | **581** ($\ge 500$) |
| Siap pemodelan baseline (`model_ready`) | **509** (`407 train` / `102 test`, $\ge 500$) |
| Baris ditolak oleh validasi logis ketat (`rejection_reason != ""`) | 13 |

## Pengukuran 4 Dimensi Kualitas Data (Sebelum vs Sesudah Preprocessing Ketat)

| Dimensi Kualitas | Sebelum Preprocessing (Raw) | Sesudah Preprocessing (Staging) | Tindakan Normalisasi & Cleaning Logis |
|---|---|---|---|
| **1. Completeness** | **50 sel kosong** (`biaya_tambahan` 37, `biaya_sewa_sudah_mencakup` 6, `status_penyewa` 4, `ada_biaya_tambahan` 2, `fasilitas_cuci_jemur` 1) + **13 baris** `jarak_laundry_m = 0` m + **1 baris** jarak kampus tanpa angka (`'Kantor'`) | **0 sel kosong** (100% terisi) & **0 jarak fasilitas eksternal bernilai 0 m** | Imputasi jarak kosong dan jarak fasilitas eksternal `0` m dengan median kecamatan setempat; kategori kosong dipetakan ke nilai default kanonik (`Tidak Disebutkan`, `Tidak`, `0`) |
| **2. Validity** | Ekspresi dimensi (`4x4`, `3,5x5`, `4*3`), input panjang 1 sisi (`2`, `3`, `3 m2`, `3 meter`, `4 m`), luas rumah utuh (`42`–`2000` m²), lantai `bawah tanah` & lantai `9`, harga singkat (`7`, `250`–`900`, `10000`–`70000`), entitas non-kos (`'Bukan kos tapi rumah keluarga'`) | **582 baris** valid secara numerik & domain; **592 baris** kos aktif; **581 baris** lolos ke warehouse (`fact_sewa_kos`) | Evaluasi perkalian $P \times L$; konversi input 1 sisi ($1,5 \le s \le 4,0\text{ m}$) menjadi luas persegi $s^2$; penolakan luas tidak logis (`< 4` atau `> 36` m² — 7 baris), harga bulanan tidak logis (`< Rp150.000` atau `> Rp5.000.000` — 6 baris), dan entitas non-kos (1 baris) |
| **3. Consistency** | Satuan jarak campuran (`km` vs `m`), harga berformat titik (`750.000`), biaya tambahan `'100rb'` atau `'Tidak'` tetapi nominal `8150000`/`50000`, fasilitas kamar kontradiktif (`'Kamar Kosong'` + furnitur), kloset ganda (`'Toilet duduk, Toilet Jongkok'`), kategori ganda (`CCTV Saja` vs `CCTV`) | **100% konsisten** dalam satuan meter (`_m` + klasifikasi jarak 4 tingkat), Rupiah bulat, dan konsistensi silang antar-kolom | Pembersihan kontradiksi `'Kamar Kosong'` (3 baris) & dual kloset duduk+jongkok (5 baris); rekonsiliasi `ada_biaya_tambahan` vs `biaya_tambahan_rp`; penyeragaman `CCTV Saja` -> `CCTV`, `Dalam` -> `dalam`, `Mobil` -> `Mobil & Motor`, serta perapian spasi ganda nama kos (`'Kos  birong'` -> `'Kos Birong'`) |
| **4. Uniqueness** | 0 exact duplicate; variasi ejaan nama kos & desa/kelurahan (`Pintubosi` vs `Pintu Bosi`, `Balige 1` vs `Balige I`) | **0 exact duplicate**; **39 baris** ditandai sebagai `duplicate_logis` (**555 baris unik murni**) | Standarisasi nama kos dan desa/kelurahan sebelum pengecekan duplikasi logis; baris duplikasi logis diberi flag tanpa dihapus dari staging |

## Verifikasi Teknis

```text
python etl/normalize_survey.py
raw_rows=594, staging_rows=594, staging_columns=74, exact_duplicates=0
logical_duplicate_rows=39, price_anomaly_iqr=29
accepted_for_analysis=581, model_ready=509

python etl/run_survey_star_schema.py
Fact rows: 581
Model-ready rows: 509

python -m unittest discover -s tests -v
Ran 22 tests in 3.600s - OK
```
