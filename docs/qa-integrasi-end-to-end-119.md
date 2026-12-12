# Laporan QA Integrasi End-to-End & Checklist Calon Rilis (`#119`, `#60`, `#61`)

**Pelaksana Integrasi Teknis & QA:** `@esthefanysipahutar`  
**Project Manager & Penerimaan Akhir:** `@Samuga-14`  
**Baseline `develop`:** `c5857cf` (pasca-merge PR `#146`, `#147`, `#148`)  
**Tanggal Audit:** 12 Desember 2026  

> **Batas Ruang Lingkup:** Dokumen ini adalah bukti persiapan QA integrasi dan checklist calon rilis sebelum deployment `#58`, penulisan jurnal, merge final ke `main`, atau tag `v1.0-final`. Tidak ada issue yang ditutup sepihak dan tidak ada pelatihan ulang model produksi `#112`.

---

## 1. Status & Kompatibilitas Integrasi PR (`#149`–`#155`)

Simulasi integrasi gabungan PR `#149`–`#153` di atas `develop` (`c5857cf`) pada branch QA lokal berhasil bergabung dengan **0 konflik merge**, mempertahankan seluruh pekerjaan dan atribusi `@Samuga-14` pada `#132`, `#133`, `#42`, `#29`, dan `#117`. Selain itu, pekerjaan diagnostik delegasi Novsiana (`#15`, `#26`) & Intan (`#43`, `#47`, `#34`, `#20`) serta finalisasi Storytelling `#45` telah disatukan pada PR `#155` (menggantikan fondasi awal PR `#152`).

| PR | Branch | Author | Cakupan Issue | Status Review Independen | Catatan |
|---:|---|---|---|---|---|
| `#149` | `feat/29-38-18-113-mlr-and-model-card` (`02fa915`) | `@esthefanysipahutar` | `#38`, `#18`, `#113` (selaras `#148`) | Menunggu review `@Samuga-14`, `@intansrg30` | 0 konflik |
| `#150` | `feat/28-33-39-fair-price-integration` (`46ee22e`) | `@esthefanysipahutar` | `#28`, `#33`, `#39` (kontrak `#22`) | Menunggu review `@Samuga-14`, `@intansrg30`, `@NovsianaSilalahi` | 0 konflik |
| `#151` | `feat/116-audit-labels-states` (`5e17570`) | `@esthefanysipahutar` | `#116` (label 557/523/105 & state) | Menunggu review `@Samuga-14`, `@NovsianaSilalahi` | 0 konflik |
| `#152` | `feat/45-storytelling-evidence-contract` (`9afe666`) | `@esthefanysipahutar` | `#45` (fondasi kontrak awal) | **Digantikan (superseded) oleh PR `#155`** | 0 konflik |
| `#153` | `develop-1` (`7a420ce`) | `@Samuga-14` | `#117` (14 visual publik & QA Chrome) | **APPROVED** secara independen oleh `@esthefanysipahutar` (`120/120` Py, `50/50` JS) | 0 konflik |
| `#155` | `feat/diagnostics-15-26-43-47-34-20-45` (`ea3e6e4`) | `@esthefanysipahutar` (atribusi `@NovsianaSilalahi` & `@intansrg30`) | `#15`, `#26`, `#43`, `#47`, `#34`, `#20`, `#45` final | Menunggu review `@intansrg30`, `@NovsianaSilalahi`, `@Samuga-14` | `131/131` Py, `50/50` JS |

**Hasil Pengujian:**
- Simulasi gabungan PR `#149`–`#153` di atas `c5857cf`: **`129/129` Python (`OK`)** dan **`55/55` JavaScript (`OK`)**.
- Branch diagnostik & finalisasi Storytelling PR `#155` (`ea3e6e4`): **`131/131` Python (`OK`)** (mencakup 9 tes diagnostik Novsiana/Intan + 2 tes Storytelling `#45`) dan **`50/50` JavaScript (`OK`)**.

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
- **Catatan jujur QA browser lokal pasca-gabungan:** Re-audit Chrome DevTools langsung pada host ini terhambat karena remote debugging Chrome (`DevToolsActivePort`) belum aktif di mesin lokal. Validasi gabungan telah dijalankan penuh lewat `55/55` tes JS DOM/VM dan smoke test HTTP; satu kali pemeriksaan visual singkat di Chrome untuk Tab 7 (`#outStandardReference`) dan Tab 8 (`#evalStatusBox` + waterfall publik) direkomendasikan setelah PR `#149–#153` di-merge ke `develop`.

---

## 4. Status Diagnostik (`#15`, `#26`, `#43`, `#47`, `#34`, `#20`) & Finalisasi Storytelling (`#45`)

- **Eksekusi run privat di luar repository (`../TobaKost-private/` — tidak di-commit ke Git):**
  - `reports/finalisasi_eda_novsi.py --output ../TobaKost-private/novsi-run-01` (`#15`, `#26`) → lulus (`594 raw` → `569 staging` → `557 accepted` → `523 model_ready`, 27 IQR flagged).
  - `reports/finalisasi_diagnostik_intan.py --output ../TobaKost-private/intan-run-01` (`#43`, `#47`) → lulus (snapshot identik `n = 557`).
  - `reports/assemble_diagnostics_intan.py` → `../TobaKost-private/diagnostic-final-01` (`#34`, `#20`) → lulus, memverifikasi kesamaan `raw_sha256`, `staging_sha256`, dan `quality_semantic_sha256`.
- **Artefak publik aman `#42` pada PR `#155`:**
  - `docs/laporan-diagnostik-why-happened.md` dan 4 grafik agregat publik di `reports/figures/why-happened/public/` (hanya kelompok `n >= 10`, pembulatan `Rp5.000`, Lantai 3–4 dan `>24–36 m²` disembunyikan).
  - `services/storytelling_evidence.py`, `services/public_disclosure.py`, `services/analytics_service.py`, `frontend/index.html`, dan `frontend/js/app.js` (Tab 6) kini mempublikasikan 5 `key_findings` terverifikasi, `recommendations` (`untuk_penyewa`, `untuk_pemilik_kos`), dan `limitations` tanpa angka `923`, tanpa klaim kausal/ROI, dan tanpa kebocoran kelompok `< 10` atau data individual (`#42`).
- **Status ketergantungan:** PR `#155` menunggu review independen `@intansrg30`, `@NovsianaSilalahi`, dan `@Samuga-14` (PR `#152` dapat ditutup setelah `#155` diterima).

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
- [x] Paket diagnostik delegasi Novsiana (`#15`, `#26`) & Intan (`#43`, `#47`, `#34`, `#20`) serta finalisasi Storytelling `#45` selesai diintegrasikan secara aman `#42` pada PR `#155` (`131/131` Python, `50/50` JS; output privat tetap di `../TobaKost-private/`).
- [ ] Review & merge independen PR `#149`, `#150`, `#151`, `#153`, `#155`, dan PR QA ini (`#154`) ke `develop` (PR `#152` digantikan oleh `#155`).
- [ ] Re-check visual Chrome singkat pada `develop` pasca-merge untuk Tab 6 (`#45`), Tab 7, dan Tab 8 (`#39` + `#117`).
- [ ] **Keputusan PM `@Samuga-14` pada `#42`:** bukti izin/persetujuan responden survei, keputusan visibility repository & penanganan file data terlacak di GitHub, serta persetujuan publikasi.
- [ ] Deployment `#58` + UAT `#115` + jurnal `#114` (ditahan sesuai batas tahap saat ini; belum merge ke `main` atau tag `v1.0-final`).
