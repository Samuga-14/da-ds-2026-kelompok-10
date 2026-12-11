# Laporan Mingguan - Kelompok 10 - Minggu ke-14 (Finalisasi Proyek)

**Periode:** 10/12/2026 (Finalisasi & Sinkronisasi Proyek Akhir)  
**Status:** Hijau (Siap Review PR & Pengumpulan Akhir)

> **Catatan historis:** Revisi awal `minggu-14.md` sempat mencatat angka snapshot lama Issue #15 (`328 raw / 312 accepted / 260 model_ready`). Seluruh angka pada laporan final di bawah ini telah diselaraskan dengan kohort aktif resmi proyek (`594 raw / 569 staging / 557 accepted / 523 model_ready`).

## 1. Target vs capaian

| Target minggu ini | Status | Bukti |
|---|---|---|
| Finalisasi analisis deskriptif (`#89`), korelasi & Chi-Square (`#88`), fasilitas (`#26`), & pipeline ETL tunggal (`#42`) | Selesai | Commit `9b92f70`, `1e0eea3`, `74cdfde`, `9aafbe2`, `db993e1` (`origin/develop`) |
| Sinkronisasi pelatihan model ML, registry manifest, & verifikasi endpoint API pada warehouse aktif (523 `model_ready`) | Selesai | `python models/train_models.py`, `models/metrics_summary.json`, `models/tuning_report.json`, `models/registry/model_manifest.json`, `models/model_card.md` |
| Penyusunan target jurnal (`paper/jurnal-target.md`) & draf naskah jurnal ilmiah (`paper/naskah-jurnal-tobakost.md`) | Selesai | `paper/jurnal-target.md` (JAIC SINTA 3), `paper/naskah-jurnal-tobakost.md` |
| Finalisasi draf Laporan Akhir Proyek & dokumen Word (`.docx`) | Selesai | `docs/laporan-akhir-proyek.md`, `docs/laporan-akhir-proyek.docx`, grafik evaluasi `reports/figures/model_eval/` |
| Perapihan logbook mingguan & verifikasi seluruh unit test Python dan JavaScript | Selesai | `reports/weekly/minggu-01.md`..`minggu-14.md`, `unittest` & `node` tests |

## 2. Kontribusi anggota

| Nama | Tugas minggu ini | Tautan commit/PR/issue | Jam kerja |
|---|---|---|---|
| Samuel Bona Tua Hutagaol (`@Samuga-14`) | Sinkronisasi entrypoint ETL tunggal, log eksekusi kualitas data (`#42`), perbaikan `kategori_lantai` | `ba777ae`, `9aafbe2`, PR `#110` | `[rekap tim]` |
| Epelina Oktavia Pangaribuan (`@EpelinaPangaribuan`) | Analisis statistik fasilitas (`#26`), peningkatan visualisasi dashboard, draf laporan akhir, target & naskah jurnal | `74cdfde`, `c8ba835`, `ff9c71e`, `db993e1`, `paper/` | `[rekap tim]` |
| Intan Sonia Siregar (`@intansrg30`) | Finalisasi analisis korelasi & Chi-Square (`#88`), kesiapan health check Render | `cd8bb38`, `1e0eea3`, `9e75425`, `daa4b16`, PR `#105`, `#107` | `[rekap tim]` |
| Novsiana Silalahi (`@NovsianaSilalahi`) | Analisis deskriptif tarif (`#89`) & visualisasi kategori penghuni/status penyewa | `9b92f70`, PR `#109` | `[rekap tim]` |
| Esthefany Christin Sipahutar (`@esthefanysipahutar`) | Perbaikan fitur CCTV, tuning model, serta laporan MLR & analisis residual (`#18`, `#29`, `#38`) | `b8ec312`, `4947395`, PR `#103`, `#106` | `[rekap tim]` |

## 3. Metrik proyek terverifikasi

- **Dataset aktif (`SurveyKosTobaNew.csv`):** 594 baris raw $\rightarrow$ 569 baris staging (0 sel kosong) $\rightarrow$ **557 baris `accepted_for_analysis = 1`** $\rightarrow$ **523 baris `model_ready = 1`** (418 train / 105 test).
- **Kinerja 4 model (pipeline serving 21 fitur, `models/train_models.py`):**
  - Linear Regression (Baseline): CV MAE Rp85.849 | Test MAE Rp82.187 | RMSE Rp112.694 | MAPE 15,00% | $R^2 = 0{,}6171$.
  - Ridge Regression (`alpha=5.0`): CV MAE Rp85.555 | Test MAE Rp82.972 | RMSE Rp113.378 | MAPE 15,06% | $R^2 = 0{,}6125$.
  - **Random Forest Regressor (Tuned, terbaik Test MAE):** CV MAE Rp78.390 | **Test MAE Rp69.786** | **RMSE Rp103.846** | MAPE 12,52% | **$R^2 = 0{,}6749$**.
  - Gradient Boosting Regressor (Tuned): **CV MAE Rp74.413** | Test MAE Rp70.935 | RMSE Rp105.331 | **MAPE 12,18%** | $R^2 = 0{,}6655$.
- **Pengujian Otomatis:** Suite Python (`unittest`) dan frontend JavaScript (`node`) lulus.

## 4. Progres jurnal

| Bagian naskah | Penanggung jawab | % selesai |
|---|---|---:|
| Lembar jurnal target (`paper/jurnal-target.md`) | Epelina Pangaribuan | 100% |
| Naskah lengkap artikel (`paper/naskah-jurnal-tobakost.md`: Abstrak, Pendahuluan, Metodologi, Hasil & Pembahasan, Kesimpulan, 12 Daftar Pustaka IEEE) | Epelina & tim | 95% (tinggal salin ke template `.docx` OJS JAIC & lengkapi program studi/email korespondensi) |

## 5. Kendala & tindak lanjut tim sebelum pengumpulan akhir

- Melakukan review PR lintas anggota dari `develop-3` ke `develop` (dan PR checkpoint ke `main`) sesuai aturan *no self-merge*.
- Melengkapi item non-kode pada laporan akhir: URL publik deployment Render setelah deploy aktif, tangkapan layar aplikasi, catatan uji kegunaan responden, nama program studi, dan persentase kontribusi anggota.

## 6. Rencana penutupan proyek

| Nama | Tindakan penutupan | Target |
|---|---|---|
| Semua anggota | Review & merge PR final ke `develop` $\rightarrow$ `main`, lengkapi tangkapan layar & uji pengguna, serta pasang tag `v1.0-final` | Pengumpulan CP5 |
