# QA dashboard TobaKost (#117)

Baseline develop c5857cf memuat PR #147 dan #148. Audit lokal memakai snapshot Git, warehouse dan manifest yang sudah tervalidasi. Model produksi dan split #132 dipakai kembali untuk Tab 9. Rubrik ada pada Deskripsi Proyek DA DS, §4.2 halaman 4 dan matriks A4. Tracking Progress Proyek DA DS halaman 6 memisahkan tahap QA, deployment, dan freeze.

Chrome headless menjalankan dashboard aktual melalui server HTTP lokal. Aset Plotly, Tailwind, dan Leaflet yang sama dengan halaman aplikasi disajikan dari salinan lokal untuk menghindari ketergantungan jaringan saat audit. Tile peta luar diganti dengan tile transparan pada browser pengujian. Batas BIG, warna dan popup berasal dari aplikasi. Mode admin memakai otorisasi sintetis khusus server lokal, dan pengambilan screenshot dibatasi ke mode publik.

## Ringkasan hasil

- Baseline merender 11 visualisasi publik dan peta geometri netral. Setelah perbaikan, mode publik merender **14 visualisasi**. Hitungan mencakup setiap kontainer Plotly dengan data dan peta Leaflet yang berwarna menurut metrik. Panel small multiples dihitung satu visual, sehingga panel kosong, tabel dan kartu KPI tidak menambah jumlah.
- Lima jenis advanced tampak di mode publik: **box plot** tarif, **treemap** cakupan observasi, **choropleth** tarif kecamatan, **heatmap** cakupan kelas jarak, dan **small multiples** tarif kelas jarak. Heatmap menjawab sebaran ukuran sampel, sedangkan small multiples membandingkan median tarif dan IQR dengan skala yang sama.
- Mode admin merender **32 visualisasi**. Heatmap, box plot, dan choropleth tersedia juga pada mode admin. Admin memakai batang berkelompok pada ringkasan jarak. Deret waktu admin berisi garis dan titik tanpa anotasi, sehingga tidak dihitung sebagai deret waktu beranotasi dalam rubrik.

| Mode browser | Lebar CSS (px) | Grafik dengan data | Tab dengan overflow halaman | Tab dengan elemen melewati tepi | Error runtime/konsol normal |
| --- | ---: | ---: | ---: | ---: | ---: |
| public-desktop | 1440 | 14 | 0 | 0 | 0 |
| admin-desktop | 1440 | 32 | 0 | 0 | 0 |
| public-mobile | 390 | 14 | 0 | 0 | 0 |
| admin-mobile | 390 | 32 | 0 | 0 | 0 |

Pengujian integrasi awal pada c5857cf lulus 120 tes Python dan 48 JavaScript. Setelah perubahan #117, seluruh 120 tes Python dan 50 JavaScript lulus. Dua regresi baru memeriksa filter publik yang tetap, kelompok kecil, treemap, dan panel dengan skala harga yang sama.

## Matriks render per tab

Kolom mode mencatat grafik berisi data yang tampil di Chrome. Tanda **—** menandai grafik yang tidak dirender dengan data pada mode itu. Bukti utama tersedia di bagian tangkapan layar.

| Tab | Grafik dan fungsi | Publik | Admin | Sumber |
| --- | --- | --- | --- | --- |
| 1 | Median per status penyewa | — | batang | Record accepted pada mode admin, setelah filter |
| 1 | Rata-rata per status penyewa | — | batang | Record accepted pada mode admin, setelah filter |
| 1 | Median kategori penghuni per kecamatan | — | batang | Record accepted pada mode admin, setelah filter |
| 1 | Rata-rata kategori penghuni per kecamatan | — | batang | Record accepted pada mode admin, setelah filter |
| 1 | Sebaran observasi terpublikasi | treemap | — | Agregat kecamatan pada EDA publik |
| 1 | Tarif per kecamatan | — | batang | Record accepted pada mode admin, setelah filter |
| 1 | Proporsi fasilitas utama | — | batang | Record accepted pada mode admin, setelah filter |
| 2 | Distribusi tarif per kecamatan | — | box plot | Record accepted pada mode admin, setelah filter |
| 2 | Distribusi luas kamar | — | batang | Record accepted pada mode admin, setelah filter |
| 2 | Tarif menurut tahun mulai sewa | — | scatter/garis | Record accepted pada mode admin, setelah filter |
| 2 | Tarif menurut periode sewa | — | batang | Record accepted pada mode admin, setelah filter |
| 2 | Tipe tarif | — | batang | Record accepted pada mode admin, setelah filter |
| 3 | Histogram tarif | batang | batang | Agregat EDA publik / kohort filter admin |
| 3 | Tarif menurut kategori penghuni | batang | batang | Agregat EDA publik / kohort filter admin |
| 3 | Luas dan tarif | scatter/garis | scatter/garis | Agregat EDA publik / kohort filter admin |
| 3 | Perbandingan tarif fasilitas | batang | batang | Agregat EDA publik / kohort filter admin |
| 3 | Distribusi dan IQR tarif | box plot | box plot | Agregat EDA publik / kohort filter admin |
| 3 | Skor fasilitas dan tarif | — | scatter/garis | Record accepted pada mode admin, setelah filter |
| 3 | Audit kualitas ETL | batang | batang | Ringkasan kualitas ETL |
| 3 | Kategori furnitur | — | batang | Record accepted pada mode admin, setelah filter |
| 3 | Tarif dan sumber air | — | heatmap | Record accepted pada mode admin, setelah filter |
| 3 | Tarif dan keamanan | — | batang | Record accepted pada mode admin, setelah filter |
| 3 | Listrik, parkir dan tarif | — | batang | Record accepted pada mode admin, setelah filter |
| 4 | Cakupan kelas jarak / matriks korelasi | heatmap | heatmap | Cakupan snapshot #30 / pasangan numerik admin |
| 4 | Jarak kampus dan tarif | — | scatter/garis | Record accepted pada mode admin, setelah filter |
| 4 | Korelasi jarak dinamis | — | batang | Record accepted pada mode admin, setelah filter |
| 4 | Korelasi snapshot jarak | batang | batang | Snapshot laporan jarak #30 |
| 4 | Median tarif per kelas jarak dan fasilitas | small multiples | batang | Snapshot laporan jarak #30 |
| 4 | Peta poligon BIG dan ringkasan kecamatan | choropleth | choropleth | GeoJSON BIG, median terbit pada publik, record filter pada admin |
| 8 | Delta simulasi fasilitas | — | waterfall | Respons simulator untuk unit yang dipilih |
| 9 | Aktual vs prediksi holdout | scatter/garis | scatter/garis | Agregat holdout 105 dari artefak #112 |
| 9 | Residual holdout | scatter/garis | scatter/garis | Agregat holdout 105 dari artefak #112 |
| 9 | Kepentingan fitur Random Forest | batang | batang | Random Forest dari bundle aktif |

## Fungsi, interaksi, dan temuan tersisa

| Tab atau skenario | Publik agregat | Admin berizin | Bukti atau batasan |
| --- | --- | --- | --- |
| 1 · KPI pembanding | Empat kartu menampilkan 557 observasi, 557 unit, 9 kecamatan terpublikasi, dan median kabupaten Rp675.000. Pembanding masing-masing 523 siap model, 505 observasi pada kecamatan terpublikasi, 16 kecamatan administratif, dan median antarkecamatan terpublikasi Rp600.000. | Empat pembanding berbasis kohort survei keseluruhan muncul dari record terotorisasi. | [Tangkapan KPI](qa-dashboard-117/publik-desktop-tab1.png). Median antarkecamatan adalah median dari median yang diterbitkan, tanpa pembobotan. |
| 1 + 4 · Global filter dan cross-filter | Klik kotak treemap mengubah pemilih kecamatan dan menyorot poligon di peta. Memilih kecamatan melalui dropdown memakai cakupan yang sama. Semua panggilan summary publik tetap tanpa filter query. | Klik batang tarif mengubah filter kecamatan dan jumlah baris menjadi 28 pada skenario uji. Request summary admin terfilter teramati. | Grafik publik yang memakai cakupan tetap tetap dapat dibaca ketika sorotan kecamatan berubah. Filter gabungan publik tetap tidak tersedia. |
| 4 · Drill-down dan tooltip | Klik poligon membuka popup agregat kecamatan. Kecamatan yang memiliki agregat dapat disorot atau diperbesar. Tooltip Plotly di Tab 3 muncul lewat pointer. | Popup peta, tooltip Plotly, dan filter kecamatan berfungsi. | Rincian publik terbatas pada kabupaten ke kecamatan. Drill-down ke desa atau unit tidak tersedia. Tooltip dan hierarki ini memberi interaksi dasar, sementara kriteria drill-down penuh masih terbuka. |
| 2 · Distribusi dan tren | Grafik periode, tipe tarif, tahun, luas dan box kecamatan membutuhkan baris. Gunakan distribusi tarif dan box plot agregat pada Tab 3. | Lima grafik tampil sesudah otorisasi. | Jangan menghitung kelima grafik ini untuk capaian visual publik. |
| 3 · EDA dan empty state | Enam grafik memakai histogram, kategori, pasangan luas–tarif berkelompok, fasilitas, IQR, dan kualitas. | Sebelas grafik tampil dengan diagnostik lebih rinci. | Lima grafik rinci kategori furnitur, fasilitas, air, keamanan, dan listrik/parkir menampilkan empty state publik. |
| 4 · Aksesibilitas | Heatmap memakai jumlah observasi per sel dari snapshot publik. Sel yang disembunyikan server tidak diisi. Bubble jarak dan korelasi dinamis memerlukan record. | Heatmap korelasi, bubble jarak dan korelasi dinamis tampil. | Peta punya 16 poligon BIG. Sembilan memiliki median terbit. Tile luar kota audit bersifat transparan. |
| 5 · Kos Finder | Daftar unit kosong dengan pesan akses terbatas. | Tabel menampilkan 13 baris pada anggaran awal saat diuji. | Tidak ada fallback ke snapshot unit pada mode publik. |
| 6 · Rekomendasi | Panduan statis tampil. Statistik per unit menampilkan empty state, tanpa angka 0 atau tak hingga. | Tujuh baris statistik deskriptif tampil. | Narasi keputusan terintegrasi masih menunggu #45. |
| 7 · Prediksi | Kalkulator mengirim input dan menampilkan hasil tarif pada browser. | Kalkulator juga berfungsi. | Model berasal dari bundle yang sudah tersedia. Tidak dihitung sebagai grafik. |
| 8 · Evaluasi dan simulator | Pilihan unit kosong karena akses baris dibatasi. Tampilan awal belum merupakan bukti simulasi publik. | Waterfall hasil simulator muncul saat unit diterima dari API. | Opsi simulasi publik berbasis input dan keselarasan kategori menunggu #39 serta penerimaan #22. |
| 9 · Evaluasi | Aktual vs prediksi, residual, importance dan tabel metrik tampil. | Grafik evaluasi tetap berbasis holdout agregat. | Tab 9 memakai 105 holdout, terpisah dari filter dashboard. [Bukti mobile](qa-dashboard-117/publik-mobile-tab9.png). |
| 10 · Warehouse/ETL | Lima kartu skema tampil. Baris, ekspor riset, dan panel tulis dibatasi. | Panel admin muncul. Uji hanya membaca pratinjau. | Pada uji mobile awal, tombol ekspor melewati sisi kartu. Toolbar sekarang dapat turun ke baris berikut. Tabel lebar tetap bergulir di wadah sendiri. |
| Loading dan kegagalan API | Loading terlihat. Simulasi HTTP 503 memunculkan peringatan dan KPI kosong. Snapshot unit lama tidak dipakai. | Alur normal admin diuji tanpa error console. | Console menampilkan 503 dari simulasi yang disengaja. [Tangkapan kegagalan](qa-dashboard-117/api-gagal-mobile.png). |

## Bukti publik

- [KPI pembanding publik](qa-dashboard-117/publik-desktop-tab1.png)
- [Treemap publik](qa-dashboard-117/treemap-publik.png)
- [Choropleth BIG publik](qa-dashboard-117/peta-big-publik.png)
- [Heatmap cakupan kelas jarak](qa-dashboard-117/heatmap-jarak-publik.png)
- [Small multiples median per kelas jarak](qa-dashboard-117/panel-jarak-publik.png)
- [Tab 9 mobile](qa-dashboard-117/publik-mobile-tab9.png)
- [Toolbar warehouse mobile](qa-dashboard-117/publik-mobile-tab10.png)
- [Keadaan API gagal, mobile](qa-dashboard-117/api-gagal-mobile.png)

## Penerimaan berikutnya

- Samuel menerima #117 dan menyiapkan #60. #60 menunggu #116, #39, #45 dan QA integrasi akhir. Tahap ini belum menetapkan freeze.
- Untuk publik, lebih aman memperluas perbandingan wilayah dari partisi terbit yang sama. Tab berbasis detail dapat memakai histogram atau ringkasan tetap yang ditinjau dengan aturan #42. Verifikasi granularitas tambahan dan izin data sebelum menjanjikan filter kombinasi atau drill-down yang lebih dalam.
- Novsiana menangani #15/#26, Intan menangani #43/#47/#34/#20, dan Esthefany memegang #116 serta tugas ML sebelumnya. Samuel memegang penerimaan #22/#42. Epelina mengerjakan jurnal pada tahap berikutnya. #58 ditunda dengan PIC menunggu keputusan baru.
- PR #148 menyediakan handoff #29 ke #38. CSV prediksi per kasus tetap berada pada jalur internal yang diabaikan Git. PR #149 milik Esthefany menangani laporan dan residual lanjutan.
