# Penerimaan teknis TobaKost

Samuel mencatat penerimaan fitur dan UI pada 12 Desember 2026. Baseline `develop` setelah PR #149–#157 adalah `0cf0a8b0459fdd69e73d34f58398331a2e67d7c7`.

| Pengujian ulang pada salinan baseline | Hasil |
| --- | --- |
| `python -m unittest discover -s tests -p "test_*.py"` | 141 lulus, 42,893 detik |
| `node --test tests/*.js` | 57 lulus |
| Smoke HTTP lokal pada build tanpa training | Lulus untuk API publik dan admin, prediksi, simulator, dan akses file |

Suite pasca-merge dijalankan satu kali. Bukti browser berasal dari QA Chrome PR #153 dan #157 yang sudah merged. Smoke lokal memakai rilis grouped `64b873217244`, yang memiliki hash holdout dan metrik sama dengan rilis target `503226fc5cc8`. Paket produksi kemudian lulus clean build dan smoke pada kandidat `069e2df`. Model dan protokol produksi tidak diubah. [QA integrasi dan hash rilis](qa-integrasi-end-to-end-119.md).

| Issue | Bukti penerimaan |
| --- | --- |
| #43 | Intan memeriksa luas–tarif lewat scatter internal serta Pearson dan Spearman dengan `n=557`. Analisis lantai mencakup tabulasi, median, boxplot internal dan uji perbedaan. Definisi zona kampus dan ukuran kelompok dicatat. |
| #47 | Laporan Intan memuat `n`, rata-rata, median, grafik keamanan, parkir, dan akses 24 jam, dilengkapi Kruskal–Wallis dan Mann–Whitney dengan Holm. Laporan lintas domain mencatat koreksi BH. |
| #34 dan #20 | Lima pertanyaan diagnostik dijawab dan didukung empat grafik agregat. Definisi, ukuran kelompok, implikasi penyewa/pemilik, dan batas asosiasi tercatat. Atribusi analisis Intan dan Novsiana serta integrasi Esthefany dipertahankan. |
| #45 | Tab 6 memakai 557 accepted, lima temuan, rekomendasi, dan keterbatasan. API mengikat bukti ke hash snapshot, mengecualikan artefak lama yang tidak cocok dan melindungi komplemen kelompok kecil, termasuk saat ada nilai hilang. |
| #60 | QA Chrome pascaintegrasi mencatat 15 visual publik, lima jenis advanced, empat KPI, dan nol overflow atau exception pada desktop 1440 dan mobile 390. Bukti #117 mencakup tooltip, cross-filter treemap–peta, drill-down sampai agregat kecamatan, dan kegagalan HTTP 503. Rincian desa atau unit berada di luar cakupan visual publik. |
| #22 | API dan UI terintegrasi lewat PR #150 dan smoke pasca-merge. Gunakan ±6,00% inklusif dengan selisih terhadap prediksi referensi, Rupiah bulanan positif utuh, dan persentase dibulatkan dua desimal. Model manifest adalah referensi standar. Kalkulator dapat memakai estimator alternatif dan simulator mempertahankan estimator yang sama pada baseline serta upgrade. UI memakai kategori, warna, dan alasan dari API. |

Rujukan [laporan diagnostik](laporan-diagnostik-why-happened.md), [laporan keamanan](laporan-keamanan-parkir-akses-24-jam.md), [QA dashboard](qa-dashboard-117.md), [kontrak harga](klasifikasi-harga-wajar.md), dan [QA integrasi](qa-integrasi-end-to-end-119.md). Keluaran diagnostik per kasus tetap pada jalur internal. Penerimaan menggunakan bukti eksekusi yang sudah tergabung.

Toleransi #22 adalah batas operasional. Tab 9 melaporkan galat relatif dengan harga aktual sebagai penyebut, sedangkan #22 memakai prediksi referensi. Pada holdout produksi yang tercatat, masing-masing aturan menghitung 31/105 dan 33/105 kasus. [Definisi metrik](klasifikasi-harga-wajar.md).

**Feature freeze dan UI freeze berlaku sejak baseline ini.** Jalur rilis tetap mencakup perbaikan penghambat yang terbukti, konfigurasi deployment, smoke test, dan UAT. Review kandidat main #119 dilakukan sebelum deployment. Code freeze akhir dan rilis #62 mengikuti smoke live, UAT, review deliverable, dan persetujuan tim.

## Penugasan paralel

| Issue | Penanggung jawab | Bukti yang disiapkan |
| --- | --- | --- |
| #42 | Samuel | Bukti izin, cakupan ekspor, akses anggota/dosen, verifikasi visibility setelah perubahan manual, dan kontrol di deployment. |
| #58 | Samuel | [Build Render, akses privat, verifikasi rilis, dan smoke test](persiapan-deployment-58.md). Esthefany menyerahkan paket rilis melalui kanal privat. |
| #115 | Esthefany | Instrumen uji 3–5 pengguna dan catatan aktual setelah aplikasi dapat dipakai. |
| #90 | Epelina | 20 referensi terverifikasi, Introduction serta Materials and Methods. Catat DOI bila tersedia dan tautan penerbit untuk verifikasi. |
| #114 | Esthefany | Results and Discussion empat estimator, pemilihan CV MAE, holdout 105, dan sensitivitas kohort 544 secara terpisah. Kaitkan narasi dengan bukti dan bahas keterbatasan generalisasi. |
| #59 | Epelina | Verifikasi cakupan dan templat jurnal target, lalu gabungkan bagian naskah setelah ditinjau. |
| #118 | Samuel | Susun laporan mingguan dan laporan akhir dengan bantuan Codex. Rujuk bukti eksperimen, dokumentasi, dan kontribusi asli. Isi deployment dan UAT setelah bukti aktual tersedia. |
| #119 | Samuel | Verifikasi kandidat melalui clean build dari model yang sudah tersedia, regresi, kontrol akses, deployment, UAT, dan review independen sebelum merge ke main. |
| #62 | Samuel | Kompilasi laporan, naskah, slide, serta logbook dan deklarasi AI. Finalisasi tag setelah luaran dan QA diterima tim. |

Bukti Novsiana pada #15/#26 mencakup mutu data dan fasilitas. PR #159 karya Intan sudah merged sebagai dokumentasi pelengkap #20. Telaah dokumentasinya mengonfirmasi 17 tautan, termasuk 15 tautan relatif yang valid. Untuk naskah publik, gunakan agregasi terlindungi pada [laporan diagnostik terintegrasi](laporan-diagnostik-why-happened.md). Label kelas di PR #159 memuat simbol `?` di tiga tempat dan ringkasannya memuat nilai ekstrem.

Penyusunan jurnal dan kesiapan deployment berjalan paralel. Kelola instrumen dan catatan peserta pada kanal privat sesuai izin. [Kebijakan #42](kebijakan-akses-data.md) · [peta tugas final](issue-task-map.md).
