# Data Warehouse Skema Bintang (`warehouse/`)

Folder ini menjadi sumber kebenaran (*single source of truth*) untuk struktur **Data Warehouse Skema Bintang (Star Schema)** dan Entity-Relationship Diagram (ERD) proyek TobaKost.
`warehouse/ddl/star_schema.sql` dijalankan langsung oleh pipeline survei aktif.

## Struktur Artefak Warehouse

- [ddl/star_schema.sql](./ddl/star_schema.sql) — Kontrak DDL tabel fakta (`fact_sewa_kos`), 4 tabel dimensi (`dim_lokasi`, `dim_spesifikasi_kamar`, `dim_fasilitas_aturan`, `dim_kontrak_sewa`), primary/foreign keys, dan view analitik (`vw_mart_kos_lengkap`).
- [erd/star_schema.mmd](./erd/star_schema.mmd) — Diagram ERD dalam format Mermaid.

## Implementasi Warehouse Survei Riil (`data/tobakost_survey_warehouse.db`)

Pipeline `python etl/run_survey_star_schema.py` memuat **557 baris** unit kos aktif yang lolos validasi dasar (`accepted_for_analysis = 1`) dari `data/staging/survey_clean_v1.csv` (sumber aktif `data/raw/SurveyKosTobaNew.csv`, 594 baris) ke dalam skema bintang berikut:

1. **`dim_lokasi`:** 14 kolom; menyimpan `id_lokasi` (PK), lokasi, tujuan, dan flag one-hot tujuan/tempat makan.
2. **`dim_spesifikasi_kamar`:** 30 kolom; menyimpan spesifikasi kamar, fasilitas, dan `jenis_kos`.
3. **`dim_fasilitas_aturan`:** 48 kolom; menyimpan kategori penghuni, penyewa, utilitas, fasilitas, aturan, dan flag one-hot.
4. **`dim_kontrak_sewa`:** 7 kolom; menyimpan periode, penanda tahunan, tahun mulai, dan faktor konversi.
5. **`fact_sewa_kos`:** 43 kolom; menyimpan key, tarif, jarak, skor, koordinat, dan flag kualitas.
6. **`vw_mart_kos_lengkap`:** View denormalisasi hasil join `fact_sewa_kos` dengan keempat tabel dimensi untuk konsumsi langsung oleh modul analitik dashboard dan eksperimen Machine Learning.

Pipeline membangun database pengganti sementara, menjalankan DDL, memuat data dengan `to_sql(..., if_exists="append")`,
memvalidasi integrity/FK, lalu mengganti database canonical secara atomik. Database canonical tidak dihapus sebelum
pengganti lolos validasi. Pipeline survei aktif tidak lagi menyalin database ke `data/tobakost_warehouse.db`.

`data/tobakost_warehouse.db` tetap ada sebagai database legacy dari `etl/run_etl_star_schema.py` dan tidak menjadi
sumber canonical untuk API atau model.
