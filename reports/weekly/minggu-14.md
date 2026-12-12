# Laporan Mingguan - Kelompok 10 - Minggu ke-14 (Finalisasi Proyek)

**Proyek:** TobaKost Analytics & ML  
**Periode:** 5–12 Desember 2026 (WIB) — Finalisasi & Sinkronisasi Proyek Akhir  
**Status:** Hijau (Siap Review PR ke `develop` & Pengumpulan Akhir; URL publik deployment & rekap UAT final menunggu verifikasi tim)

> **Catatan historis:** Revisi awal `minggu-14.md` sempat mencatat angka snapshot lama Issue #15 (`328 raw / 312 accepted / 260 model_ready`). Seluruh angka pada laporan final di bawah ini telah diselaraskan dengan kohort aktif resmi proyek (`594 raw / 569 staging / 557 accepted / 523 model_ready`).

## 1. Target vs capaian

| Target minggu ini | Status | Bukti |
|---|---|---|
| Satukan ETL survei, pencatatan kualitas, & pipeline tunggal (`#42`) | Selesai | Commit `9aafbe2`, `db993e1`; [PR #110](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/110), [PR #120](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/120) |
| Finalisasi analisis deskriptif (`#89`), korelasi & Chi-Square (`#88`), fasilitas (`#26`), & pembaruan visualisasi EDA + peta kecamatan BIG | Selesai | Commit `9b92f70`, `1e0eea3`, `74cdfde`, `38df6ff`; [PR #102](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/102), [#104](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/104), [#107](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/107), [#109](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/109), [#122](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/122) |
| Sinkronisasi pelatihan model ML, registry manifest, model card, & verifikasi endpoint API pada warehouse aktif (523 `model_ready`) | Selesai | `python models/train_models.py`, `models/metrics_summary.json`, `models/tuning_report.json`, `models/registry/model_manifest.json`, `models/model_card.md`, [PR #106](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/106) |
| Penyusunan target jurnal (`paper/jurnal-target.md`) & draf naskah jurnal ilmiah (`paper/naskah-jurnal-tobakost.md`) | Selesai | `paper/jurnal-target.md` (JAIC SINTA 3), `paper/naskah-jurnal-tobakost.md` |
| Finalisasi draf Laporan Akhir Proyek & dokumen Word (`.docx`) | Selesai | `docs/laporan-akhir-proyek.md`, `docs/laporan-akhir-proyek.docx`, grafik evaluasi `reports/figures/model_eval/`, [PR #118](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/118), [PR #121](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/121) |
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

- **Dataset aktif (`SurveyKosTobaNew.csv`):** 594 baris raw $\rightarrow$ 569 baris staging (0 sel kosong pada fitur inti) $\rightarrow$ **557 baris `accepted_for_analysis = 1`** $\rightarrow$ **523 baris `model_ready = 1`** (418 train / 105 test).
- **Kinerja 4 model produksi (pipeline serving 21 fitur, `models/train_models.py`):**
  - Linear Regression (Baseline): CV MAE Rp85.849 | Test MAE Rp82.187 | RMSE Rp112.694 | MAPE 15,00% | $R^2 = 0{,}6171$.
  - Ridge Regression (`alpha=5.0`): CV MAE Rp85.555 | Test MAE Rp82.972 | RMSE Rp113.378 | MAPE 15,06% | $R^2 = 0{,}6125$.
  - **Random Forest Regressor (Tuned, terbaik Test MAE):** CV MAE Rp78.390 | **Test MAE Rp69.786** | **RMSE Rp103.846** | MAPE 12,52% | **$R^2 = 0{,}6749$**.
  - Gradient Boosting Regressor (Tuned): **CV MAE Rp74.413** | Test MAE Rp70.935 | RMSE Rp105.331 | **MAPE 12,18%** | $R^2 = 0{,}6655$.
  - *(Eksperimen riset 40 fitur mencatat Gradient Boosting MAE uji Rp60.863,40, dilaporkan terpisah di `docs/laporan-multiple-linear-regression.md`.)*
- **Pengujian Otomatis:** Suite Python (`unittest`) dan frontend JavaScript (`node`) lulus.

## 4. Progres jurnal

| Bagian naskah | Penanggung jawab | % selesai |
|---|---|---:|
| Lembar jurnal target (`paper/jurnal-target.md`) & daftar referensi (`referensi/README.md`) | Epelina Pangaribuan | 100% |
| Naskah lengkap artikel (`paper/naskah-jurnal-tobakost.md`: Abstrak, Pendahuluan, Metodologi, Hasil & Pembahasan, Kesimpulan, Daftar Pustaka IEEE) | Epelina & tim | 95% (tinggal salin ke template `.docx` OJS JAIC & lengkapi program studi/email korespondensi) |

## 5. Kendala & tindak lanjut tim sebelum pengumpulan akhir

- Melakukan review PR lintas anggota dari `develop-3` ke `develop` (dan PR checkpoint ke `main`) sesuai aturan *no self-merge*.
- Melengkapi item non-kode pada laporan akhir: URL publik deployment Render setelah deploy aktif (`#58`), tangkapan layar aplikasi, catatan uji kegunaan responden (`#115`), nama program studi, dan persentase kontribusi anggota.
- Menyelaraskan hasil evaluasi split berkelompok (`#132`/`#133`) sesuai catatan audit model.

## 6. Rencana penutupan proyek

| Nama | Tindakan penutupan | Target |
|---|---|---|
| Semua anggota | Review & merge PR final ke `develop` $\rightarrow$ `main`, lengkapi tangkapan layar & uji pengguna, serta pasang tag `v1.0-final` | Pengumpulan CP5 |
