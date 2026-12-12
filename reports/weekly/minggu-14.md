# Laporan Mingguan - Kelompok 10 - Minggu ke-14 (Finalisasi Proyek)

**Proyek:** TobaKost Analytics & ML  
**Periode:** 5–12 Desember 2026 (WIB) — Pembaruan audit 12 Desember 2026  
**Status:** Hijau untuk integrasi kode & EDA (URL publik deployment, rekap UAT final, & pelatihan berkelompok `#112`/`#133` masih menunggu konfirmasi tim)

> **Catatan historis:** Revisi awal `minggu-14.md` sempat mencatat angka snapshot lama Issue #15 (`328 raw / 312 accepted / 260 model_ready`). Seluruh angka pada laporan final di bawah ini telah diselaraskan dengan kohort aktif resmi proyek (`594 raw / 569 staging / 557 accepted / 523 model_ready`).

## 1. Target vs capaian

| Target minggu ini | Status | Bukti |
|---|---|---|
| Satukan ETL survei, pencatatan kualitas, & pipeline tunggal (`#42`) | Selesai | Commit `9aafbe2`, `db993e1`; [PR #110](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/110), [PR #120](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/120) |
| Finalisasi analisis deskriptif (`#89`), korelasi & Chi-Square (`#88`), fasilitas (`#26`), & pembaruan visualisasi EDA + peta kecamatan BIG | Selesai | Commit `9b92f70`, `1e0eea3`, `74cdfde`, `38df6ff`; [PR #102](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/102), [#104](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/104), [#107](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/107), [#109](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/109), [#122](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/122) |
| Sinkronisasi pelatihan model ML, registry manifest, model card, & verifikasi endpoint API pada warehouse aktif (523 `model_ready`) | Sebagian (model aktif siap; evaluasi split berkelompok `#112`/`#133` menyusul) | `python models/train_models.py`, `models/metrics_summary.json`, `models/tuning_report.json`, `models/registry/model_manifest.json`, `models/model_card.md`, [PR #106](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/106), [PR #138](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/138) |
| Penyusunan target jurnal (`paper/jurnal-target.md`) & draf naskah jurnal ilmiah (`paper/naskah-jurnal-tobakost.md`) | Selesai | `paper/jurnal-target.md` (JAIC SINTA 3), `paper/naskah-jurnal-tobakost.md` |
| Finalisasi draf Laporan Akhir Proyek & dokumen Word (`.docx`) | Selesai (menunggu bukti URL & UAT) | `docs/laporan-akhir-proyek.md`, `docs/laporan-akhir-proyek.docx`, grafik evaluasi `reports/figures/model_eval/`, [PR #118](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/118), [PR #121](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/121), [PR #136](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/136) |
| Perapihan logbook mingguan & verifikasi unit test Python dan JavaScript | Selesai | `reports/weekly/minggu-01.md`..`minggu-14.md`, `unittest` & `node` tests |

## 2. Kontribusi anggota

| Nama | Tugas minggu ini | Tautan commit/PR/issue | Jam kerja |
|---|---|---|---|
| Samuel Bona Tua Hutagaol (`@Samuga-14`) | Sinkronisasi entrypoint ETL tunggal, log eksekusi kualitas data (`#42`), perbaikan `kategori_lantai`, Tab Warehouse, & QA/rilis | `ba777ae`, `9aafbe2`, [PR #110](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/110), [#120](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/120) | `[rekap tim]` |
| Epelina Oktavia Pangaribuan (`@EpelinaPangaribuan`) | Analisis statistik fasilitas (`#26`), peningkatan & perbaikan visualisasi EDA dashboard, draf laporan akhir, target & naskah jurnal | `74cdfde`, `c8ba835`, `31562c1`, `38df6ff`, [PR #102](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/102), [#104](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/104), [#108](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/108), [#121](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/121) | `[rekap tim]` |
| Intan Sonia Siregar (`@intansrg30`) | Finalisasi analisis korelasi & Chi-Square (`#88`), kesiapan health check Render, dan integrasi prediksi | `cd8bb38`, `1e0eea3`, `9e75425`, `daa4b16`, [PR #100](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/100), [#105](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/105), [#107](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/107) | `[rekap tim]` |
| Novsiana Silalahi (`@NovsianaSilalahi`) | Analisis deskriptif tarif (`#89`) & integrasi analitik status penyewa/kecamatan | `9b92f70`, [PR #109](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/109), [#122](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/122) | `[rekap tim]` |
| Esthefany Christin Sipahutar (`@esthefanysipahutar`) | Perbaikan fitur CCTV, tuning model, model card, serta laporan MLR & analisis residual (`#18`, `#29`, `#38`) | `b8ec312`, `4947395`, [PR #103](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/103), [#106](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/106) | `[rekap tim]` |

## 3. Metrik proyek terverifikasi

- **Aktivitas:** 24 commit non-merge terintegrasi ke `develop`; di tingkat repo, 19 PR digabung dan 10 issue ditutup selama periode laporan. [Riwayat commit](https://github.com/Samuga-14/da-ds-2026-kelompok-10/commits/develop/) · [PR digabung](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pulls?q=is%3Apr+is%3Amerged+merged%3A2026-12-04T17%3A00%3A00Z..2026-12-11T16%3A59%3A59Z) · [Issue ditutup](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues?q=is%3Aissue+is%3Aclosed+closed%3A2026-12-04T17%3A00%3A00Z..2026-12-11T16%3A59%3A59Z)
- **Dataset aktif (`SurveyKosTobaNew.csv`):** 594 baris raw $\rightarrow$ 569 baris staging (0 sel kosong pada fitur inti) $\rightarrow$ **557 baris `accepted_for_analysis = 1`** $\rightarrow$ **523 baris `model_ready = 1`** (418 train / 105 test). Validasi warehouse mencatat `integrity_check = ok` dan nol pelanggaran foreign key. [Laporan kualitas](../../docs/laporan-kualitas-data.md) · [PR #120](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/120)
- **Kinerja 4 model produksi (pipeline serving 21 fitur, `models/train_models.py`):**
  - Linear Regression (Baseline): CV MAE Rp85.849 | Test MAE Rp82.187 | RMSE Rp112.694 | MAPE 15,00% | $R^2 = 0{,}6171$.
  - Ridge Regression (`alpha=5.0`): CV MAE Rp85.555 | Test MAE Rp82.972 | RMSE Rp113.378 | MAPE 15,06% | $R^2 = 0{,}6125$.
  - **Random Forest Regressor (Tuned, terbaik Test MAE):** CV MAE Rp78.390 | **Test MAE Rp69.786** | **RMSE Rp103.846** | MAPE 12,52% | **$R^2 = 0{,}6749$**.
  - Gradient Boosting Regressor (Tuned): **CV MAE Rp74.413** | Test MAE Rp70.935 | RMSE Rp105.331 | **MAPE 12,18%** | $R^2 = 0{,}6655$.
  - *(Eksperimen riset 40 fitur mencatat Gradient Boosting MAE uji Rp60.863,40 dan Random Forest MAE uji Rp63.046, dilaporkan terpisah di `docs/laporan-multiple-linear-regression.md`.)*
- **Pengujian Otomatis:** Suite Python (`unittest`) dan frontend JavaScript (`node`, 40/40 setelah pembaruan EDA `develop-3`) lulus.

## 4. Audit setelah periode laporan

- **Evaluasi model.** PR #135 masuk ke `develop` pada 12 Desember (WIB). Split kohort 523 berisi 418 latih dan 105 uji dengan nol irisan ID dan grup properti. Imputasi jarak memakai statistik partisi latih. Handoff kepada Esthefany tercatat di [#112](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/112#issuecomment-7642108210) dan [#133](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/133#issuecomment-7642108897). [Protokol evaluasi](../../docs/audit-evaluasi-model.md)
- **Prototipe CP4.** Impor CSV dan refresh ETL lokal menghasilkan 557 fact dan 523 baris model-ready. Audit mencatat ambang ?6%, alasan rekomendasi yang belum tampil di Tab 8, dan narasi 923 unit yang masih perlu diselaraskan dengan 557 observasi. [Catatan audit](../../docs/klasifikasi-harga-wajar.md) ? [Koordinasi #22](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/22#issuecomment-7642107489)
- **Verifikasi lokal.** `python -m unittest discover -s tests -q` meluluskan 99 tes Python. `node --test` pada enam berkas di `tests/` meluluskan 38 tes JavaScript. Artefak untuk QA dibangun ulang memakai prosedur historis pada salinan uji. [Laporan akhir](../../docs/laporan-akhir-proyek.md)
- **Integrasi dan akses publik.** PR #128 sudah digabung ke `main`. PR #138 sudah masuk `develop`. Pada 12 Desember, endpoint health kandidat Render merespons HTTP 404 dan belum ada hasil UAT yang tersedia. [PR #128](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/128) ? [PR #138](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/138) ? [#58](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/58) ? [#115](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/115)

## 5. Progres jurnal

| Bagian naskah | Penanggung jawab | % selesai |
|---|---|---:|
| Lembar jurnal target (`paper/jurnal-target.md`) & daftar referensi (`referensi/README.md`) | Epelina Pangaribuan | 100% |
| Naskah lengkap artikel (`paper/naskah-jurnal-tobakost.md`: Abstrak, Pendahuluan, Metodologi, Hasil & Pembahasan, Kesimpulan, Daftar Pustaka IEEE) | Epelina & tim | 95% (tinggal salin ke template `.docx` OJS JAIC & lengkapi program studi/email korespondensi) |

## 6. Kendala dan rencana finalisasi

| Anggota | Tindak lanjut sebelum pengumpulan |
|---|---|
| Samuel | Selaraskan laporan akhir dengan bukti terbaru dan koordinasikan QA, review, serta rilis (`v1.0-final`). [#118](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/118), [#119](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/119) |
| Intan | Verifikasi URL publik, health check, dan prediksi Render. URL menjadi syarat memulai UAT. [#58](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/58) |
| Epelina | Review & merge PR `develop-3` ke `develop`, lengkapi program studi/email korespondensi naskah jurnal, serta verifikasi jurnal target beserta sumber ilmiah. [PR #121](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/121), [#59](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/59) |
| Esthefany | Gunakan split per properti untuk training dan ablation. Sinkronkan hasil ke Tab 9 serta model card setelah hasil tersedia. Rekap UAT setelah URL aktif. [#112](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/112), [#133](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/133), [#115](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/115) |
| Novsiana dan Samuel | Konfirmasi pembagian tugas dashboard dan status UI freeze berdasarkan bukti PR yang sudah masuk. [#116](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/116), [#117](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/117) |
