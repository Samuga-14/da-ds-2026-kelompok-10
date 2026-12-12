# Data (`da-ds-2026-kelompok-10`)

Folder ini menyimpan sumber data mentah (`raw/`), data hasil pembersihan & normalisasi (`staging/`), laporan kualitas data terstruktur (`quality/`), pembagian train/test split (`split_ids.csv`), serta database SQLite Star Schema Data Warehouse.

## Daftar Dataset & File Utama Saat Ini

| Path File | Baris & Kolom | Peran / Keterangan |
|---|---|---|
| `data/raw/SurveyKosTobaNew.csv` | **594 baris, 35 kolom** | **Sumber data primer utama terbaru** hasil survei Google Form Kos Kabupaten Toba ($\ge 500$ baris data primer; tidak boleh diedit/ditimpa oleh ETL). |
| `data/raw/Survey_Kos_Fix.csv` | 569 baris, 35 kolom | Arsip batch sebelumnya sebelum penambahan 25 responden akhir. |
| `data/raw/Survey_Kos.csv` | 928 baris, 35 kolom | Arsip dataset survei versi lama. |
| `data/raw/data_fix.csv` | 328 baris, 44 kolom | Arsip batch awal survei. |
| `data/staging/survey_clean_v1.csv` | **569 baris, 109 kolom** | Output staging bersih hasil `python etl/normalize_survey.py` (557 sel kosong, semuanya `rejection_reason` pada accepted; jarak dalam meter `_m`, 7 kolom `klasifikasi_jarak_*`, `kategori_lantai`, pembersihan logis ketat, dan flag kualitas). |
| `data/quality/survey_quality_v1.json` | JSON Report | Ringkasan kualitas data; kohort aktif mencatat **557 accepted**, **523 model-ready**, 0 exact/logical duplicate, dan 27 flag anomali IQR. |
| `data/tobakost_survey_warehouse.db` | **557 baris fact accepted** | Database canonical survei aktif yang dibangun oleh `python etl/run_survey_star_schema.py` dari DDL resmi. |
| `data/tobakost_warehouse.db` | **600 baris fact legacy** | Database legacy dari pipeline Google Form lama; tidak lagi menjadi database canonical atau disalin oleh pipeline survei aktif. |
| `data/split_ids.csv` | **523 baris** (`418 train` / `105 test`) | Menyimpan pembagian ID unit kos model-ready (`train` 80% / `test` 20% dengan `random_state=42`); seluruh ID cocok dengan 523 baris `model_ready` di warehouse aktif. |

## Cara Menjalankan Pipeline Data Survei (Reproducible)

```powershell
python etl/run_survey_star_schema.py --full
python -m unittest discover -s tests -v
```

Untuk mengimpor CSV survei lokal dengan skema yang sama, letakkan file di `data/raw/` lalu jalankan `python etl/run_survey_star_schema.py --source "data/raw/survei.csv"`. ETL membaca CSV sumber, membentuk staging dan log kualitas, lalu memvalidasi integritas SQLite, kunci asing, serta jumlah fact sebelum menerbitkan warehouse.

`POST /api/run-etl` memakai sumber survei baku dan melatih ulang model yang dipakai aplikasi. `POST /api/kos` menambah baris ke SQLite untuk pengujian admin. Baris tambahan perlu disimpan pada sumber survei yang dikelola sebelum refresh karena pembangunan ulang mengganti isi warehouse. Kedua operasi membutuhkan header `X-API-Key` yang cocok dengan `TOBAKOST_ADMIN_API_KEY`. Tab Warehouse menyediakan ekspor CSV dari baris dashboard yang sudah difilter melalui akses baca publik.

## Dokumentasi Terkait
- [docs/data-dictionary.md](../docs/data-dictionary.md) — Kamus data lengkap seluruh kolom staging, satuan, dan aturan normalisasi.
- [docs/laporan-kualitas-data.md](../docs/laporan-kualitas-data.md) — Laporan pemeriksaan kualitas data sebelum dan sesudah preprocessing ketat.
- [docs/laporan-eda.md](../docs/laporan-eda.md) — Laporan Exploratory Data Analysis (EDA) dan 5 temuan utama pada survei kos Kabupaten Toba.
