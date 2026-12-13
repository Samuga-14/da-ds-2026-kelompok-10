# TobaKost Analytics & ML

TobaKost membantu masyarakat mencari kos di Kabupaten Toba, membandingkan tarif dan fasilitas, serta memperkirakan tarif bulanan. Dashboard dan katalog berizin dapat dibuka tanpa login. [Buka aplikasi production](https://tobakost-analytics.onrender.com/)

## Arsitektur dan data

| Komponen | Implementasi |
| --- | --- |
| Antarmuka | HTML, CSS, JavaScript, Plotly, Leaflet, dan poligon kecamatan GeoJSON BIG |
| Layanan | Python REST API dari `server.py` dan modul `backend/api/` |
| Data | Normalisasi CSV, staging, dan star schema SQLite |
| Model | scikit-learn dengan empat model dalam satu rilis tervalidasi |
| Hosting | Render dari `main`, dengan ZIP produksi privat di Cloudflare R2 |

Alur data berjalan dari **594 raw → 569 staging → 557 accepted → 523 siap model**. Grouped split mencakup **418 latih dan 105 holdout**, dengan lima fold CV di bagian latih. Empat algoritma yang tersedia adalah **Multiple Linear Regression (MLR)**, **Ridge Regression**, **Random Forest (Tuned)**, dan **Gradient Boosting (Tuned)**. Rilis `grouped-523-503226fc5cc8` memilih Gradient Boosting berdasarkan **CV MAE terendah Rp80.621/bulan**. Holdout dilaporkan terpisah. [Model card](models/model_card.md) · [Evaluasi dan metrik](reports/experiments/issue-112/README.md)

## Jalankan lokal

Gunakan Python 3.12.6 dan jalankan perintah dari root repository. Minta paket ZIP rilis dan SHA-256 ZIP melalui jalur privat yang disetujui tim. Isi variabel rilis sebelum memasang artefak. Nilai hash bundel disediakan dalam konfigurasi Render.

```powershell
python -m pip install -r requirements.txt numpy==2.5.5 pandas==3.1.2
$env:TOBAKOST_ALLOW_PUBLIC_ROW_DATA = 'false'
$env:TOBAKOST_PUBLIC_LISTINGS_PATH = 'catalog/tobakost-public-listings.json'
$env:TOBAKOST_RELEASE_ID = 'grouped-523-503226fc5cc8'
$env:TOBAKOST_RELEASE_MODEL_SHA256 = '503226fc5cc84c793c18bf5d9f39d2e3a9f8875b63b038c5bb64348ff5a7b0d4'
$env:TOBAKOST_RELEASE_ZIP_SHA256 = '<SHA-256 ZIP yang diverifikasi>'
python -m scripts.prepare_render_release --archive '<path privat ke ZIP produksi>'
python server.py
```

Buka `http://127.0.0.1:8000/`. Installer memverifikasi warehouse, snapshot, split, dan artefak. Git mengeluarkan dua CSV yang di-hash manifest dalam format CRLF melalui `.gitattributes`. [Panduan deployment](docs/persiapan-deployment-58.md)

## Deploy ke Render

Gunakan `main` setelah review. Jalankan build `pip install -r requirements.txt numpy==2.5.5 pandas==3.1.2 && python -m scripts.prepare_render_release`, start `python server.py`, dan health check `/api/health`. Simpan signed URL R2 dan admin key pada Environment Render. Untuk service yang dibuat dari formulir, isi `TOBAKOST_PUBLIC_LISTINGS_PATH=catalog/tobakost-public-listings.json` pada Environment. [Konfigurasi](render.yaml) · [Kebijakan akses](docs/kebijakan-akses-data.md)

## Direktori utama

| Path | Isi |
| --- | --- |
| `frontend/` | Sepuluh tab dashboard, grafik, peta, dan Kos Finder |
| `backend/`, `services/` | REST API, layanan data, model, dan katalog |
| `etl/`, `data/` | Transformasi, kualitas data, dan warehouse riset |
| `models/`, `scripts/`, `tests/` | Evaluasi, pemasangan rilis, dan pengujian |
| `catalog/` | Katalog listing yang disetujui untuk tayang |
| `reports/`, `paper/`, `docs/` | Bukti eksperimen, minggu 1–14, naskah, dan dokumentasi |

## Akses, batasan, dan kontribusi

Publik mengakses agregat, listing berizin, prediksi, dan simulator. Harga dan fasilitas listing mengacu pada survei 24 Oktober–1 Desember 2026. Konfirmasi ketersediaan kamar terkini langsung ke pengelola. Data mentah, baris penelitian, split, dan residual individual dibatasi kepada pihak yang berwenang. Repository privat memerlukan undangan akses untuk dosen. [Kebijakan akses dan ekspor](docs/kebijakan-akses-data.md)

Kontribusi mencakup koordinasi, ETL dan rilis oleh Samuel; EDA dan bahan jurnal oleh Epelina; fitur, API dan diagnostik oleh Intan; warehouse dan visualisasi oleh Novsiana; serta pemodelan, evaluasi dan integrasi oleh Esthefany. Riwayat kerja dan kontribusi rinci dicatat dalam peta tugas dan laporan mingguan. [Peta kontribusi](docs/issue-task-map.md) · [Laporan mingguan](reports/weekly/README.md) · [Hasil UAT (#115)](docs/hasil-uji-pengguna-uat.md)
