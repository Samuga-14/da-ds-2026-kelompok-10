# Peta Tugas Issue, Milestone, dan Pasangan Reviewer PR (`da-ds-2026-kelompok-10`)

Dokumen ini menjadi panduan pembagian pekerjaan proyek terintegrasi **Data Analitik & Data Science** Kelompok 10 berdasarkan dataset survei primer terbaru `data/raw/SurveyKosTobaNew.csv` (**594 baris raw** $\rightarrow$ **569 baris staging** $\rightarrow$ **557 baris accepted/warehouse** $\rightarrow$ **523 baris `model_ready`**).

## Pembagian final

| Penanggung jawab | Issue terbuka | Luaran |
|---|---|---|
| Samuel (@Samuga-14, `develop-1`) | #42, #58, #118, #119, #62 | Penerimaan privasi dan izin, deployment dan smoke test, laporan mingguan dan laporan akhir dengan bantuan Codex, QA kandidat, serta pengumpulan dan rilis final. |
| Esthefany (@esthefanysipahutar, `develop-4`) | #114, #115 | Results and Discussion pemodelan dan UAT dengan 3–5 pengguna setelah menerima URL yang lolos smoke. Serahkan paket rilis produksi tervalidasi beserta manifest dan hash secara privat kepada Samuel untuk #58. |
| Epelina (@EpelinaPangaribuan, `develop-3`) | #90, #59 | Kompilasi 20 referensi terverifikasi, Introduction, Materials and Methods, pemilihan jurnal target, dan finalisasi naskah. |

Persiapan jurnal (#90, #114, #59) dan persiapan deployment (#42, #58) berjalan paralel. Samuel menyusun #118 dari bukti eksperimen, dokumentasi, dan kontribusi yang telah terverifikasi, lalu melengkapi hasil deployment dan UAT setelah tersedia. UAT #115 mengikuti smoke test #58. QA akhir #119 mengikuti verifikasi teknis dan UAT. #62 mencakup pemeriksaan seluruh luaran, persetujuan tim, serta rilis final.

Feature freeze dan UI freeze tetap berlaku. Gunakan model produksi yang sudah tervalidasi tanpa retraining dan penambahan fitur. Samuel mengubah visibility GitHub secara manual dan mencatat status private setelah terverifikasi. Akses diperiksa sebelum rilis publik.

Kontribusi Intan dan Novsiana tetap dicatat sebagai bukti pekerjaan yang telah dilakukan. PR #159 karya Intan menjadi rujukan dokumentasi diagnostik. [Handoff penerimaan](penerimaan-teknis-tobakost.md) · [Handoff Render dan UAT](persiapan-deployment-58.md).

## 0. Sistematika Wajib Alur Git, Review PR, & Merge

Setiap pekerjaan wajib mengikuti alur berpasangan berikut:

```text
Issue -> branch anggota (develop-1..5) -> commit -> Pull Request ke develop -> Pembuat PR Assign 1 Reviewer -> Reviewer Comment, Approve & Klik Merge ke develop -> PR ke main
```

1. **Dilarang keras push langsung ke `main` atau `develop`**, dan **dilarang me-merge PR sendiri (*no self-merge*)**.
2. **Pembuat PR (*Author*):** Saat membuka PR dari `develop-1..5` ke `develop`, wajib mengisi:
   - **Assignees:** akun GitHub pembuat PR sendiri.
   - **Reviewers:** pilih **1 akun teman sekelompok** sesuai tabel pasangan di bawah.
   - **Labels & Milestone:** samakan dengan Label (`DA`, `DS`, `Docs`, `Jurnal`) dan Milestone (`CP2`–`CP5`) pada Issue yang dikerjakan.
   - **Deskripsi PR:** tautkan issue dengan `Refs #<nomor_issue>`. Gunakan `Closes` setelah seluruh kriteria penerimaan issue terbukti.
3. **Tugas Reviewer:** Membuka tab `Files changed` $\rightarrow$ klik **`Review changes`** $\rightarrow$ tulis catatan review singkat $\rightarrow$ pilih **`Approve`** $\rightarrow$ klik **`Submit review`** $\rightarrow$ **Reviewer tersebut yang menekan tombol `Merge pull request`**.

---

## 1. Riwayat Milestone dan Rencana Tag Checkpoint

| Milestone | Tag Rilis Wajib | Status | Fokus & Bukti Utama |
|---|---|---|---|
| **CP1 Proposal** | `v0.1-cp1` | **Selesai (100%)** | Proposal (`docs/proposal/proposal-proyek.md`), pertanyaan analitik, KPI, target pemodelan, dan pembagian peran (`#7`, `#8`, `#9`, `#10`). |
| **CP2 Data readiness** | `v0.2-cp2` | **Sedang Berjalan** | Preprocessing & data cleaning logis ketat pada 594 baris `SurveyKosTobaNew.csv` oleh `Samuga-14` (`#71` — PR Menunggu Review `@intansrg30`), dilanjutkan sinkronisasi EDA 557 baris (`#15`), fitur kandidat & split 523 baris (`#16`), serta data dictionary & star schema 557 baris (`#17`). |
| **CP3 Checkpoint Tengah** | `v0.3-cp3` | **Sedang Berjalan** | Dashboard v1 terhubung warehouse survei 557 baris (`#19`, `#27`, `#32`, `#37`, `#44`), perbandingan 4 model regresi & tuning pada 523 baris `model_ready` (`#18`, `#29`, `#36`, `#38`), serta analisis fasilitas & jarak meter (`#20`, `#26`, `#30`, `#34`, `#43`, `#47`). |
| **CP4 Prototipe Terintegrasi** | `v0.4-cp4` | **Terjadwal** | API prediksi & kalkulator harga (`#21`, `#31`, `#35`, `#40`), klasifikasi harga wajar & simulasi fasilitas (`#22`, `#28`, `#33`, `#39`), pencarian kos (`#46`), storytelling (`#45`), dan ETL otomatis (`#42`). |
| **CP5 Presentasi Akhir** | `v1.0-final` | **Terjadwal** | Deployment URL publik & uji pengguna (`#58`), naskah jurnal (`#59`), finalisasi 10+ visualisasi advance (`#60`), reproducibility ML & model card (`#61`), serta laporan akhir & code freeze (`#62`). |

---

## 2. Riwayat Pembagian Issue dan Pasangan Reviewer (CP2–CP5)

Tabel berikut merekam pembagian saat checkpoint. Gunakan bagian Pembagian final di atas untuk pekerjaan yang masih terbuka.

| Anggota (Pembuat PR / *Author*) | Akun GitHub & Branch | CP2 (`Data readiness`) | CP3 (`Checkpoint Tengah`) | CP4 (`Prototipe Terintegrasi`) | CP5 (`Presentasi Akhir`) | Wajib Assign Siapa Sebagai `Reviewer` (Yang Approve & Klik Merge PR) |
|---|---|---|---|---|---|---|
| **1. Samuel Bona Tua Hutagaol** (PM, Preprocessing & Data Cleaning Lead) | `@Samuga-14` (`develop-1`) | **`#71`** (#CP2-A: Preprocessing & Cleaning Ketat `SurveyKosTobaNew.csv` 594 Baris) | Supervisi integrasi warehouse 557 baris | **`#22`** (#CP4-SIM), `#28` (#22-A), `#33` (#22-B), `#39` (#22-C), `#42` (#47), `#45` (#46) | **`#62`** (laporan akhir dan rilis), **`#132`** (audit split), **`#133`** (ablation dan validasi antar-kecamatan) | Assign **`@esthefanysipahutar`** untuk `#133`. Untuk tugas Samuel lainnya, pilih **`@intansrg30`** atau **`@esthefanysipahutar`** sesuai issue. |
| **2. Epelina Pangaribuan** (Data Analyst & Research) | `@EpelinaPangaribuan` (`develop-3`) | **`#15`** (#CP2-B: EDA Ulang & Viz Kualitas 4 Dimensi 594/557 Baris) | **`#20`** (#CP3-EDA), `#26` (#20-A), `#30` (#20-B), `#34` (#20-C), `#43` (#44), `#47` (#43) | Kontribusi narasi temuan EDA untuk storytelling | **`#59`** (#CP5-B: Lembar Jurnal Target & Naskah Jurnal Ilmiah) | Assign **`@NovsianaSilalahi`** (Novsiana) untuk PR `#15` & `#20`; Assign **`@Samuga-14`** (Samuel) untuk PR `#59` |
| **3. Intan Sonia Siregar** (ML Feature & API Engineer) | `@intansrg30` (`develop-2`) | **`#16`** (#CP2-C: Seleksi Fitur Kandidat & Train/Test Split 523 Baris) | Dukungan pipeline fitur kandidat & validasi split | **`#21`** (#CP4-API), `#31` (#21-A, Closed), `#35` (#21-B), `#40` (#21-C) | **`#58`** (#CP5-A: Deploy Aplikasi ke URL Publik & Uji Pengguna) | Assign **`@esthefanysipahutar`** (Esthefany) untuk PR `#16` & `#21`; Assign **`@Samuga-14`** (Samuel) untuk PR `#58` |
| **4. Novsiana Silalahi** (BI Warehouse & Dashboard Viz) | `@NovsianaSilalahi` (`develop-5`) | **`#17`** (#CP2-D: Sinkronisasi Data Dictionary & Star Schema 557 Baris) | **`#19`** (#CP3-BI), `#27` (#19-A, Closed), `#32` (#19-B), `#37` (#19-C), `#44` (#42) | **`#46`** (#45: Pencarian Kos Interaktif Berbasis Anggaran) | **`#60`** (#CP5-C: Finalisasi 10+ Visualisasi Advance & UI Freeze) | Assign **`@EpelinaPangaribuan`** (Epelina) untuk PR `#17`, `#19`, `#46`; Assign **`@Samuga-14`** (Samuel) untuk PR `#60` |
| **5. Esthefany Christin Sipahutar** (ML Experiment & Eval) | `@esthefanysipahutar` (`develop-4`) | Review distribusi target & korelasi fitur | **`#18`** (#CP3-ML), `#29` (#18-A: Linear & Ridge), `#36` (#18-B: RF & GBR Tuning), `#38` (#18-C: Error Analysis & Model Card) | Integrasi visualisasi evaluasi model ke dashboard | **`#61`** (reproducibility dan model card), **`#112`** (training produksi), **`#111`** (evaluasi Tab 9) | Assign **`@intansrg30`** (Intan) untuk PR `#18` (`#29, #36, #38`); Assign **`@Samuga-14`** (Samuel) untuk PR `#61` |

---

### Riwayat handoff evaluasi model CP5

- Samuel menjalankan ablation dan validasi antar-kecamatan di #133 lewat `develop-1 → develop` dengan Esthefany sebagai reviewer. Eksperimen memakai partisi latih split #132 dan menyerahkan tabel serta catatan protokol ke #112.
- Esthefany menyelesaikan #112 dan #111. Training final #112 memakai split #132 yang disepakati, mempertimbangkan hasil #133, dan mengikuti kontrak 21 fitur produksi. Integrasi Tab 9 mengikuti artefak #112. [Bukti QA integrasi](qa-integrasi-end-to-end-119.md).

---

## 3. Ringkasan Hasil Preprocessing & Cleaning Ketat Terbaru (Issue `#71` — `@Samuga-14`)

- **Dataset Mentah Utama:** `data/raw/SurveyKosTobaNew.csv` (**594 baris**, **35 kolom** — $\ge 500$ baris data primer).
- **Dataset Staging Bersih:** `data/staging/survey_clean_v1.csv` (**569 baris**, **109 kolom**, **0 sel kosong**).
- **Lolos Analisis Dasar & Dimuat ke Warehouse (`accepted_for_analysis = 1`):** **557 baris** pada `fact_sewa_kos` di `data/tobakost_survey_warehouse.db` ($\ge 500$ baris).
- **Siap Pemodelan Baseline (`model_ready = 1`):** **523 baris** (`418 train`, `105 test`, Batas IQR: `Rp175.000` – `Rp1.175.000`, $\ge 500$ baris).
- **Unit Testing (`unittest discover -s tests -v`):** **22 passed (OK)**.
