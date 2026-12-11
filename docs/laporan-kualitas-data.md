# Laporan Kualitas Data Survei Kos Toba

## Cakupan data aktif

Laporan ini merujuk ke sumber aktif `data/raw/SurveyKosTobaNew.csv` dan manifest
`data/quality/survey_quality_v1.json`. Raw tidak diubah oleh pipeline.

| Lapisan / pemeriksaan | Hasil |
|---|---:|
| Raw | 594 baris, 35 kolom |
| Staging `survey_clean_v1.csv` | 569 baris, 109 kolom |
| Sel kosong di staging | 557 |
| Baris accepted (`accepted_for_analysis = 1`) | 557 |
| Baris rejected | 12 |
| Fact warehouse | 557 baris; seluruhnya accepted |
| Model-ready | 523 |
| Exact duplicate di staging | 0 |
| Duplikasi logis di staging | 0 |
| Kandidat anomali harga berbasis IQR | 27 |
| Batas IQR | Rp175.000 - Rp1.175.000 |

Perbedaan 594 raw dan 569 staging berasal dari proses normalisasi: 1 entitas non-kos dan 24
baris kos duplikat dibuang. Variasi nama kos distandarkan sebelum pemeriksaan duplikasi.

## Ringkasan empat dimensi

| Dimensi | Bukti pada data aktif | Pemrosesan |
|---|---|---|
| Completeness | 50 sel kosong pada raw; 557 sel kosong pada staging, semuanya `rejection_reason` pada accepted | Nilai kategori dan jarak yang diperlukan dinormalisasi atau diimputasi; blank `rejection_reason` berarti tidak ada alasan penolakan |
| Validity | 558 baris lolos pemeriksaan numerik; 567 baris kos berstatus aktif; 557 accepted | Domain analisis mensyaratkan harga dan luas kamar logis serta kos beroperasi |
| Consistency | Jarak disimpan dalam meter; kategori keamanan, kamar mandi, parkir, aturan malam, dan lantai dikanonisasi | Satuan, kategori, dan kontradiksi antarfitur diselaraskan |
| Uniqueness | 0 exact duplicate dan 0 logical duplicate pada 569 staging rows | 24 duplikasi kos dikeluarkan saat ETL; staging akhir berisi baris unik |

## Status validasi dan penolakan

Sebanyak 12 baris staging ditolak. Rincian `rejection_reason` yang saling eksklusif:

| Alasan | Baris |
|---|---:|
| Luas kamar tidak logis | 6 |
| Harga bulanan tidak logis | 4 |
| Harga dan luas tidak logis serta kos tidak beroperasi | 1 |
| Kos tidak beroperasi | 1 |

Flag `price_anomaly_iqr` menandai 27 kandidat nilai di luar batas IQR, tetapi kandidat tersebut
tidak otomatis dihapus dari EDA accepted. `model_ready` adalah subset terpisah untuk kesiapan
pemodelan, bukan pengganti kohort analisis accepted.

Staging memuat 27 kandidat IQR. Warehouse hanya memuat 557 baris accepted, sehingga fact
memuat 22 flag IQR; lima kandidat lainnya berada pada 12 baris rejected dan tidak masuk fact.

## Verifikasi sumber

```text
Raw: 594
Staging: 569
Accepted: 557
Rejected: 12
Warehouse fact: 557 accepted
Model-ready: 523
Exact/logical duplicates: 0/0
Missing staging: 557 (rejection_reason pada accepted)
```

Angka staging, accepted, dan model-ready di atas dicatat pada manifest aktif dan diverifikasi
terhadap CSV staging serta warehouse SQLite. Detail implementasi pembersihan dapat direproduksi
dengan `python etl/normalize_survey.py` dan `python etl/run_survey_star_schema.py`.
