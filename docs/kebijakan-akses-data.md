# Kebijakan publikasi dan hak akses TobaKost (#42)

Tim menetapkan **aplikasi publik dengan data penelitian privat** pada 12 Desember 2026. Gunakan `TOBAKOST_ALLOW_PUBLIC_ROW_DATA=false` pada deployment publik. Agregat harus aman dari pencocokan dengan unit tertentu. Data detail dan ekspor penelitian dibatasi kepada pihak yang memperoleh otorisasi dan memiliki izin penggunaan yang sesuai.

## Akses fitur publik dan publikasi listing

Seluruh sepuluh tab, dashboard, prediksi empat model, evaluasi agregat, dan simulator dapat dipakai tanpa login atau API key. Tab 10 menampilkan metadata, jumlah observasi, kualitas, serta alur ETL. Operasi tulis, refresh, dan pratinjau baris penelitian memerlukan akses admin. Akses fitur publik tidak berarti izin untuk menerbitkan data survei.

Kos Finder menggunakan katalog terpisah di `catalog/tobakost-public-listings.json` pada repository privat. Pada rilis ini, Samuel mengonfirmasi izin tayang untuk nama kos, kecamatan, tarif bulanan, luas dan fasilitas pada 557 observasi accepted. Sumber persetujuan dan pencocokan ID survei tetap dikelola melalui penyimpanan riset internal. [Konfirmasi #42](https://github.com/Samuga-14/da-ds-2026-kelompok-10/issues/42).

Setel `TOBAKOST_PUBLIC_LISTINGS_PATH=catalog/tobakost-public-listings.json` dari root aplikasi. Blueprint `render.yaml` memuat nilai ini. Untuk layanan Render yang dibuat lewat formulir, tambahkan variabel yang sama di Environment sebelum redeploy. Kos Finder menampilkan periode survei 24 Oktober–1 Desember 2026 dan mengarahkan pengguna untuk mengonfirmasi ketersediaan ke pengelola.

Format katalog berupa objek JSON dengan `schema: "tobakost-public-listings-v1"` dan array `listings`. Setiap entri harus memiliki `approved_for_publication: true`, ID publik `LST-…`, judul tampilan yang disetujui, kecamatan, tarif bulanan `monthly_rp`, luas `area_m2`, dan array `facilities`. Nilai fasilitas yang didukung adalah `ac`, `wifi`, dan `km_dalam`. API menyalin hanya kolom tampilan dan tidak mengaitkan ID listing dengan ID survei. Jangan memasukkan identitas responden, alamat penelitian, kontak privat, atau informasi yang belum disetujui ke judul atau kolom publik.

Jika katalog belum dikonfigurasi, Kos Finder menampilkan status persetujuan listing. Jika katalog aktif, pengguna dapat mencari, menyaring, dan membandingkan hingga tiga listing. Katalog rusak atau tidak terjangkau ditampilkan sebagai kegagalan pemuatan. Ketiga kondisi ini tidak memakai fallback ke baris survei. Ketentuan agregat survei dan verifikasi live #42 tetap berlaku.

## Matriks akses

| Data atau fungsi | Aplikasi publik | Pihak berwenang melalui kanal internal |
| --- | --- | --- |
| Listing Kos Finder | Hanya listing dan kolom yang secara eksplisit disetujui untuk publikasi | Katalog dikelola dan ditinjau terpisah dari survei |
| KPI, EDA, filter, ringkasan, storytelling | Agregat yang lolos pemeriksaan kelompok kecil dan identifikasi ulang | Rincian yang tercakup oleh izin penggunaan |
| Prediksi dan simulator | Estimasi dari input pengguna, dengan batasan model | Sama, ditambah pengujian internal |
| Metadata skema warehouse | Nama tabel, metadata kolom yang diizinkan dan ringkasan jumlah | Pratinjau tabel dan baris sesuai izin |
| Evaluasi holdout | Kelompok minimal 10 observasi dan nilai Rupiah dibulatkan Rp5.000 | Kasus individual dan bukti top delapan residual melalui `X-API-Key` |
| Data survei mentah, identitas kos, warehouse per unit, daftar split holdout | Akses dibatasi | Simpan dan bagikan melalui penyimpanan privat sesuai izin |
| Ekspor dataset penelitian | Akses dibatasi. Unduhan agregat harus lulus pemeriksaan yang sama dengan API | Ekspor kolom dan cakupan yang memang diizinkan melalui jalur internal |
| Penambahan data dan refresh ETL | Akses dibatasi | Operasi admin dengan `X-API-Key` |

Simpan `TOBAKOST_ADMIN_API_KEY` sebagai secret di server. Jangan menyertakannya di source code, frontend, URL, artefak build, atau bukti review. Kebijakan repository adalah **private**, dengan akses anggota tim dan dosen berwenang sesuai izin. Pemilik mengatur visibility dan akses. Pemeriksaan pada 13 Desember 2026 menunjukkan repository masih public. Samuel akan mengubahnya secara manual sebelum deployment dan mencatat kembali akses efektif anggota serta dosen.

## Keputusan penerimaan PM

Rilis publik memakai `TOBAKOST_ALLOW_PUBLIC_ROW_DATA=false`. Statistik tarif publik dibulatkan ke kelipatan Rp5.000 atau lebih kasar bila diperlukan. Terapkan minimum 10 observasi, perlindungan komplemen, serta pembatasan kombinasi filter pada seluruh keluaran agregat. Jurnal dan laporan hanya boleh memakai hasil agregat yang tervalidasi dan diizinkan untuk diterbitkan. Data mentah, identitas, baris warehouse, split, residual individual, artefak sensitif, dan ekspor individual hanya dapat diakses lewat jalur privat oleh pihak yang memiliki izin untuk tujuan dan kolom yang diminta.

Pada baseline `0cf0a8b0459fdd69e73d34f58398331a2e67d7c7`, pengujian pasca-merge menerima proteksi teknis **lokal** dari PR #147, #155, dan #157. Riwayat temuan di bawah mencatat kondisi saat pemeriksaan awal. Bukti persetujuan responden atau izin publikasi, cakupan ekspor, daftar pihak berwenang, serta smoke test deployment masih belum tersedia. Issue #42 tetap terbuka untuk syarat tersebut. Lihat [penerimaan pasca-merge](penerimaan-teknis-tobakost.md) dan [handoff deployment](persiapan-deployment-58.md).

## Bukti yang tersedia dan temuan pada develop

- Bukti ETL dan kontrol akses lokal dari #139 serta komentar #42 sudah tersedia. Uji pada baseline `bd27f64` setelah #145 kembali mengonfirmasi warehouse 557 observasi accepted, API publik tanpa daftar unit, dan penolakan akses individual tanpa key. Holdout publik berasal dari 105 observasi dengan kelompok minimal 10 dan pembulatan Rp5.000. Akses admin menyediakan delapan kasus residual terbesar untuk keperluan internal.
- EDA luas–tarif memakai 12 kelompok agregat, dengan minimal 46 observasi pada snapshot ini. Histogram luas masih memiliki bin dengan **1 observasi**, dan histogram tarif memiliki bin nonkosong dengan **5 observasi**. Tinjau penggabungan atau penyembunyian bin kecil dan gabungan atribut sebelum publikasi.
- Filter harga pada `GET /api/summary` dapat menyisakan **1 observasi** dan masih mengembalikan statistik tarif persis. Terapkan perlakuan konsisten pada hasil kecil dan uji kombinasi filter atau selisih antarhasil yang dapat mengungkap satu baris. Statistik per kecamatan di storytelling mencakup **7 kelompok dengan kurang dari 10 observasi** dan kelompok terkecil berisi 5 observasi. Tinjau narasi, statistik, pemfilteran, serta artefak unduhan dengan aturan yang sama.
- Ekspor CSV di browser mengikuti baris yang diterima. Mode agregat default mengosongkan baris tersebut. Pengujian lokal dengan flag opt-in `true` mengembalikan **557 baris tersamarkan** dari endpoint kohort. Karena itu, tetapkan flag false secara eksplisit pada deployment dan uji API langsung serta tombol ekspor. Bukti ekspor lama berasal dari fixture sintetis.
- Warehouse, staging, data mentah, dan split masih terlacak di repository yang publik pada saat audit. Uji #144 sebelumnya menunjukkan bahwa warehouse dan split dapat dikaitkan ke seluruh 105 anggota holdout. Kontrol HTTP hanya berlaku pada aplikasi. Koordinasikan penanganan dataset yang sudah dapat diakses dengan pemilik repo.
- [Laporan akhir](laporan-akhir-proyek.md) menyebut sumber primer Google Form, 594 respons, dan periode 24 Oktober–1 Desember 2026. Repo menyediakan data dan log teknis. Bukti persetujuan responden atau izin untuk penerbitan, akses dosen, dan ekspor kolom belum terlampir pada bukti yang diperiksa. Verifikasi deployment #58 belum dilakukan untuk keputusan ini.

## Handoff

- **Samuel (#58 dan #42).** Siapkan bukti akses, verifikasi versi artefak, dan jalankan smoke test deployment. Terima manifest, hash dan metrik rilis #112 dari Esthefany melalui jalur privat.
- **Bukti dashboard.** Mode publik Kos Finder menampilkan katalog listing yang disetujui. Daftar unit survei dan ekspor penelitian tetap dibatasi. Bukti yang sudah ada mencatat kontribusi QA dan visualisasi tim.
- **Esthefany (#115).** Bukti penyerahan paket produksi telah diterima. Jalankan UAT setelah Samuel menyerahkan URL yang lolos smoke test.
- **Samuel (#42).** Tautkan bukti izin yang benar-benar tersedia, catat pihak serta kolom yang boleh diakses, dan koordinasikan akses repo serta data dengan pemilik sebelum rilis.

## Pembatasan server yang disiapkan setelah PR #146

- `GET /api/summary` menyediakan satu ringkasan publik tetap untuk kohort survei keseluruhan. Mean dan median dipublikasikan setelah pembulatan Rp25.000. Tarif minimum dan maksimum dikosongkan. Setiap kueri filter publik menerima respons pembatasan yang sama tanpa menjalankan kueri data, sehingga dua hasil filter yang saling tumpang tindih tidak dapat dikurangkan melalui endpoint ini. Permintaan admin dengan key valid tetap dapat memakai filter rinci.
- EDA publik menggabungkan bin histogram bersebelahan agar tidak ada bin terbit di bawah 10 observasi. Ringkasan kategori dan kecamatan menyembunyikan kelompok kecil beserta kelompok pembanding bila selisih terhadap total masih mengisolasi kurang dari 10 observasi. Ringkasan luas–tarif yang sudah ada mempertahankan sekurang-kurangnya 20 observasi per kelompok. EDA admin mempertahankan detail.
- Payload storytelling publik menyajikan statistik tetap dari kohort accepted, dengan angka kelompok yang dibulatkan dan kelompok kecil disembunyikan. Narasi riset lengkap berada di jalur admin sampai Esthefany memverifikasi bukti dan cakupan narasi publik. Laporan jarak publik menggunakan statistik yang dibutuhkan grafik dan melepas nilai minimum, maksimum, serta potongan kelompok kecil. Salinan report internal tetap dapat diperiksa dengan key.
- `/api/data`, `/api/issue44/data` dan `/api/warehouse` hanya menyediakan baris untuk pemanggil berotorisasi. Mengaktifkan flag lama saja tidak membuka akses HTTP. Karena CSV browser dibentuk dari baris itu, baik ekspor browser maupun permintaan HTTP langsung mengikuti batas yang sama. Respons JSON memakai `Cache-Control: no-store` agar cache bersama tidak menyimpan hasil berotorisasi.
- Aturan ini membatasi pengungkapan melalui aplikasi dan permintaan filter. Pemeriksaan akses file GitHub, perbandingan snapshot lintas waktu, dan izin dataset tetap diperlukan sebelum rilis.

### Bukti pengujian lokal

Suite Python lulus 119 tes dan suite JavaScript lulus 48 tes pada salinan baseline `bd27f64` dengan patch ini. Smoke test HTTP mengonfirmasi bahwa dua kueri filter publik yang tumpang tindih mendapat respons pembatasan yang identik, sedangkan filter admin tetap mengembalikan statistik. API publik mengembalikan nol baris per unit walaupun flag opt-in diaktifkan saat pengujian. Tab 9 tetap memakai 105 holdout. Histogram tarif dan luas yang terbit memiliki sedikitnya 13 dan 17 observasi pada snapshot ini. Laporan jarak admin mempertahankan kelompok satu observasi untuk audit internal. Hasil ini merupakan bukti lokal untuk disandingkan dengan smoke test deployment #58.

### Inventaris akses repository

Pada `origin/develop` `bd27f64`, GitHub masih menyimpan CSV sumber di `data/raw/`, CSV tahap pembersihan `data/staging/survey_clean_v1.csv`, warehouse aktif `data/tobakost_survey_warehouse.db` beserta salinan di `data/backups/`, dan daftar ID `data/split_ids.csv` serta `data/split_ids_ablation.csv`. Notebooks dan artefak laporan yang menyertakan keluaran analisis juga perlu diperiksa sebelum dibagikan. Pisahkan data riset, salinan cadangan dan keluaran per kasus ke penyimpanan privat. Akses collaborator untuk anggota dan dosen mengikuti izin yang disepakati. Keputusan visibility dan penanganan file pada riwayat tetap berada pada pemilik.

## Checklist deployment (#58)

- [ ] Catat bukti izin, pihak berwenang, daftar kolom ekspor, dan keputusan akses GitHub bersama Samuel.
- [ ] Pin commit deployment dan manifest #112. Catat `release_id`, hash bundle, hash split, nama model dan versi paket. Verifikasi health, 557 observasi warehouse pada snapshot yang disepakati, serta smoke test prediksi dan simulator.
- [ ] Tetapkan `TOBAKOST_ALLOW_PUBLIC_ROW_DATA=false` dan simpan key admin di environment server. Uji respons tanpa key, key keliru, dan key valid untuk data internal, residual, serta endpoint tulis/ETL pada lingkungan yang sesuai.
- [ ] Uji `/api/data`, `/api/issue44/data`, `/api/warehouse`, `/api/summary`, `/api/storytelling`, Tab 9, EDA, filter dan ekspor di URL deployment. Catat bukti bahwa baris dan file riset tidak dapat diunduh dari jalur publik. Uji kelompok kecil, kombinasi filter, pagar histogram, dan selisih antarringkasan.
- [ ] Verifikasi bersama Novsiana bahwa Kos Finder dan tombol ekspor menjelaskan pembatasan dalam mode publik. Simpan bukti penerimaan yang tidak memuat identitas atau kredensial.

Penerimaan teknis lokal sudah selesai. Bukti izin publikasi dan cakupan ekspor tetap terbuka. Verifikasi akses live dilakukan bersama smoke #58.
