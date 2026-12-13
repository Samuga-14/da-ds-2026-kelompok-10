# Laporan QA Integrasi End-to-End & Checklist Calon Rilis (`#119`, `#60`, `#61`)

**Pelaksana Integrasi Teknis & QA:** `@esthefanysipahutar`  
**Project Manager & Penerimaan Akhir:** `@Samuga-14`  
**Baseline `develop`:** `a140ba05062a900176df0208ef46c763dcc1c3d8` (seluruh PR `#149`–`#156` sudah merged)  
**Tanggal Audit:** 12 Desember 2026  

> **Batas Ruang Lingkup:** Dokumen ini adalah bukti persiapan QA integrasi dan checklist calon rilis sebelum deployment `#58`, penulisan jurnal, merge final ke `main`, atau tag `v1.0-final`. Tidak ada issue yang ditutup sepihak dan tidak ada pelatihan ulang model produksi `#112`.

---

## 1. Status & Kompatibilitas Integrasi PR (`#149`–`#156` + Finalisasi Teknis)

Seluruh PR `#149`–`#156` telah **merged** ke `develop` (`a140ba05062a900176df0208ef46c763dcc1c3d8`) dengan mempertahankan seluruh pekerjaan dan atribusi `@Samuga-14`, `@NovsianaSilalahi`, `@intansrg30`, dan `@esthefanysipahutar`.

| PR | Branch | Author | Cakupan Issue | Status | Catatan |
|---:|---|---|---|---|---|
| `#149` | `feat/29-38-18-113-mlr-and-model-card` | `@esthefanysipahutar` | `#38`, `#18`, `#113` (selaras `#148`) | **MERGED** (`e044600`) | Ridge `alpha=10` & protokol `#148` utuh |
| `#150` | `feat/28-33-39-fair-price-integration` | `@esthefanysipahutar` | `#28`, `#33`, `#39` (kontrak `#22`) | **MERGED** (`03b473d`) | ±6,00% inklusif, referensi manifest GB |
| `#151` | `feat/116-audit-labels-states` | `@esthefanysipahutar` | `#116` (label 557/523/105 & state) | **MERGED** (`1cb226c`) | Bebas label lama `600/480/120/923` |
| `#152` | `feat/45-storytelling-evidence-contract` | `@esthefanysipahutar` | `#45` (fondasi kontrak agregat) | **MERGED** (`53ac736`) | Dilanjutkan & difinalisasi oleh `#155` |
| `#153` | `develop-1` | `@Samuga-14` | `#117` (14 visual publik & QA Chrome) | **MERGED** (`9f6c2ca`) | Approved independen `@esthefanysipahutar` |
| `#154` | `docs/qa-end-to-end-119` | `@esthefanysipahutar` | `#119`, `#60`, `#61` (dokumen QA) | **MERGED** (`868933f`) | Diperbarui pada PR finalisasi teknis ini |
| `#155` | `feat/diagnostics-15-26-43-47-34-20-45` | `@esthefanysipahutar` (atribusi `@NovsianaSilalahi` & `@intansrg30`) | `#15`, `#26`, `#43`, `#47`, `#34`, `#20`, `#45` | **MERGED** (`a140ba0`) | Output privat tetap di `../TobaKost-private/` |
| `#156` | `develop-2` | `@intansrg30` | `#47` (`docs/laporan-keamanan-parkir-akses-24-jam.md`) | **MERGED** (`170ee73`) | Diselaraskan pembulatan `#42` & Holm vs BH |

**Hasil Pengujian Finalisasi Teknis (Branch PR `#157` di Atas `develop` `a140ba0`):**
- `python -m unittest discover -s tests -p "test_*.py"` → **`141/141` lulus (`OK`, `46.567s`)** (mencakup uji sensitivitas `cohort_snapshot_sha256` per variabel dengan `n` tetap, validasi artefak historis `diagnostic_artifacts_summary()`, perlindungan komplemen dengan *missing values* terhadap total kohort publik, dan verifikasi judul non-kausal).
- `node --test tests/*.js` → **`57/57` lulus (`OK`, `685.8ms`)**.

---

## 2. Verifikasi Penerimaan Model & Harga Wajar (`#29`, `#38`, `#18`, `#113`, `#112`, `#111`, `#61`, `#22`, `#28`, `#33`, `#39`)

### 2.1 Artefak & Identitas Model Produksi (`#112`, `#111`, `#113`, `#61` — Siap Handoff `#58`)

| Komponen | Nilai Terverifikasi (`models/registry/model_manifest.json`) |
|---|---|
| `release_id` | `grouped-523-503226fc5cc8` |
| Model produksi aktif (CV Winner) | `Gradient Boosting (Tuned)` — 21 fitur produksi (`models/features.py:FEATURE_COLS`) |
| Metrik produksi kohort 523 (`418/105`) | 5-Fold CV MAE `Rp80.621 ± Rp4.781` · Holdout MAE `Rp74.756` · RMSE `Rp92.338` · MAPE `11,22%` · R² `0,6769` |
| Sensitivitas kohort 544 (`435/109`) | Dilaporkan terpisah (`CV MAE Rp83.408`, `Holdout MAE Rp93.683`, `R² 0,4810`) |
| Eksperimen hedonik terpisah (`#29` PR `#148`) | 40 fitur · **Ridge `alpha = 10`** (`CV MAE Rp78.302,84`, `Holdout MAE Rp74.303,62`, `R² 0,6808`, intercept `Rp301.922,11`) & OLS (`CV MAE Rp78.727,88`, `Holdout MAE Rp74.556,66`, `R² 0,6793`) |
| Feature importance (`#113`, `#111`) | *Mean decrease in impurity* berdasarkan kriteria regresi (`squared_error`) dari `Random Forest Regressor (Tuned)` |
| Versi lingkungan | `scikit-learn 1.9.1`, `numpy 2.5.5`, `pandas 3.1.2` |
| `artifact_sha256` (`best_rf_model.pkl`) | `503226fc5cc84c793c18bf5d9f39d2e3a9f8875b63b038c5bb64348ff5a7b0d4` |
| `holdout_sha256` (`holdout_predictions.csv`) | `c49f4e5a4c94399e67ef883b787a4c5ff04c24804c01a4bd00c4a7c5a24ce4b9` |
| `metrics_sha256` (`metrics_summary.json`) | `1e44486c56b0f98ac77fa233b0764b32438a5d62735670b262ffa86197f238d9` |
| `tuning_sha256` (`tuning_report.json`) | `77333219d27c34cfaf2c003a8f0a50c2f9131c8bb04e6e3b680b88933d2efb6d` |
| `split_sha256` (`data/split_ids_ablation.csv`) | `85aac09cd2c8c45230d8a1a4c8e50133f9aacdd578a96f9dd679b34fd76100f9` |
| `raw_sha256` (`data/raw/SurveyKosTobaNew.csv`) | `618caa3ce5e75e17d5f50941737b2a9f380f80b2ede650837358be3f7d8b66c2` |

### 2.2 Verifikasi Kontrak Harga Wajar (`#22` → `#28`, `#33`, `#39` pada PR `#150`)

- **Aturan tunggal di server (`services/analytics_service.py`):** Normalisasi ke Rupiah bulanan positif utuh, `(aktual - referensi) / referensi × 100` dibulatkan 2 desimal, batas **±6,00% inklusif** (`−6,00%` dan `+6,00%` → `wajar`, `−6,01%` → `murah`, `+6,01%` → `mahal`), input invalid/non-positif ditolak (`ValueError` / HTTP `400`).
- **Smoke test HTTP aktual (`/api/predict` & `/api/simulate`):**
  - Permintaan `POST /api/predict` dengan `algorithm: "Ridge Regression (L2 Tuned)"` dan `actual_monthly_rp: 700000` menghasilkan `selected_algorithm = "Ridge Regression (L2 Tuned)"` (`Rp687.444`) terpisah dari `reference_algorithm = "Gradient Boosting (Tuned)"` (`Rp689.436`) dan `fair_price_evaluation.reference_model = "Gradient Boosting (Tuned)"` (`wajar`).
  - Permintaan `POST /api/simulate` dengan `algorithm: "Ridge Regression (L2 Tuned)"`, `actual_monthly_rp: 700000`, `upgrades: ["is_ac"]` menggunakan estimator yang sama untuk `baseline_monthly_rp` (`Rp675.543`) dan upgrade, sementara `fair_price_evaluation` tetap memakai `reference_algorithm = "Gradient Boosting (Tuned)"` (`Rp676.699`).
- **UI Tab 7 & Tab 8 (`frontend/js/fair_price_helpers.js`, `frontend/js/app.js`, `frontend/index.html`):** Aturan warna `Rp40.000` dan hitung ulang lokal dihapus total; kategori, warna, dan `alasan_rekomendasi` dikonsumsi langsung dari API; Tab 7 menampilkan `#outStandardReference` terpisah dari algoritma pilihan pengguna.

---

## 3. Verifikasi QA Dashboard (`#117`, `#60`, `#116`, `#39`, `#45`)

- **Visualisasi publik & layout (`#117` PR `#153` oleh `@Samuga-14`):** Audit Chrome aktual pada `docs/qa-dashboard-117.md` memverifikasi **14 visualisasi publik** (mencakup 5 jenis *advanced*: **box plot**, **treemap**, **choropleth BIG**, **heatmap**, **small multiples**), **4 KPI pembanding**, `0` horizontal overflow desktop (`1440px`) dan mobile (`390px`), `0` error konsol normal, loading, simulasi HTTP `503`, cross-filter treemap–peta, dan drill-down popup kecamatan.
- **Label & state (`#116` PR `#151`):** Tidak ada lagi teks UI stale `600/480/120/509/556/923` maupun `tobakost_dw.db`; perbedaan `557 accepted`, `523 model-ready`, dan `105 holdout` terverifikasi di `tests/test_frontend_issue116_labels_states.js`.
- **Audit Chrome Headless Aktual Pasca-Integrasi (PR `#157` di Atas `develop` `a140ba0`):**
  - Dijalankan langsung melalui Chrome Headless (`1440×900` desktop & `390×844` mobile) terhadap server HTTP lokal:
    - **Visualisasi publik terender berisi data:** **`15` visual publik aktif** (`14` kontainer Plotly: `plotPublicDistrictTree`, `plotPriceDistribution`, `plotCategoryPrice`, `plotFurnitur`, `plotFacilityPriceComparison`, `plotPriceOutlierBox`, `plotQualityOverview`, `plotHeatmapKorelasi`, `plotIssue30Spearman`, `plotIssue30DistanceTiers`, `plotSimWaterfall` publik, `plotActualVsPred`, `plotResidualHoldout`, `plotFeatureImportance` + **`16` poligon choropleth BIG Leaflet**).
    - **4 KPI pembanding Tab 1 terverifikasi:** `557 Unit` (`523 observasi siap model sebagai pembanding`), `557 unit` (`505 observasi di kecamatan terpublikasi`), `9` (`9 dari 16 kecamatan memiliki agregat publik`), `Rp 675.000` (`Median antar-kecamatan terpublikasi: Rp 600.000`).
    - **Overflow & error:** **`0` tab overflow** pada desktop (`1440px`) dan mobile (`390px`), **`0` runtime exception** pada seluruh 10 tab.
    - **Tab 6 (`#45`):** Menampilkan headline `557 observasi accepted`, `5` temuan diagnostik deskriptif non-kausal (`snapshot_sha256`), `2` rekomendasi penyewa, `2` rekomendasi pemilik kos, dan batasan `#42` (`hasForbidden = false`, `hasCausalTitle = false`).
    - **Tab 7 (`#39`, `#22`):** Eksekusi prediksi menampilkan `#outPredBulanan` (`Rp 689.436 / bln`) dan `#outStandardReference`: `Referensi kewajaran standar (Gradient Boosting (Tuned)): Rp 689.436 / bln`.
    - **Tab 8 (`#39`, `#22`):** `#evalStatusBox` menampilkan status & alasan langsung dari API (`Fair Price (Harga Wajar)`, `±6.00% inklusif`, selisih `-0.25%`) dan `plotSimWaterfall` (`1` trace) terender pada mode publik.
    - **Tab 9 (`#111`):** `plotActualVsPred` (`2` trace), `plotResidualHoldout` (`2` trace), `plotFeatureImportance` (`1` trace), `10` baris tabel error agregat `#tableErrorAnalysis`, dan Model Card (`CV MAE Rp 80.621`, `Holdout R² 0.6769`, `MAE Rp 74.756`, `RMSE Rp 92.338`) terender penuh.
    - **Kondisi gagal (simulasi HTTP `503` pada mobile `390×844`):** `#apiFallbackNotice` menampilkan pesan kegagalan (`API merespons HTTP 503: Simulated 503`, snapshot HTML lama tidak dipakai) dan `#kpiTotalUnit` dibersihkan menjadi `—`.

---

## 4. Status Diagnostik (`#15`, `#26`, `#43`, `#47`, `#34`, `#20`) & Finalisasi Storytelling (`#45`)

- **Eksekusi run privat di luar repository (`../TobaKost-private/` — tidak di-commit ke Git):**
  - `reports/finalisasi_eda_novsi.py --output ../TobaKost-private/novsi-run-01` (`#15`, `#26`) → lulus (`594 raw` → `569 staging` → `557 accepted` → `523 model_ready`, 27 IQR flagged).
  - `reports/finalisasi_diagnostik_intan.py --output ../TobaKost-private/intan-run-01` (`#43`, `#47`) → lulus (snapshot identik `n = 557`).
  - `reports/assemble_diagnostics_intan.py` → `../TobaKost-private/diagnostic-final-01` (`#34`, `#20`) → lulus, memverifikasi kesamaan `raw_sha256`, `staging_sha256`, dan `quality_semantic_sha256`.
- **Artefak publik aman `#42` pada PR `#155`:**
  - `docs/laporan-diagnostik-why-happened.md` dan 4 grafik agregat publik di `reports/figures/why-happened/public/` (hanya kelompok `n >= 10`, pembulatan `Rp5.000`, Lantai 3–4 dan `>24–36 m²` disembunyikan).
  - `services/storytelling_evidence.py`, `services/public_disclosure.py`, `services/analytics_service.py`, `frontend/index.html`, dan `frontend/js/app.js` (Tab 6) kini mempublikasikan 5 `key_findings` terverifikasi, `recommendations` (`untuk_penyewa`, `untuk_pemilik_kos`), dan `limitations` tanpa angka `923`, tanpa klaim kausal/ROI, dan tanpa kebocoran kelompok `< 10` atau data individual (`#42`).
- **Perbaikan finalisasi teknis `#42` & `#45` (PR `#157`, pasca-merge `#155` & `#156`):**
  - **Perlindungan komplemen kelompok kecil (`#42`):** `docs/laporan-diagnostik-why-happened.md`, grafik `reports/figures/why-happened/public/01_lantai_dan_luas_agregat.png`, `services/storytelling_evidence.py`, dan `services/public_disclosure.py` menggabungkan kelas lantai atas menjadi `Lantai >= 2` (`n = 168`, total `389 + 168 = 557`) dan ekor atas luas menjadi `>16 m²` (`n = 25`, total `67 + 320 + 145 + 25 = 557`), serta memberlakukan perlindungan komplemen terhadap **total kohort publik (`len(rows)`) termasuk saat terdapat *missing values*** pada luas, lantai, fasilitas, dan jarak.
  - **Pengikatan snapshot deterministik & validasi hash artefak (`#45`):** `cohort_snapshot_sha256()` mencakup seluruh 21 variabel yang memengaruhi `evidence()` dan narasi (harga, kecamatan, kewajaran, luas, lantai, fasilitas, keamanan/parkir/jam malam, dan jarak) dengan serialisasi JSON deterministik; `diagnostic_artifacts_summary()` hanya memuat artefak apabila `cohort_snapshot_sha256` artefak cocok persis dengan kohort aktif — artefak lama tanpa hash kompatibel (`historical_unverified_hash_excluded`) atau dengan hash berbeda (`historical_hash_mismatch_excluded`) ditandai historis dan tidak dimuat sebagai statistik aktif; seluruh judul narasi dipastikan deskriptif non-kausal.
  - **Penyelarasan PR `#156` (`docs/laporan-keamanan-parkir-akses-24-jam.md` oleh `@intansrg30`):** Kontribusi analisis & uji Holm-Bonferroni Intan dipertahankan penuh, seluruh rata-rata dan median Rupiah dibulatkan ke kelipatan `Rp5.000` (`#42`), serta perbedaan **koreksi Holm-Bonferroni (FWER)** dari **Benjamini-Hochberg (`q_BH`, FDR)** didokumentasikan eksplisit.

---

## 5. Verifikasi Teknis Privasi `#42` & Checklist Calon Rilis (`#119`)

### 5.1 Bukti Smoke Test HTTP Privasi `#42` (Hasil Gabungan)
- `GET /api/health` → `200`, `database_records = 557`, `best_algorithm = "Gradient Boosting (Tuned)"`.
- `GET /api/data` (publik) → `200`, `privacy_mode = "public_aggregate_only"`, `records = []`, `Cache-Control: no-store`, `evaluation` hanya 10 kelompok agregat (`n = 10–11`, bulat `Rp5.000`).
- `GET /api/summary` & `GET /api/summary?kecamatan=Balige&harga_min=500000` (publik) → keduanya mengembalikan ringkasan tetap tanpa `minimum`/`maximum` (anti-differencing).
- `GET /api/storytelling` (publik) → `200`, `9` kecamatan dengan `count >= 10` (kelompok kecil & komplemen berisiko disembunyikan).
- `GET /api/warehouse?table=fact_sewa_kos` (publik) → `200`, `rows = []`, `privacy_mode = "public_schema_only"`.
- `GET /api/evaluation/holdout` (tanpa key) → `503` (tanpa konfigurasi key) / `401` (key salah atau absen); `200` hanya dengan `X-API-Key` valid.

### 5.2 Checklist Calon Rilis Menuju `#58`, Merge `main`, dan `v1.0-final`

- [x] Pipeline training grouped `#112` & manifest berversi `grouped-523-503226fc5cc8` terverifikasi SHA-256.
- [x] Eksperimen MLR hedonik grouped `#29` (`Ridge alpha=10`, PR `#148`) dipertahankan utuh; `#38`, `#18`, `#113` diselaraskan (PR `#149`).
- [x] Kontrak harga wajar `#22` (`±6,00%` inklusif, model manifest, pemisahan algoritma pilihan vs referensi standar, hapus warna `Rp40.000`) terimplementasi & teruji (PR `#150`).
- [x] Audit label `557/523/105` & state dashboard `#116` (PR `#151`) serta 14 visual publik `#117` (PR `#153`, approved) kompatibel tanpa konflik.
- [x] Proteksi teknis server `#42` terverifikasi penuh (`129/129` Python, `55/55` JS, smoke test HTTP).
- [x] Paket diagnostik Novsiana (`#15`, `#26`) & Intan (`#43`, `#47`, `#34`, `#20`), laporan keamanan PR `#156`, dan finalisasi Storytelling `#45` (hash 21 variabel deterministik, validasi artefak historis, perlindungan komplemen penuh termasuk *missing values*, judul non-kausal) terintegrasi penuh (**`141/141` Python**, **`57/57` JS**; output privat tetap di `../TobaKost-private/`).
- [x] Seluruh PR `#149`–`#156` merged ke `develop` (`a140ba0`); audit Chrome Headless desktop (`1440px`) & mobile (`390px`) pada Tab 1–10 (termasuk Tab 6, 7, 8, 9 dan simulasi HTTP `503`) lulus dengan `15` visual publik, `4` KPI, `0` overflow, dan `0` runtime error.
- [ ] Review & merge independen **PR `#157`** ke `develop` (setelah merge, issue `#43`, `#47`, `#34`, `#20`, `#45`, `#60` dapat diverifikasi dan ditutup).
- [ ] **Blocker Deployment `#58` (`render.yaml`):** Baris `buildCommand` pada `render.yaml` saat ini masih menjalankan `train_models.train_and_save()` saat build Render. Perbaikannya ditangani pada tahap deployment `#58` terpisah agar Render memuat artefak produksi tervalidasi dari `models/registry/model_manifest.json` (`grouped-523-503226fc5cc8`) tanpa retraining saat build.
- [ ] **Keputusan PM `@Samuga-14` pada `#42` & `#22`:** bukti izin/persetujuan responden survei, keputusan visibility repository & penanganan file data terlacak di GitHub, serta persetujuan publikasi dan penerimaan akhir `#22`.
- [ ] Deployment `#58` + UAT `#115` + jurnal `#90/#114/#59` + laporan akhir/code freeze/merge `main`/tag `v1.0-final` (`#118`, `#119`, `#62`) — ditahan sesuai batas tahap saat ini.

## Status kandidat main

Keputusan PM untuk kandidat deployment. Approval dan integrasi ke main mendahului UAT. Kandidat 069e2df sudah lulus clean build dengan paket produksi, smoke publik/admin, 141 tes Python, dan 57 tes JavaScript. Pemeriksaan akses live #42 dilakukan bersama #58. Finalisasi laporan dan tag menunggu bukti aktual.

## Hotfix kandidat final · 14 Desember 2026 (WIB)

| Pemeriksaan | Bukti |
| --- | --- |
| Integrasi | Esthefany menyetujui hotfix [PR #177](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/177); develop `58ce5ab` dipromosikan melalui [PR #178](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/178) ke main `84febd3`. Isi aplikasi kandidat sama dengan commit `001760f` yang diuji. |
| Build dan regresi | ZIP yang sama dipasang pada salinan bersih dengan verifikasi hash. 154 tes Python dan 58 JavaScript lulus. Snapshot, katalog, paket, dan konfigurasi Render tidak berubah. |
| Retest antarmuka | Chrome 1440 dan 390 piksel memeriksa 10 tab, 32 visualisasi Plotly, 16 poligon BIG, 86 listing pada kombinasi filter, reset 557, perbandingan tiga kos, empat prediktor, simulator, tooltip, peta, dan ekspor PNG; launcher lokal juga sudah diperbaiki. [Retest #119](qa-dashboard-117.md) |
| Rilis model | `grouped-523-503226fc5cc8` memakai Gradient Boosting (Tuned), kohort produksi 523, split grouped 418/105, lima fold CV, dan imputasi train-only. Detail manifest dan evaluasi tetap pada [model card](../models/model_card.md). |
| Penerimaan awal | Smoke publik/admin lulus 13 Desember untuk `9e6415f`. UAT tiga pengguna dilakukan pada commit tersebut. Retest hotfix adalah bukti teknis terpisah. [Smoke awal](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/58) · [UAT](hasil-uji-pengguna-uat.md) |
| Tata kelola | Repository terverifikasi privat dan main terlindungi. Akun dosen `Oppir07` terverifikasi mempunyai akses efektif. [Kebijakan akses](kebijakan-akses-data.md) · [Bukti penerimaan](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/42) |
| Pemeriksaan live | Source Render sesuai main `84febd3`. HTML, JavaScript, dan CSS cocok dengan blob Git. Chrome desktop 1440 piksel dan mobile 390 piksel menampilkan 86 listing untuk kombinasi yang sama. Kelompok kecil disembunyikan dan irisan survei tetap ditolak. Smoke publik/admin gabungan lulus pada 14 Desember 2026 pukul 00.30 WIB untuk SHA yang sama. |
| Gerbang akhir | Tangguhkan tag final sampai paket pengumpulan diterima. [Checklist #62](checklist-pengumpulan-62.md) |
