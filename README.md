# TobaKost Analytics & ML — Arsitektur Paket A (Ringan & Cepat)

Proyek Terintegrasi **Data Analitik & Data Science** — Institut Teknologi Del.  
Judul: **Analisis Faktor Penentu Tarif dan Prediksi Harga Sewa Kos Menggunakan Algoritma Machine Learning Berdasarkan Spesifikasi Fasilitas dan Aksesibilitas Lokasi di Kabupaten Toba**

## Struktur Folder Proyek (Paket A Modular — Tanpa Streamlit)

Repository ini menggunakan scaffold struktur akademik wajib pada folder `data/`, `etl/`,
`warehouse/`, `notebooks/`, `models/`, `app/`, `paper/`, `reports/weekly/`, dan `docs/`.
Kode prototype dan backend tetap dipertahankan dalam struktur yang sama agar dashboard dapat
dijalankan tanpa migrasi folder tambahan.

```text
da-ds-2026-kelompok-10/
├── server.py                              # Launcher kompatibilitas
├── backend/
│   ├── main.py                             # Entrypoint backend berlapis
│   ├── api/http.py                         # HTTP adapter dan REST handler
│   ├── api/routes.py                       # Katalog route publik/admin
│   ├── core/config.py                      # Konfigurasi backend
│   ├── db/warehouse.py                     # Boundary akses warehouse
│   └── services/analytics.py               # Boundary service analytics
├── services/                               # Implementasi service yang dipakai backend
├── run_paket_a.bat                        # Klik 2x di Windows untuk langsung menjalankan server & membuka browser
├── requirements.txt                       # Library Python ringan (pandas, numpy, scikit-learn)
├── frontend/
│   ├── index.html                          # Markup dashboard
│   ├── css/app.css                         # Styling dashboard
│   └── js/app.js                           # Orkestrasi UI dan visualisasi
├── data/
│   ├── raw/                                # Sumber data asli, tidak ditimpa ETL
│   ├── staging/                            # Area transformasi/validasi sementara
│   ├── warehouse/                          # Lokasi warehouse untuk deployment berikutnya
│   ├── dummy_data_gform_kos_toba_600.csv  # Dataset survei Google Form 600 responden (36 kolom)
│   └── tobakost_warehouse.db              # Generated lokal oleh ETL (tidak di-commit)
├── etl/
│   └── run_etl_star_schema.py             # Pipeline ETL otomatis (CSV Google Form -> SQLite Star Schema)
└── models/
    ├── artifacts/                          # Folder artefak rilis per versi (releases/<release_id>/, tidak di-commit)
    ├── registry/                           # Manifest penunjuk rilis aktif (model_manifest.json, tidak di-commit)
    ├── train_models.py                     # Entrypoint pelatihan & publikasi rilis grouped 5-fold CV
    ├── train_grouped_candidate.py          # Pelatihan & evaluasi 4 algoritma pada grouped split (418 train / 105 holdout)
    ├── grouped_release.py                  # Validasi integritas SHA-256 & publikasi atomik per versi
    └── tuning_report.json                  # Ringkasan tuning & metrik CV/holdout rilis terbaru
```

Dokumen koordinasi:

- [TECH_STACK.md](./TECH_STACK.md) — keputusan teknologi dan pembagian kerja.
- [WORKFLOW.md](./WORKFLOW.md) — alur dummy data sampai data riil.
- [CONTRIBUTING.md](./CONTRIBUTING.md) — aturan branch, issue, Pull Request, dan review.

## Cara Menjalankan Aplikasi di Windows

### Opsi A — melalui terminal VS Code

Buka terminal PowerShell, lalu jalankan perintah berikut satu per satu:

```powershell
cd "D:\DASI DALIS\dasi-dalis-10"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python server.py
```

Jika PowerShell menolak aktivasi virtual environment, jalankan sekali:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

Setelah server berjalan, buka:

- Dashboard: **http://localhost:8000**
- Health check: **http://localhost:8000/api/health**

Jangan menutup terminal selama aplikasi digunakan. Tekan `Ctrl+C` untuk menghentikan server.

### Opsi B — klik file `.bat`

Klik dua kali [run_paket_a.bat](./run_paket_a.bat). File tersebut otomatis masuk ke folder
proyek lalu menjalankan `server.py`.

Opsi ini tetap membutuhkan dependency yang sudah terpasang. Jika belum, jalankan perintah
instalasi berikut terlebih dahulu dari folder proyek:

```powershell
python -m pip install -r requirements.txt
```

### Opsi C — menjalankan dari VS Code

1. Buka root repository `dasi-dalis-10` di VS Code.
2. Pilih interpreter Python dari `.venv`.
3. Buka [server.py](./server.py).
4. Klik **Run Python File**.
5. Buka **http://localhost:8000** di browser.

### Jika model tidak kompatibel

Jalankan pelatihan ulang dari folder proyek:

```powershell
python models/train_models.py
python server.py
```

Server tidak melatih ulang model secara diam-diam saat startup.

## Pembagian 5 section visualisasi

Lima section visualisasi berdiri sendiri dan tidak digabung. Section ML serta ETL/admin tetap
menjadi halaman terpisah setelah lima visualisasi tersebut:

| Section | Cakupan | Fokus |
|---|---|---|
| 1. Ringkasan tarif & hunian | `tab1` | Statistik tarif, hunian, dan KPI utama |
| 2. Distribusi harga sewa | `tab2` | Distribusi, hierarki, dan perbandingan harga |
| 3. Fasilitas & keamanan | `tab3` | Fasilitas kamar, air, keamanan, dan aturan |
| 4. Peta & aksesibilitas | `tab4` | Pemetaan spasial, jarak, dan aksesibilitas |
| 5. Pencarian kos | `tab5` | Finder interaktif dan perbandingan unit |

Halaman tambahan tetap terpisah:

- `tab6`: insight dan rekomendasi.
- `tab7`–`tab9`: machine learning.
- `tab10`: ETL, warehouse, dan operasi admin.

Dengan pembagian ini, lima anggota tim dapat mengembangkan masing-masing visualisasi tanpa
menggabungkan beberapa visualisasi ke dalam satu halaman besar.

## Pembagian service dan alur FE–BE

Frontend memanggil backend melalui REST API JSON, bukan membaca SQLite secara langsung:

| Service | Endpoint | Tanggung jawab |
|---|---|---|
| Analytics | `GET /api/data` | Dataset dashboard, metrik, peta, korelasi, dan ringkasan visualisasi |
| Issue #44 accepted data | `GET /api/issue44/data` | Seluruh kohort accepted dari staging dan warehouse aktif; metadata diverifikasi terhadap manifest dan `/api/data` |
| Machine Learning | `POST /api/predict` | Prediksi harga dengan model Linear, Ridge, Random Forest, dan Gradient Boosting |
| Warehouse | `GET /api/warehouse?table=...` | Preview tabel star schema yang sudah di-whitelist |
| Capabilities | `GET /api/capabilities` | Menentukan role user/admin dan izin UI |
| Data ingestion | `POST /api/kos`, `POST /api/run-etl` | Operasi tulis dan refresh ETL/model, khusus admin |
| Health | `GET /api/health` | Status database, jumlah record, dan kompatibilitas model |

`frontend/index.html` hanya berisi markup. CSS dan JavaScript dipisah sebagai aset statis sehingga
visualisasi dapat dikembangkan per domain tanpa menaruh seluruh aplikasi dalam satu file HTML.

## Keamanan database dummy

Database saat ini adalah **SQLite warehouse berbasis data dummy**, bukan database produksi dan bukan
data real-time. SQLite tetap memiliki integrity check, foreign key enforcement, parameterized query,
dan whitelist nama tabel. Server default hanya bind ke `127.0.0.1`, sehingga tidak terbuka ke jaringan.
Untuk lingkungan selain lokal, set `TOBAKOST_HOST`, gunakan reverse proxy/HTTPS, dan set
`TOBAKOST_ADMIN_API_KEY`; key tersebut dikirim melalui header `X-API-Key` untuk endpoint tulis dan ETL.
Jangan menaruh key di source code atau repository.

## Role user dan admin

Role tidak dikunci berdasarkan jumlah pengguna. Semua user dapat membaca ringkasan agregat,
evaluasi holdout agregat Tab 9, dan menggunakan kalkulator prediksi/simulasi. Secara default,
endpoint publik (`/api/data`, `/api/issue44/data`, `/api/warehouse`) tidak mengirim baris per unit
(`records: []` / `rows: []`) agar tidak dapat ditautkan ke nama kos. Operasi tulis warehouse,
refresh pipeline, evaluasi holdout individual (`GET /api/evaluation/holdout`), serta akses baris
audit hanya tersedia untuk admin melalui `X-API-Key` (`TOBAKOST_ADMIN_API_KEY`). Untuk pengembangan
lokal atau setelah izin publikasi baris (#42) disetujui, baris tersamarkan dapat diaktifkan secara
eksplisit dengan `TOBAKOST_ALLOW_PUBLIC_ROW_DATA=1`. Jika `TOBAKOST_ADMIN_API_KEY` belum diatur,
operasi tulis dan akses individual sengaja dinonaktifkan, bukan dibuka tanpa perlindungan.

## Saat mengganti dummy data dengan data riil

Letakkan CSV survei yang sudah disetujui di `data/raw/`, lalu gunakan pipeline survei canonical.

```powershell
python etl/run_survey_star_schema.py --source "data/raw/survey-kos.csv"
python models/train_models.py
python server.py
```

ETL tidak mengubah file raw. Sebelum memakai data riil, tambahkan validasi skema, data kosong,
duplikasi, outlier, dan masking data sensitif. Setiap training menghasilkan
`models/registry/model_manifest.json` yang mencatat fitur, sumber dataset, algoritma terbaik, dan
versi scikit-learn. Perubahan kolom ETL harus diikuti perubahan `models/features.py`, retraining,
dan pengujian endpoint prediksi.

Model `.pkl` terikat pada versi scikit-learn yang membuatnya. Jika health check melaporkan model tidak tersedia atau tidak kompatibel, jalankan pelatihan ulang secara eksplisit dari folder proyek:

```bash
python models/train_models.py
```

Server tidak melatih ulang model diam-diam saat startup. Endpoint prediksi menggunakan seluruh model yang tersimpan pada rilis aktif yang ditunjuk `models/registry/model_manifest.json`, dengan model utama dipilih berdasarkan **mean 5-fold CV MAE terendah pada data latih grouped split** (bukan berdasarkan MAE test set). Ringkasan hasil grouped 523 terbaru dan sensitivitas 544 tersedia di `reports/experiments/issue-112/README.md`.
