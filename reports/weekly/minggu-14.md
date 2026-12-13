# Laporan Mingguan — Kelompok 10 — Minggu ke-14

- **Proyek:** TobaKost Analytics & ML
- **Periode:** 5–11 Desember 2026 (WIB)
- **Pembaruan audit:** 14 Desember 2026 (WIB)
- **Status:** Hijau (teknis) / Kuning (administratif). Production Render terverifikasi pada `main` `84febd3`, smoke publik/admin lulus 14 Desember 2026 pukul 00.30 WIB, UAT dan jurnal selesai; tersisa kelengkapan administratif (logbook tim & peer assessment) sebelum tag `v1.0-final`.

## 1. Target vs capaian

| Target | Status | Capaian dan bukti |
|---|---|---|
| Satukan ETL survei dan pencatatan kualitas | Selesai untuk pipeline lokal | Perbaikan kategori lantai dan entrypoint ETL masuk ke `develop`. [PR #110](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/110), [PR #120](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/120) |
| Lengkapi analisis deskriptif dan diagnostik | Sebagian | Analisis harga, jarak, keamanan, dan korelasi sudah tersedia. Analitik status penyewa dan kecamatan sudah masuk `develop` melalui PR #122. [PR #102](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/102), [#104](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/104), [#107](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/107), [#109](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/109), [#122](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/122) |
| Finalisasi model dan prototipe untuk rilis | Diterima secara lokal | #112 dan #111 terintegrasi. Bukti pasca-merge mencatat 141 tes Python dan 57 tes JavaScript lulus. #58 menunggu paket produksi tervalidasi dan izin publikasi. #115 menunggu URL yang lolos smoke. [Penerimaan teknis](../../docs/penerimaan-teknis-tobakost.md) |
| Kompilasi paket pengumpulan | Sebagian | Draf laporan akhir masuk melalui PR #121 dan diperbarui melalui [PR #136](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/136). Paket akhir masih menunggu bukti deployment, UAT, dan review tim. [PR #121](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/121), [#59](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/59), [#119](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/119) |

## 2. Kontribusi anggota

| Anggota | Kontribusi | Bukti |
|---|---|---|
| Samuel Bona Tua Hutagaol | Menyelaraskan kategori lantai, log ETL, dan Tab Warehouse. | [PR #110](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/110), [#120](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/120) |
| Intan Sonia Siregar | Menyiapkan Render dan health check, serta mengerjakan matriks korelasi dan uji Chi-kuadrat. | [PR #100](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/100), [#105](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/105), [#107](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/107) |
| Epelina Pangaribuan | Membuat grafik interaktif jarak dan analisis keamanan serta parkir, menyeleksi referensi, dan mengajukan draf laporan akhir. | [PR #102](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/102), [#104](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/104), [#108](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/108), [#121](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/121) |
| Esthefany Christin Sipahutar | Memperbaiki fitur CCTV serta menyiapkan eksperimen MLR, perbandingan empat model, dan analisis residual. | [PR #103](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/103), [#106](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/106) |
| Novsiana Silalahi | Menggabungkan analisis deskriptif tarif dan mengajukan integrasi analitik status penyewa dan kecamatan. | [PR #109](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/109), [#122](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/122) |

Estimasi jam kerja per anggota menunggu rekap logbook.

## 3. Metrik minggu ini

- **Aktivitas:** 24 commit non-merge terintegrasi ke `develop`; di tingkat repo, 19 PR digabung dan 10 issue ditutup selama periode laporan. [Riwayat commit](https://github.com/Samuga-14/da-ds-2026-kelompok-10/commits/develop/) · [PR digabung](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pulls?q=is%3Apr+is%3Amerged+merged%3A2026-12-04T17%3A00%3A00Z..2026-12-11T16%3A59%3A59Z) · [Issue ditutup](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues?q=is%3Aissue+is%3Aclosed+closed%3A2026-12-04T17%3A00%3A00Z..2026-12-11T16%3A59%3A59Z)
- **Data:** 594 baris mentah, 569 staging, 557 lolos analisis, dan 523 siap model (418 latih, 105 uji). Validasi warehouse mencatat `integrity_check = ok` dan nol pelanggaran foreign key. [Laporan kualitas](../../docs/laporan-kualitas-data.md) · [PR #120](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/120)
- **Model produksi pada pembaruan audit:** Gradient Boosting (Tuned) 21 fitur, dipilih berdasarkan MAE CV berkelompok **Rp80.621/bulan**. Pada 105 holdout, MAE **Rp74.756/bulan** dan R² **0,6769**. Eksperimen hedonik 40 fitur dilaporkan terpisah. [Bukti QA dan metrik](../../docs/qa-integrasi-end-to-end-119.md)

## 4. Audit setelah periode laporan

- **Evaluasi model.** PR #135 masuk ke `develop` pada 12 Desember (WIB). Split kohort 523 berisi 418 latih dan 105 uji dengan nol irisan ID dan grup properti. Imputasi jarak memakai statistik partisi latih. Handoff kepada Esthefany tercatat di [#112](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/112#issuecomment-7642108210) dan [#133](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/133#issuecomment-7642108897). [Protokol evaluasi](../../docs/audit-evaluasi-model.md)
- **Prototipe CP4.** Impor CSV dan refresh ETL lokal menghasilkan 557 fact dan 523 baris model-ready. Audit mencatat ambang ?6%, alasan rekomendasi yang belum tampil di Tab 8, dan narasi 923 unit yang masih perlu diselaraskan dengan 557 observasi. [Catatan audit](../../docs/klasifikasi-harga-wajar.md) ? [Koordinasi #22](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/22#issuecomment-7642107489)
- **Verifikasi lokal.** `python -m unittest discover -s tests -q` meluluskan 99 tes Python. `node --test` pada enam berkas di `tests/` meluluskan 38 tes JavaScript. Artefak untuk QA dibangun ulang memakai prosedur historis pada salinan uji. [Laporan akhir](../../docs/laporan-akhir-proyek.md)
- **Integrasi dan akses publik.** PR #128 sudah digabung ke `main`. PR #138 sudah masuk `develop`. Pada 12 Desember, endpoint health kandidat Render merespons HTTP 404 dan belum ada hasil UAT yang tersedia. [PR #128](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/128) ? [PR #138](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/138) ? [#58](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/58) ? [#115](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/115)

### Pembaruan setelah PR #140 dan #141

- **Integrasi.** PR #140 mengintegrasikan pembaruan grafik EDA dan tesnya. PR #141 mengintegrasikan eksperimen ablation, validasi antar-kecamatan, dan batas verifikasi identitas properti. Keduanya diverifikasi pada snapshot `develop` `80dba22`. [PR #140](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/140) · [PR #141](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/141)
- **Interpretasi #133.** Tanpa blok fasilitas, MAE naik di seluruh fold pada kedua kohort. Tanpa blok jarak, rerata MAE turun pada kedua kohort. Hasil berasal dari Random Forest dengan parameter tetap, memakai partisi latih. Holdout tetap dicadangkan untuk #112. Kontrak 21 fitur produksi berlaku hingga tim menyetujui perubahan. [Hasil dan protokol](../experiments/issue-133/README.md) · [Handoff ke Esthefany](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/112#issuecomment-7644210442)

| Kohort | MAE CV 21 fitur | MAE CV tanpa fasilitas | MAE CV tanpa jarak | MAE berbobot antar-kecamatan |
| --- | ---: | ---: | ---: | ---: |
| Utama 523 | Rp82.414 | Rp98.446 | Rp80.799 | Rp85.997 |
| Sensitivitas 544 | Rp87.779 | Rp120.551 | Rp84.840 | Rp90.106 |

- **Penerimaan #42.** Impor CSV dan refresh ETL diuji di salinan kerja, menghasilkan 594 raw → 569 staging → 557 fact → 523 model-ready. Log mencatat empat langkah berhasil, integritas SQLite `ok` dan nol pelanggaran foreign key. Lima tes otomasi serta 16 tes akses lulus. Ekspor terfilter diuji dengan fixture sintetis. Izin publikasi dan kolom ekspor di deployment masih menunggu. [#42](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/42)
- **QA persiapan.** Pada `80dba22`, tabel kedua kohort direproduksi, 13 tes Python terkait evaluasi dan fitur lulus, dan 40 tes frontend lulus. Checklist QA kandidat dicatat di #119. Health kandidat Render masih mengembalikan HTTP 404 pada 12 Desember 2026. [#119](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/119) · [#58](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/58)

## 5. Progres jurnal

Tabel evaluasi dan grafik residual tersedia sebagai bahan bagian Hasil dan Pembahasan. Daftar pustaka memuat 14 entri, termasuk satu artikel yang ditarik dan dikeluarkan dari sitasi. Lembar target serta persentase penyelesaian naskah masih perlu dikonfirmasi. [Daftar referensi](../../referensi/README.md) · [Lembar target](../../paper/jurnal-target.md) · [#90](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/90) · [#114](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/114)

## 6. Kendala dan rencana finalisasi

| Anggota | Tindak lanjut sebelum pengumpulan |
|---|---|
| Samuel | #42, #58, #118, #119, #62. Siapkan izin dan deployment, susun laporan akhir dengan bantuan Codex, lalu gunakan hasil UAT aktual untuk QA dan pengumpulan. |
| Esthefany | #114 dan #115. Tulis hasil pemodelan, serahkan paket produksi tervalidasi secara privat kepada Samuel, dan jalankan UAT setelah smoke #58 lulus. |
| Epelina | #90 dan #59. Siapkan referensi, pendahuluan, metode, jurnal target, dan naskah. |

Persiapan deployment dan jurnal berjalan paralel. Bukti Render dan analisis diagnostik Intan, termasuk [PR #159](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/159), serta kontribusi EDA, kualitas data, dan dashboard Novsiana tetap tercatat. [Peta tugas final](../../docs/issue-task-map.md).

Preflight kandidat lokal `c8bf9c4` lulus 141 tes Python, 57 tes JavaScript, dan smoke HTTP publik/admin dengan rilis pembanding. Laporan akhir memakai bukti evaluasi berkelompok dan hasil QA yang sudah tercatat. Deploy live dan UAT belum memiliki hasil untuk dilaporkan. [Checklist QA kandidat](../../docs/qa-integrasi-end-to-end-119.md#6-persiapan-samuel-setelah-pr-160) · [draf laporan](../../docs/laporan-akhir-proyek.md).

## 7. Pembaruan pengumpulan · 13 Desember 2026 (WIB)

- Production Render merespons health dan menampilkan 557 listing berizin pada pemeriksaan anonim. Warehouse berisi 557 accepted, 523 siap model, serta empat algoritma. Gradient Boosting (Tuned) tetap referensi produksi.
- Hotfix LF/CRLF dan katalog sudah terintegrasi lewat #169 dan #171. SHA main baseline saat pemeriksaan adalah `19a9b0a`. [Deployment](https://tobakost-analytics.onrender.com/) · [PR hotfix](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/169) · [PR katalog](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/171)
- Hasil smoke admin pada production dan rekap sesi UAT 3–5 pengguna belum tercatat pada pemeriksaan ini. Kandidat UI menunggu QA dan review. Tag final menunggu penerimaan. [#42](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/42) · [#115](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/115) · [#119](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/119)

## 8. Penerimaan dan pengumpulan · 14 Desember 2026 (WIB)

- Samuel mencocokkan Source Render `9e6415f` dengan main dan menyelesaikan smoke publik/admin. Akses penelitian tetap dibatasi dan #42 ditutup. Esthefany melaksanakan UAT tiga pengguna. Hasilnya 11 lulus penuh, satu selesai dengan hambatan, dan nol gagal dari 12 evaluasi tugas. #58 dan #115 ditutup dengan bukti aktual. [Deployment](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/58) · [Rekap UAT](../../docs/hasil-uji-pengguna-uat.md)
- Esthefany menerima hotfix filter global [PR #177](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/177). Retest teknis lulus pada 1440 dan 390 piksel (86 listing pada kombinasi uji, perbandingan tiga kos, prediksi, dan simulator lulus); 154 tes Python dan 58 tes JavaScript lulus, serta launcher lokal sudah diperbaiki. Promosi [PR #178](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/178) menghasilkan `84febd3` dan Source Render sudah cocok. Retest production mengonfirmasi filter publik dan pembatasan kelompok kecil. Smoke publik/admin gabungan lulus pada 14 Desember 2026 pukul 00.30 WIB untuk SHA yang sama. [Catatan QA](../../docs/qa-dashboard-117.md)
- Epelina menyerahkan laporan teknis pendukung, referensi dan naskah jurnal. #90 dan #59 sudah ditutup. Kontribusi anggota tetap dirujuk pada PR dan laporan mingguan masing-masing. [Dokumen akademik](https://github.com/Samuga-14/da-ds-2026-kelompok-10/pull/176) · [#90](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/90) · [#59](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/59)
- GitHub mengonfirmasi repository privat, proteksi main, dan akses efektif akun dosen yang dikonfirmasi Samuel. Presentasi ditunda sesuai keputusan Samuel. Logbook tim dan peer assessment belum tersedia. Rubrik mencantumkan keduanya dan slide. Video demo tidak tercantum sebagai berkas tersendiri. [Checklist pengumpulan](../../docs/checklist-pengumpulan-62.md)
