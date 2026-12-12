# Kebijakan publikasi dan hak akses TobaKost (#42)

Tim menetapkan **aplikasi publik dengan data penelitian privat** pada 12 Desember 2026. Gunakan `TOBAKOST_ALLOW_PUBLIC_ROW_DATA=false` pada deployment publik. Agregat harus aman dari pencocokan dengan unit tertentu. Data detail dan ekspor penelitian dibatasi kepada pihak yang memperoleh otorisasi dan memiliki izin penggunaan yang sesuai.

## Matriks akses

| Data atau fungsi | Aplikasi publik | Pihak berwenang melalui kanal internal |
| --- | --- | --- |
| KPI, EDA, filter, ringkasan, storytelling | Agregat yang lolos pemeriksaan kelompok kecil dan identifikasi ulang | Rincian yang tercakup oleh izin penggunaan |
| Prediksi dan simulator | Estimasi dari input pengguna, dengan batasan model | Sama, ditambah pengujian internal |
| Metadata skema warehouse | Nama tabel, metadata kolom yang diizinkan dan ringkasan jumlah | Pratinjau tabel dan baris sesuai izin |
| Evaluasi holdout | Kelompok minimal 10 observasi dan nilai Rupiah dibulatkan Rp5.000 | Kasus individual dan bukti top delapan residual melalui `X-API-Key` |
| Data survei mentah, identitas kos, warehouse per unit, daftar split holdout | Akses dibatasi | Simpan dan bagikan melalui penyimpanan privat sesuai izin |
| Ekspor dataset penelitian | Akses dibatasi. Unduhan agregat harus lulus pemeriksaan yang sama dengan API | Ekspor kolom dan cakupan yang memang diizinkan melalui jalur internal |
| Penambahan data dan refresh ETL | Akses dibatasi | Operasi admin dengan `X-API-Key` |

Simpan `TOBAKOST_ADMIN_API_KEY` sebagai secret di server. Jangan menyertakannya di source code, frontend, URL, artefak build, atau bukti review. Untuk repository, rekomendasinya adalah **private** dengan akses collaborator untuk anggota dan dosen sesuai izin. Perubahan visibility atau penulisan ulang riwayat Git memerlukan persetujuan eksplisit pemilik.

## Bukti yang tersedia dan temuan pada develop

- Bukti ETL dan kontrol akses lokal dari #139 serta komentar #42 sudah tersedia. Uji pada baseline `bd27f64` setelah #145 kembali mengonfirmasi warehouse 557 observasi accepted, API publik tanpa daftar unit, dan penolakan akses individual tanpa key. Holdout publik berasal dari 105 observasi dengan kelompok minimal 10 dan pembulatan Rp5.000. Akses admin menyediakan delapan kasus residual terbesar untuk keperluan internal.
- EDA luas–tarif memakai 12 kelompok agregat, dengan minimal 46 observasi pada snapshot ini. Histogram luas masih memiliki bin dengan **1 observasi**, dan histogram tarif memiliki bin nonkosong dengan **5 observasi**. Tinjau penggabungan atau penyembunyian bin kecil dan gabungan atribut sebelum publikasi.
- Filter harga pada `GET /api/summary` dapat menyisakan **1 observasi** dan masih mengembalikan statistik tarif persis. Terapkan perlakuan konsisten pada hasil kecil dan uji kombinasi filter atau selisih antarhasil yang dapat mengungkap satu baris. Statistik per kecamatan di storytelling mencakup **7 kelompok dengan kurang dari 10 observasi** dan kelompok terkecil berisi 5 observasi. Tinjau narasi, statistik, pemfilteran, serta artefak unduhan dengan aturan yang sama.
- Ekspor CSV di browser mengikuti baris yang diterima. Mode agregat default mengosongkan baris tersebut. Pengujian lokal dengan flag opt-in `true` mengembalikan **557 baris tersamarkan** dari endpoint kohort. Karena itu, tetapkan flag false secara eksplisit pada deployment dan uji API langsung serta tombol ekspor. Bukti ekspor lama berasal dari fixture sintetis.
- Warehouse, staging, data mentah, dan split masih terlacak di repository yang publik pada saat audit. Uji #144 sebelumnya menunjukkan bahwa warehouse dan split dapat dikaitkan ke seluruh 105 anggota holdout. Kontrol HTTP hanya berlaku pada aplikasi. Koordinasikan penanganan dataset yang sudah dapat diakses dengan pemilik repo.
- [Laporan akhir](laporan-akhir-proyek.md) menyebut sumber primer Google Form, 594 respons, dan periode 24 Oktober–1 Desember 2026. Repo menyediakan data dan log teknis. Bukti persetujuan responden atau izin untuk penerbitan, akses dosen, dan ekspor kolom belum terlampir pada bukti yang diperiksa. Verifikasi deployment #58 belum dilakukan untuk keputusan ini.

## Handoff

- **Intan (#58).** Gunakan checklist deployment di bawah untuk menyiapkan bukti akses dan versi artefak. Terima manifest, hash dan metrik rilis #112 dari Esthefany.
- **Novsiana.** Kos Finder bergantung pada data per unit. Mode agregat tidak menyediakan daftar unit atau ekspor penelitian. Tampilkan keterangan akses terbatas yang jelas dan pertahankan fungsi agregat yang aman. Uji mode publik, data kosong, dan kegagalan API tanpa menambahkan fallback baris riset.
- **Esthefany (#45, #111, #112, #113).** Tinjau kelompok kecil dan klaim storytelling, pertahankan proteksi residual individual, samakan label metrik dan Model Card, lalu serahkan identitas artefak ke Intan. Gunakan [keputusan #22](klasifikasi-harga-wajar.md) untuk membedakan galat holdout dan kewajaran.
- **Samuel (#42).** Tautkan bukti izin yang benar-benar tersedia, catat pihak serta kolom yang boleh diakses, dan koordinasikan akses repo serta data dengan pemilik sebelum rilis.

## Checklist deployment untuk Intan (#58)

- [ ] Catat bukti izin, pihak berwenang, daftar kolom ekspor, dan keputusan akses GitHub bersama Samuel.
- [ ] Pin commit deployment dan manifest #112. Catat `release_id`, hash bundle, hash split, nama model dan versi paket. Verifikasi health, 557 observasi warehouse pada snapshot yang disepakati, serta smoke test prediksi dan simulator.
- [ ] Tetapkan `TOBAKOST_ALLOW_PUBLIC_ROW_DATA=false` dan simpan key admin di environment server. Uji respons tanpa key, key keliru, dan key valid untuk data internal, residual, serta endpoint tulis/ETL pada lingkungan yang sesuai.
- [ ] Uji `/api/data`, `/api/issue44/data`, `/api/warehouse`, `/api/summary`, `/api/storytelling`, Tab 9, EDA, filter dan ekspor di URL deployment. Catat bukti bahwa baris dan file riset tidak dapat diunduh dari jalur publik. Uji kelompok kecil, kombinasi filter, pagar histogram, dan selisih antarringkasan.
- [ ] Verifikasi bersama Novsiana bahwa Kos Finder dan tombol ekspor menjelaskan pembatasan dalam mode publik. Simpan bukti penerimaan yang tidak memuat identitas atau kredensial.
