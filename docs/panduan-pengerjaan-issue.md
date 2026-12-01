# Panduan Lengkap Pengerjaan Issue, Pasangan Reviewer PR, Lokasi File, Output, & Clue (`da-ds-2026-kelompok-10`)

Dokumen ini adalah **buku panduan teknis lengkap** untuk seluruh anggota **Kelompok 10** dalam menyelesaikan setiap Issue pada Milestone **CP2 (`v0.2-cp2`)**, **CP3 (`v0.3-cp3`)**, **CP4 (`v0.4-cp4`)**, hingga **CP5 (`v1.0-final`)** berdasarkan dataset primer terbaru `data/raw/SurveyKosTobaNew.csv` (**594 baris raw** $\rightarrow$ **581 baris warehouse** $\rightarrow$ **509 baris `model_ready`**).

---

## 0. Aturan Emas Git & SOP Review + Merge Pull Request (Wajib Dipatuhi)

1. **Jangan pernah commit atau push langsung ke `main` atau `develop`!**
2. **Jangan pernah me-merge Pull Request buatan sendiri (*No Self-Merge*)!**
3. **Langkah Pertama Sebelum Mulai Mengerjakan Issue (Sinkronisasi Data Terbaru):**
   ```powershell
   git checkout develop-<nomor_branch_kamu>
   git checkout -- data/staging/survey_clean_v1.csv
   git pull origin develop
   ```
4. **Langkah Saat Selesai Mengerjakan Issue (Oleh Pembuat PR / *Author*):**
   ```powershell
   git add <file_yang_kamu_kerjakan>
   git commit -m "feat/docs/data: deskripsi singkat pekerjaan (Closes #<nomor_issue>)"
   git push origin develop-<nomor_branch_kamu>
   ```
   - Buka GitHub $\rightarrow$ klik **Compare & pull request** (base: **`develop`** $\leftarrow$ compare: **`develop-<nomor>`**).
   - Di panel kanan PR:
     - **Assignees:** pilih akun GitHub **kamu sendiri**.
     - **Reviewers:** pilih **1 akun teman sekelompok** sesuai instruksi pada masing-masing Issue di bawah.
     - **Labels & Milestone:** samakan dengan Issue yang dikerjakan.
5. **Langkah Saat Meng-Approve & Merge PR (Oleh Teman yang Di-Assign Sebagai *Reviewer*):**
   - Buka PR yang di-assign ke kamu $\rightarrow$ klik tab **`Files changed`**.
   - Klik tombol hijau **`Review changes`** di kanan atas $\rightarrow$ tulis komentar review singkat $\rightarrow$ pilih **`Approve`** $\rightarrow$ klik **`Submit review`**.
   - Setelah statusnya *Approved*, **Reviewer itulah yang wajib menekan tombol `Merge pull request` $\rightarrow$ `Confirm merge`**!

---

## 1. Panduan Tugas per Anggota & Issue (Urut dari CP2 s.d. CP5)

---

### A. EPELINA PANGARIBUAN (`@EpelinaPangaribuan` — Branch Kerja: `develop-3`)

#### 1. Issue `#15` (`#CP2-B`) — `EDA ulang & visualisasi kualitas data 4 dimensi pada SurveyKosTobaNew.csv (594 baris)`
- **Milestone:** `CP2 Data readiness` | **Label:** `DA`, `Docs`
- **Siapa yang Harus Di-Assign sebagai Reviewer & Merger PR:** **`@NovsianaSilalahi`** (Novsiana)
- **Deskripsi:** Menyusun Exploratory Data Analysis (EDA) dan visualisasi pemeriksaan 4 dimensi kualitas data (*Completeness, Validity, Consistency, Uniqueness*) sebelum vs sesudah preprocessing ketat pada dataset `SurveyKosTobaNew.csv` (**594 baris raw $\rightarrow$ 581 baris `accepted_for_analysis`**).
- **Lokasi Pengerjaan:** `notebooks/01_profiling_survey.ipynb`, `notebooks/02_eda_survey.ipynb`, `docs/laporan-eda.md`.
- **Cara Pengerjaan:**
  1. Buka `notebooks/01_profiling_survey.ipynb`, pastikan membaca `../data/raw/SurveyKosTobaNew.csv` (594 baris) dan `../data/staging/survey_clean_v1.csv`, lalu klik **Run All**.
  2. Buka `notebooks/02_eda_survey.ipynb`, filter `df[df["accepted_for_analysis"] == 1]` (**581 baris**), lalu jalankan visualisasi distribusi harga (Median: **Rp675.000**, Mean: **Rp686.770**, Q1: **Rp550.000**, Q3: **Rp800.000**, Batas IQR: **Rp175.000 – Rp1.175.000**), perbandingan 16 kecamatan, kategori penghuni (`Campur` Rp700rb, `Putri` Rp700rb, `Putra` Rp575rb), `kategori_lantai`, dan `luas_kamar_m2` (median **12,0 $\text{m}^2$**).
  3. Rapikan narasi di `docs/laporan-eda.md`, commit ke `develop-3`, buat PR ke `develop` (`Closes #15`), dan **assign `@NovsianaSilalahi` sebagai Reviewer** untuk approve & merge.
- **Clue:** Ambil angka kualitas dari `data/quality/survey_quality_v1.json` (sel kosong **50 $\rightarrow$ 0**, imputasi jarak laundry `0` m = **13 baris**, kontradiksi `Kamar Kosong` = **3 baris**, dual kloset = **5 baris**, outlier IQR = **29 baris**).

#### 2. Issue `#20` (`#CP3-EDA`, beserta Sub-Issue `#26`, `#30`, `#34`, `#43`, `#47`) — `Analisis pengaruh fasilitas kamar, keamanan, dan jarak meter terhadap tarif kos`
- **Milestone:** `CP3 Checkpoint Tengah` | **Label:** `DA`, `DS`, `Docs`
- **Siapa yang Harus Di-Assign sebagai Reviewer & Merger PR:** **`@NovsianaSilalahi`** (Novsiana)
- **Deskripsi & Clue Angka (581 baris valid):**
  - `#26` (`#20-A`): Analisis efek fasilitas kamar (AC `Rp1.208.333` vs Non-AC `Rp650.000` = **`+Rp558.333`**, Wi-Fi `Rp725.000` vs `Rp525.000` = **`+Rp200.000`**, Kamar Mandi Dalam `Rp700.000` vs `Rp500.000` = **`+Rp200.000`**).
  - `#30` (`#20-B`): Analisis korelasi Spearman 7 jarak dalam satuan meter `_m` (`jarak_jalan_raya_m` $\rho = -0,2484$) & `klasifikasi_jarak_*`.
  - `#34` (`#20-C`): Rangkuman laporan temuan fasilitas & aksesibilitas di `docs/laporan-eda.md`.
  - `#43` (`#44`): Pemetaan spasial sebaran kos lintas 16 kecamatan Kabupaten Toba.
  - `#47` (`#43`): Analisis efek tingkat keamanan kos (`Tidak Ada` Rp575rb $\rightarrow$ `CCTV` Rp650rb $\rightarrow$ `Penjaga/Satpam` Rp775rb $\rightarrow$ `Penjaga & CCTV` Rp850rb).

#### 3. Issue `#59` (`#CP5-B`) — `Menyusun lembar jurnal target dan finalisasi naskah jurnal ilmiah`
- **Milestone:** `CP5 Presentasi Akhir` | **Label:** `DA`, `DS`, `Jurnal`, `Docs`
- **Siapa yang Harus Di-Assign sebagai Reviewer & Merger PR:** **`@Samuga-14`** (Samuel)

---

### B. INTAN SONIA SIREGAR (`@intansrg30` — Branch Kerja: `develop-2`)

#### 1. Tugas Pertama: Review, Approve, & Merge PR `#76` milik `@Samuga-14` (`Closes #71`)
- Buka PR `#76` (`develop-1` $\rightarrow$ `develop`) di GitHub $\rightarrow$ klik `Files changed` $\rightarrow$ `Review changes` $\rightarrow$ `Approve` $\rightarrow$ klik **`Merge pull request`** agar data `SurveyKosTobaNew.csv` (594 baris raw / 581 baris warehouse / 509 baris `model_ready`) masuk ke `develop`!

#### 2. Issue `#16` (`#CP2-C`) — `Seleksi fitur kandidat & sinkronisasi train/test split (509 baris model_ready)`
- **Milestone:** `CP2 Data readiness` | **Label:** `DA`, `DS`
- **Siapa yang Harus Di-Assign sebagai Reviewer & Merger PR:** **`@esthefanysipahutar`** (Esthefany)
- **Lokasi Pengerjaan:** `models/features_candidate.py`, `models/features.py`, `data/split_ids.csv`.
- **Cara Pengerjaan:** Pastikan tidak ada kolom `harga_sewa` (*no data leakage*), jalankan `python models/train_models.py` untuk memastikan `data/split_ids.csv` memuat tepat **509 baris `model_ready`** (`407 train`, `102 test`, `random_state=42`), lalu buat PR ke `develop` (`Closes #16`) dan assign `@esthefanysipahutar`.

#### 3. Issue `#21` (`#CP4-API`, beserta Sub-Issue `#31`, `#35`, `#40`) — `Integrasi API prediksi regresi & kalkulator estimasi harga kos`
- **Milestone:** `CP4 Prototipe Terintegrasi` | **Label:** `DA`, `DS`
- **Siapa yang Harus Di-Assign sebagai Reviewer & Merger PR:** **`@esthefanysipahutar`** (Esthefany)
- **Cara Pengerjaan & Output:** Pastikan Kalkulator Estimasi Harga di `frontend/app.js` terhubung ke `POST /api/predict`, mengembalikan estimasi harga $\pm \text{MAE}$ (`Rp72.374`), dan `python -m unittest tests/test_model_loader.py -v` lulus 11 unit tests (`OK`).

#### 4. Issue `#58` (`#CP5-A`) — `Men-deploy aplikasi ke URL publik dan uji kegunaan pengguna`
- **Milestone:** `CP5 Presentasi Akhir` | **Reviewer & Merger PR:** **`@Samuga-14`** (Samuel)

---

### C. NOVSIANA SILALAHI (`@NovsianaSilalahi` — Branch Kerja: `develop-5`)

#### 1. Issue `#17` (`#CP2-D`) — `Sinkronisasi data dictionary, laporan kualitas data, dan star schema warehouse 581 baris`
- **Milestone:** `CP2 Data readiness` | **Label:** `DA`, `Docs`
- **Siapa yang Harus Di-Assign sebagai Reviewer & Merger PR:** **`@EpelinaPangaribuan`** (Epelina)
- **Lokasi Pengerjaan:** `docs/data-dictionary.md`, `docs/laporan-kualitas-data.md`, `warehouse/ddl/star_schema.sql`, `warehouse/erd/star_schema.mmd`.
- **Cara Pengerjaan:** Pastikan seluruh 74 kolom `survey_clean_v1.csv` tertulis lengkap, jalankan `python etl/run_survey_star_schema.py` (**581 baris `fact_sewa_kos`**), lalu buat PR ke `develop` (`Closes #17`) dan assign `@EpelinaPangaribuan`.

#### 2. Issue `#19` (`#CP3-BI`, beserta Sub-Issue `#27`, `#32`, `#37`, `#44`) — `Integrasi Dashboard v1 dengan Star Schema Warehouse Survei (581 baris fact)`
- **Milestone:** `CP3 Checkpoint Tengah` | **Label:** `DA`, `Docs`
- **Siapa yang Harus Di-Assign sebagai Reviewer & Merger PR:** **`@EpelinaPangaribuan`** (Epelina)
- **Clue KPI Utama (`python app.py`):** **Total Unit Valid = `581`**, **Median = `Rp675.000`**, **Mean = `Rp686.770`**, **Q1–Q3 = `Rp550.000 – Rp800.000`**, lengkap dengan filter global (`#32`) dan *empty state* (`#37`).

#### 3. Issue `#46` (`#45`) — `Membangun pencarian kos interaktif berbasis anggaran`
- **Milestone:** `CP4 Prototipe Terintegrasi` | **Reviewer & Merger PR:** **`@EpelinaPangaribuan`** (Epelina)

#### 4. Issue `#60` (`#CP5-C`) — `Finalisasi 10+ visualisasi advance, KPI pembanding, dan UI freeze`
- **Milestone:** `CP5 Presentasi Akhir` | **Reviewer & Merger PR:** **`@Samuga-14`** (Samuel)

---

### D. ESTHEFANY CHRISTIN SIPAHUTAR (`@esthefanysipahutar` — Branch Kerja: `develop-4`)

#### 1. Issue `#18` (`#CP3-ML`, beserta Sub-Issue `#29`, `#36`, `#38`) — `Eksperimen & perbandingan 4 model regresi harga sewa kos (509 baris model_ready)`
- **Milestone:** `CP3 Checkpoint Tengah` | **Label:** `DA`, `DS`, `Docs`
- **Siapa yang Harus Di-Assign sebagai Reviewer & Merger PR:** **`@intansrg30`** (Intan)
- **Deskripsi & Clue Metrik 4 Model (`509 baris model_ready`: `407 train`, `102 test`):**
  - `#29` (`#18-A`): **Linear Regression** (Test $R^2 = 0,6007$, MAE = `Rp87.697`) & **Ridge Regression L2 Tuned** (Test $R^2 = 0,6160$, MAE = `Rp87.039`).
  - `#36` (`#18-B`): **Random Forest Regressor Tuned — Model Terbaik** (Test $R^2 = 0,7179$, MAE = `Rp72.374`) & **Gradient Boosting Regressor Tuned** (Test $R^2 = 0,7065$, MAE = `Rp76.048`).
  - `#38` (`#18-C`): *Error analysis* (residual & *feature importance*) pada `models/model_card.md` & `notebooks/03_baseline_regression.ipynb`.

#### 2. Issue `#61` (`#CP5-D`) — `Finalisasi reproducibility model, visualisasi evaluasi ML, dan model card`
- **Milestone:** `CP5 Presentasi Akhir` | **Reviewer & Merger PR:** **`@Samuga-14`** (Samuel)

---

### E. SAMUEL BONA TUA HUTAGAOL (`@Samuga-14` — Branch Kerja: `develop-1`)

1. **Issue `#71` (`#CP2-A`):** Preprocessing & cleaning ketat pada `SurveyKosTobaNew.csv` (**594 baris raw $\rightarrow$ 581 baris warehouse $\rightarrow$ 509 baris `model_ready`**) — **PR sudah dibuat ke `develop` & di-assign ke `@intansrg30` untuk Review + Merge**.
2. **Issue `#22` (`#CP4-SIM` + `#28, #33, #39, #42, #45`):** Evaluasi kewajaran harga, simulasi upgrade fasilitas, ETL otomatis, & *Data Storytelling* — **Reviewer & Merger PR:** `@intansrg30` / `@esthefanysipahutar`.
3. **Issue `#62` (`#CP5-E`):** Laporan akhir, *code freeze*, & tag rilis `v1.0-final` — **Reviewer & Merger PR:** `@intansrg30`.
