# Draf Bab I dan Bab II

**Judul penelitian:** Analisis Faktor Penentu Tarif Hunian dan Prediksi Harga Sewa Kos
Menggunakan Algoritma Machine Learning Berdasarkan Spesifikasi Fasilitas dan
Aksesibilitas Lokasi.

## Catatan untuk tim — hapus sebelum naskah final

Draf ini memakai format bab dan sitasi penulis–tahun sementara karena dokumen Google Docs
yang ditautkan berisi template artikel jurnal, sedangkan format akhir jurnal belum
ditetapkan. Saya tidak dapat menyunting Google Docs secara langsung karena akses yang
tersedia hanya baca; berkas ini disiapkan agar dapat ditinjau dan dipindahkan ke dokumen
bersama setelah disetujui.

Angka data sementara mengikuti laporan EDA terbaru: 594 baris data mentah, 557 baris
diterima untuk analisis, dan 523 baris siap pemodelan. Beberapa laporan model lama masih
mencatat 509 baris siap pemodelan; angka dan metrik final harus diselaraskan sebelum
pengumpulan naskah.

---

# BAB I PENDAHULUAN

## 1.1 Latar Belakang

Hunian kos merupakan salah satu pilihan tempat tinggal bagi mahasiswa, pelajar, pekerja,
dan keluarga yang membutuhkan tempat tinggal di luar rumah asal. Di Kabupaten Toba,
kebutuhan tersebut tersebar di berbagai kecamatan dengan karakteristik lingkungan dan
akses menuju pusat aktivitas yang berbeda. Setiap unit kos juga menawarkan kombinasi
spesifikasi yang beragam, seperti luas kamar, posisi lantai, kamar mandi dalam atau luar,
ketersediaan pendingin udara, jaringan internet, perabot, keamanan, serta fasilitas
bersama. Perbedaan karakteristik tersebut membuat tarif sewa antarunit tidak selalu dapat
dibandingkan hanya berdasarkan lokasi atau satu fasilitas tertentu.

Informasi harga yang dapat dibandingkan berdasarkan karakteristik unit dapat membantu
calon penyewa memahami variasi tarif dan membantu pemilik kos memperoleh gambaran
berbasis data ketika menetapkan harga. Penelitian terdahulu menunjukkan bahwa fasilitas
dan karakteristik hunian dapat digunakan sebagai variabel dalam analisis maupun prediksi
harga. Fahlepi dan Widjaja (2019), misalnya, membangun model regresi linear berganda
dengan mempertimbangkan ukuran kamar dan sejumlah fasilitas. Penelitian di Bengkayang
juga menggunakan ukuran kamar, fasilitas, lokasi, dan kondisi bangunan sebagai prediktor
harga sewa (Dealmus & Cahyaningtyas, 2026). Temuan-temuan tersebut mendukung perlunya
menganalisis karakteristik hunian secara bersama-sama, bukan hanya membandingkan tarif
secara terpisah.

Selain atribut fisik, aksesibilitas lokasi dapat menjadi bagian dari paket karakteristik
yang berkaitan dengan nilai hunian. Penelitian mengenai harga sewa kos di Jakarta
menemukan bahwa fitur fasilitas kamar, seperti AC dan kamar mandi dalam, memiliki
kontribusi penting dalam model prediksi yang dibandingkan dengan lokasi (Syawaludin &
Antonius Bagas Sunu W.A., 2025). Di sisi lain, penelitian di Yogyakarta menemukan bahwa
lingkungan berhubungan signifikan dengan harga sewa, sedangkan keamanan dan aturan kos
tidak menunjukkan pengaruh signifikan pada sampel penelitian tersebut (Nazaha et al.,
2024). Perbedaan hasil itu menunjukkan bahwa hubungan antara harga, fasilitas, dan
lingkungan perlu diuji pada konteks wilayah dan data yang diteliti, bukan diasumsikan
berlaku sama di semua daerah.

Pendekatan *Hedonic Pricing* memandang nilai suatu barang atau hunian sebagai fungsi dari
kumpulan atribut yang dimilikinya. Dalam konteks hunian, atribut fisik dan lokasi dapat
dianalisis bersama untuk memahami variasi harga. Yazdani (2021) membandingkan pendekatan
hedonik dengan sejumlah metode *machine learning* dan *deep learning* untuk prediksi
harga properti. Penelitian tersebut menjadi landasan konseptual bahwa model linear dan
model non-linear dapat dibandingkan pada data harga hunian, tetapi hasil dari satu pasar
tidak dapat langsung dianggap mewakili pasar kos di Kabupaten Toba.

Data survei kos Kabupaten Toba yang menjadi dasar penelitian ini berisi 594 baris data
mentah. Setelah proses pemeriksaan dan pembersihan, 557 unit diterima untuk analisis
deskriptif dan 523 unit memenuhi kriteria *model-ready* pada dokumentasi data terbaru.
Variabel yang tersedia mencakup harga sewa, luas kamar, fasilitas, karakteristik unit,
wilayah, serta jarak menuju sejumlah tujuan dan fasilitas. Harga sewa tahunan
dinormalisasi menjadi ekuivalen harga bulanan agar dapat dibandingkan dengan harga sewa
bulanan.

Eksplorasi awal terhadap 557 unit yang diterima menunjukkan median harga sewa ekuivalen
bulanan sebesar Rp675.000, dengan kuartil pertama Rp550.000 dan kuartil ketiga
Rp800.000. Perbedaan median juga terlihat pada beberapa fasilitas: unit dengan AC
memiliki median Rp1.204.167, sedangkan unit tanpa AC Rp650.000; unit dengan Wi-Fi
memiliki median Rp725.000, sedangkan unit tanpa Wi-Fi Rp525.000; dan unit dengan kamar
mandi dalam memiliki median Rp700.000, sedangkan kamar mandi luar Rp500.000. Angka-angka
tersebut merupakan perbandingan deskriptif, belum mengendalikan perbedaan luas, wilayah,
atau fasilitas lain. Karena itu, angka tersebut tidak dapat ditafsirkan sebagai bukti
bahwa fasilitas tertentu secara kausal menaikkan tarif.

Eksplorasi awal atas jarak menuju berbagai tujuan juga menunjukkan hubungan yang
bervariasi dan umumnya lemah dengan harga. Sebagai contoh, korelasi Spearman harga dengan
jarak ke kampus, sekolah, atau tempat kerja tercatat sebesar −0,0421, sedangkan korelasi
dengan jarak ke jalan raya sebesar −0,2476. Hasil ini memperkuat kebutuhan untuk
menganalisis aksesibilitas bersama karakteristik unit dan wilayah. Analisis multivariat
dapat membantu mengukur hubungan statistik setiap kelompok prediktor dengan harga ketika
variabel lain dalam model turut diperhitungkan.

Sejumlah penelitian menggunakan regresi linear berganda untuk memprediksi harga sewa
kos, sementara penelitian lain membandingkan regresi dengan model berbasis pohon atau
*ensemble*. Studi di Batam membandingkan Linear Regression dan Random Forest (Jerry et
al., 2023), sedangkan studi di Jimbaran menggunakan Decision Tree Regression untuk
memprediksi harga kos berdasarkan karakteristik kamar dan fasilitas (Paradipta et al.,
2026). Penelitian di Jatiwaringin juga menerapkan Multiple Linear Regression dengan
fitur polinomial untuk menangkap pola hubungan tertentu antara prediktor dan harga
(Utomo et al., 2026). Perbedaan lokasi, cakupan data, variabel, dan prosedur evaluasi
membuat kinerja model dari penelitian terdahulu tidak dapat langsung dipindahkan ke
data Kabupaten Toba.

Berdasarkan kondisi tersebut, penelitian ini menganalisis hubungan antara tarif sewa
kos, spesifikasi fasilitas, dan aksesibilitas lokasi di Kabupaten Toba serta
membandingkan kemampuan beberapa model regresi dalam memprediksi tarif. Linear
Regression dan Ridge Regression digunakan sebagai pembanding linear, sedangkan Random
Forest dan Gradient Boosting menjadi kandidat model non-linear sesuai rancangan
pemodelan proyek. Analisis hubungan statistik dan evaluasi prediksi dibedakan secara
tegas: hasil model dapat menunjukkan asosiasi atau kemampuan prediksi, tetapi tidak
secara otomatis membuktikan hubungan sebab-akibat.

## 1.2 Identifikasi Masalah

Berdasarkan latar belakang tersebut, masalah penelitian diidentifikasi sebagai berikut.

1. Tarif sewa unit kos di Kabupaten Toba bervariasi bersama perbedaan luas, fasilitas,
   wilayah, dan aksesibilitas.
2. Perbandingan deskriptif satu variabel pada satu waktu belum menunjukkan hubungan
   fasilitas atau aksesibilitas dengan harga setelah karakteristik lain
   diperhitungkan.
3. Hubungan jarak menuju fasilitas dan pusat aktivitas dengan harga dapat berbeda
   menurut tujuan yang diukur, sehingga perlu dianalisis menggunakan data lokal.
4. Belum diketahui dari evaluasi pada kohort data yang sama apakah model linear atau
   model non-linear memberikan kesalahan prediksi harga yang lebih rendah untuk data
   kos Kabupaten Toba.
5. Hasil penelitian dari wilayah lain belum tentu dapat digeneralisasi ke Kabupaten
   Toba karena karakteristik pasar dan distribusi fasilitasnya berbeda.

## 1.3 Batasan Masalah

1. Penelitian berfokus pada unit kos yang tercatat dalam survei kos Kabupaten Toba.
   Kesimpulan dibatasi pada cakupan dan kualitas data survei, bukan dianggap mewakili
   seluruh pasar kos tanpa pengujian keterwakilan.
2. Variabel target pemodelan adalah `harga_bulanan_norm`, yaitu harga sewa ekuivalen
   bulanan dalam rupiah. Harga tahunan dinormalisasi menjadi nilai ekuivalen per bulan.
3. Prediktor utama mencakup luas dan posisi kamar, indikator fasilitas kamar dan
   fasilitas bersama, karakteristik wilayah, serta jarak menuju tujuan atau fasilitas
   yang tersedia dalam dataset. Variabel kontrol akhir mengikuti seleksi fitur dan
   rancangan evaluasi yang ditetapkan pada Bab III.
4. Kohort data terbaru yang didokumentasikan terdiri atas 557 unit yang diterima untuk
   analisis dan 523 unit *model-ready*. Jumlah akhir untuk pemodelan perlu
   diselaraskan dengan artefak eksperimen model sebelum hasil final dilaporkan.
5. Model yang dibandingkan dalam rancangan proyek adalah Linear Regression, Ridge
   Regression, Random Forest Regressor, dan Gradient Boosting Regressor. Daftar,
   konfigurasi, dan hasil final harus mengikuti satu versi eksperimen yang dapat
   direproduksi.
6. Analisis faktor ditafsirkan sebagai hubungan statistik atau kontribusi prediktif
   dalam model. Penelitian ini tidak menyatakan sebab-akibat kecuali didukung oleh
   rancangan penelitian yang sesuai.

## 1.4 Rumusan Masalah

1. Bagaimana karakteristik tarif sewa kos dan distribusinya pada data survei kos
   Kabupaten Toba?
2. Bagaimana hubungan spesifikasi fasilitas dan karakteristik unit dengan tarif sewa
   bulanan setelah variabel lain dalam model diperhitungkan?
3. Bagaimana hubungan aksesibilitas lokasi yang diukur melalui jarak menuju berbagai
   tujuan dengan tarif sewa bulanan?
4. Bagaimana perbandingan kinerja Linear Regression, Ridge Regression, Random Forest,
   dan Gradient Boosting dalam memprediksi harga sewa kos berdasarkan fasilitas dan
   aksesibilitas lokasi?
5. Model manakah yang menghasilkan kesalahan prediksi terendah pada data uji, dan
   bagaimana hasil tersebut dapat ditafsirkan dalam batasan data penelitian?

## 1.5 Tujuan Penelitian

1. Mendeskripsikan karakteristik dan distribusi harga sewa kos pada data survei
   Kabupaten Toba.
2. Menganalisis hubungan statistik antara spesifikasi fasilitas, karakteristik unit,
   aksesibilitas lokasi, dan tarif sewa bulanan.
3. Membandingkan kinerja model Linear Regression, Ridge Regression, Random Forest, dan
   Gradient Boosting dengan skema evaluasi yang sama.
4. Menentukan model dengan kesalahan prediksi terendah berdasarkan metrik evaluasi yang
   ditetapkan, serta menjelaskan batasan penerapannya.

## 1.6 Manfaat Penelitian

### 1.6.1 Manfaat akademis

Penelitian ini menambah bukti empiris mengenai hubungan karakteristik fasilitas dan
aksesibilitas lokasi dengan tarif sewa kos pada konteks Kabupaten Toba. Penelitian ini
juga menyediakan perbandingan model regresi linear dan non-linear pada satu kohort data
dan skema evaluasi yang konsisten.

### 1.6.2 Manfaat praktis

1. **Bagi calon penyewa**, hasil penelitian dapat menjadi informasi pembanding untuk
   memahami variasi tarif berdasarkan karakteristik unit dan lokasi, bukan sebagai
   jaminan bahwa suatu tarif pasti murah atau mahal.
2. **Bagi pemilik kos**, hasil analisis dapat menjadi bahan pertimbangan awal ketika
   mengevaluasi hubungan fasilitas, karakteristik kamar, dan tarif.
3. **Bagi pemangku kepentingan lokal**, ringkasan hasil dapat membantu memahami
   distribusi tarif dan aksesibilitas berdasarkan data survei yang tersedia.
4. **Bagi peneliti selanjutnya**, dokumentasi variabel dan evaluasi model dapat menjadi
   dasar untuk memperluas cakupan data, menguji keterwakilan sampel, dan melakukan
   validasi pada periode berbeda.

## 1.7 Sistematika Penulisan

- **Bab I Pendahuluan** menjelaskan latar belakang, identifikasi masalah, batasan,
  rumusan masalah, tujuan, manfaat, dan sistematika penulisan.
- **Bab II Tinjauan Pustaka** membahas teori harga hunian, pendekatan *Hedonic
  Pricing*, fasilitas dan aksesibilitas, regresi dan *machine learning*, penelitian
  terdahulu, serta kerangka pemikiran dan hipotesis.
- **Bab III Metodologi Penelitian** menjelaskan sumber dan pengolahan data, definisi
  variabel, pemilihan fitur, pembagian data, pelatihan model, dan metrik evaluasi.
- **Bab IV Hasil dan Pembahasan** menyajikan hasil analisis dan evaluasi model serta
  membahasnya dalam konteks penelitian terdahulu.
- **Bab V Kesimpulan dan Saran** merangkum jawaban atas rumusan masalah, keterbatasan,
  dan rekomendasi penelitian lanjutan.

# BAB II TINJAUAN PUSTAKA

## 2.1 Landasan Teori

### 2.1.1 Harga sewa kos

Harga sewa kos adalah nilai pembayaran yang dikenakan kepada penyewa untuk memperoleh
hak menggunakan unit hunian selama periode tertentu. Nilai yang dicatat dalam penelitian
ini dinyatakan sebagai ekuivalen bulanan agar tarif bulanan dan tahunan dapat dibandingkan
pada satuan yang sama. Normalisasi tersebut tidak menghilangkan perbedaan karakteristik
kontrak; karena itu, periode sewa dapat tetap dipertimbangkan sebagai variabel kontrol
jika sesuai dengan rancangan analisis.

Penetapan tarif dapat berkaitan dengan karakteristik kamar, fasilitas, kondisi
lingkungan, wilayah, serta akses ke tujuan aktivitas. Penelitian di Yogyakarta menguji
keamanan, lingkungan, dan aturan kos terhadap harga sewa dan melaporkan hasil yang
berbeda di antara faktor-faktor tersebut (Nazaha et al., 2024). Penelitian tentang
keadilan ekonomi dalam penetapan harga kos di Kubang Putiah juga menunjukkan bahwa
persepsi kewajaran harga dapat berkaitan dengan kesesuaian tarif dan fasilitas yang
diterima (Bulanov et al., 2026). Kedua penelitian tersebut memberi konteks bahwa harga
sewa bukan hanya angka, tetapi juga dipahami dalam kaitannya dengan karakteristik unit
dan pengalaman penyewa.

### 2.1.2 Pendekatan Hedonic Pricing

Pendekatan *Hedonic Pricing* menjelaskan harga suatu barang melalui atribut-atribut yang
membentuk barang tersebut. Untuk hunian, atribut dapat mencakup karakteristik fisik,
fasilitas, dan lokasi. Secara konseptual, harga unit ke-\(i\) dapat ditulis sebagai:

\[
P_i = f(X_i, L_i, C_i) + \varepsilon_i
\]

dengan \(P_i\) sebagai harga sewa, \(X_i\) sebagai karakteristik fisik dan fasilitas,
\(L_i\) sebagai atribut lokasi atau aksesibilitas, \(C_i\) sebagai variabel kontrol,
dan \(\varepsilon_i\) sebagai faktor lain yang tidak tercakup dalam model.

Yazdani (2021) membandingkan model hedonic dengan beberapa pendekatan *machine
learning* dan *deep learning* untuk penilaian harga properti di Boulder, Colorado.
Perbandingan tersebut menunjukkan bahwa pemilihan pendekatan dapat memengaruhi hasil
prediksi pada data yang dianalisis. Namun, temuan dari pasar perumahan tersebut tidak
langsung menjadi bukti kinerja untuk pasar kos di Kabupaten Toba. Dalam penelitian ini,
pendekatan hedonic digunakan sebagai dasar untuk memandang fasilitas dan lokasi sebagai
atribut yang dianalisis bersama, bukan sebagai klaim bahwa setiap atribut memiliki efek
kausal.

### 2.1.3 Spesifikasi fasilitas dan karakteristik unit

Spesifikasi fasilitas dalam penelitian ini mencakup indikator yang tersedia pada
dataset, antara lain AC, Wi-Fi, kamar mandi dalam, kelengkapan kamar, keamanan, parkir,
dapur, dan utilitas. Karakteristik unit juga mencakup luas kamar dan posisi lantai.
Variabel tersebut dapat diwakili sebagai indikator biner, kategori, atau nilai numerik
sesuai bentuk data dan kebutuhan model.

Penelitian kos di Jakarta menggunakan beberapa model *ensemble* dan melaporkan bahwa
sejumlah fasilitas kamar memiliki kontribusi penting terhadap prediksi tarif
(Syawaludin & Antonius Bagas Sunu W.A., 2025). Fahlepi dan Widjaja (2019) memasukkan
ukuran kamar dan fasilitas seperti AC, internet, kamar mandi dalam, dapur, serta
water heater ke dalam model regresi linear berganda. Hasil dari studi-studi tersebut
mendukung pemilihan fasilitas sebagai kelompok prediktor, tetapi besaran dan arah
hubungannya tetap perlu diestimasi kembali pada data Kabupaten Toba.

### 2.1.4 Aksesibilitas lokasi

Aksesibilitas lokasi dalam penelitian ini dioperasionalkan melalui jarak menuju
tujuan atau fasilitas yang tercatat dalam survei, seperti kampus/sekolah/tempat kerja,
pasar atau minimarket, layanan kesehatan, tempat ibadah, laundry, pusat kota, dan jalan
raya. Jarak numerik dan klasifikasi kedekatan memberikan dua bentuk representasi
aksesibilitas; keduanya tidak boleh dimasukkan bersamaan tanpa mempertimbangkan
redundansi dan rancangan fitur.

Hubungan jarak dengan tarif dapat berbeda antarjenis tujuan. Jarak yang lebih pendek
tidak selalu identik dengan harga yang lebih tinggi karena tarif juga berkaitan dengan
fasilitas, luas, kondisi unit, dan konsentrasi kos pada wilayah tertentu. Karena itu,
penelitian ini menganalisis aksesibilitas bersama atribut lain dan menafsirkan hasil
sebagai hubungan pada data, bukan sebagai hubungan sebab-akibat.

### 2.1.5 Regresi linear berganda

Regresi linear berganda memodelkan hubungan antara satu variabel target dan beberapa
prediktor. Bentuk umum model dalam penelitian ini adalah:

\[
Y_i = \beta_0 + \sum_{j=1}^{p}\beta_jX_{ij} + \varepsilon_i
\]

dengan \(Y_i\) sebagai harga sewa ekuivalen bulanan, \(X_{ij}\) sebagai nilai prediktor
ke-\(j\) untuk unit ke-\(i\), \(\beta_0\) sebagai konstanta, \(\beta_j\) sebagai
koefisien, dan \(\varepsilon_i\) sebagai galat. Koefisien menggambarkan hubungan
kondisional dalam spesifikasi model; koefisien tidak otomatis menunjukkan pengaruh
kausal.

Regresi linear berganda banyak digunakan sebagai model pembanding karena hubungan
prediktor dengan target dapat diringkas melalui koefisien. Studi Fahlepi dan Widjaja
(2019), Dealmus dan Cahyaningtyas (2026), serta Samhadi et al. (t.t.) menerapkan
regresi linear berganda pada prediksi harga kos. Kinerja model tetap bergantung pada
kualitas data, representasi variabel, asumsi model, dan pemisahan data evaluasi.

Ridge Regression merupakan perluasan regresi linear yang menambahkan penalti
regularisasi \(L_2\) pada koefisien. Regularisasi dapat membantu mengendalikan koefisien
ketika prediktor saling berkorelasi, tetapi parameter penalti perlu ditentukan melalui
prosedur validasi yang hanya menggunakan data pelatihan.

### 2.1.6 Model *machine learning* berbasis pohon

Random Forest membentuk banyak pohon keputusan pada sampel dan subset fitur yang
berbeda, lalu menggabungkan prediksi pohon-pohon tersebut. Gradient Boosting membangun
model secara bertahap dengan menambahkan model berikutnya untuk memperbaiki kesalahan
model sebelumnya. Keduanya dapat memodelkan pola non-linear dan interaksi yang tidak
secara langsung dinyatakan oleh model linear.

Penelitian di Batam membandingkan Linear Regression dan Random Forest pada prediksi
harga kos, sementara penelitian lain menerapkan Decision Tree Regression dan berbagai
model *ensemble* pada harga kos atau sewa properti (Jerry et al., 2023; Paradipta et
al., 2026; Syawaludin & Antonius Bagas Sunu W.A., 2025). Hasil studi terdahulu
menunjukkan bahwa model-model tersebut telah digunakan pada masalah sejenis, tetapi
tidak menetapkan model mana yang akan terbaik pada dataset penelitian ini. Penentuan
model dilakukan melalui evaluasi pada data uji yang sama.

### 2.1.7 Metrik evaluasi regresi

Penelitian menggunakan metrik evaluasi untuk membandingkan nilai aktual \(y_i\) dengan
nilai prediksi \(\hat{y}_i\). Metrik yang direncanakan dalam proyek meliputi:

- **Mean Absolute Error (MAE)**, rata-rata nilai absolut selisih prediksi dan aktual.
  Nilai MAE dinyatakan dalam Rupiah sehingga mudah dibaca sebagai besar kesalahan
  absolut rata-rata.
- **Root Mean Squared Error (RMSE)**, akar dari rata-rata kuadrat kesalahan. Metrik ini
  memberi penalti lebih besar pada kesalahan yang besar.
- **Mean Absolute Percentage Error (MAPE)**, rata-rata persentase kesalahan absolut.
  Interpretasinya perlu berhati-hati dan hanya layak digunakan ketika nilai aktual
  tidak nol.
- **Koefisien determinasi (\(R^2\))**, ringkasan proporsi variasi target yang dapat
  dijelaskan model pada data evaluasi. Nilai ini tidak menggantikan pemeriksaan besar
  kesalahan dalam satuan Rupiah.

Pemilihan model utama sebaiknya menggunakan MAE pada data uji sesuai rancangan proyek,
sedangkan RMSE, MAPE, dan \(R^2\) dilaporkan sebagai informasi pelengkap. Seluruh model
harus dinilai dengan pembagian data yang sama agar perbandingannya adil.

## 2.2 Penelitian Terdahulu

| Peneliti dan tahun | Fokus dan metode | Temuan yang relevan | Hubungan dengan penelitian ini |
|---|---|---|---|
| Fahlepi dan Widjaja (2019) | Regresi linear berganda untuk prediksi tarif kamar kos dengan fitur ukuran dan fasilitas | Studi menggunakan sejumlah fasilitas kamar dan melaporkan korelasi model sekitar 0,70 pada datasetnya | Mendukung regresi linear sebagai pembanding dan pemilihan fasilitas sebagai prediktor |
| Wisnuadhi dan Setiawan (2021) | XGBoost untuk mengidentifikasi fitur harga sewa Airbnb di Berlin | Tipe kamar dan kebijakan sewa termasuk fitur penting pada dataset tersebut | Bukti pendukung tidak langsung; jenis properti dan pasar berbeda dari kos Toba |
| Yazdani (2021) | Perbandingan Hedonic Pricing dengan ANN, Random Forest, dan kNN untuk harga properti | Membandingkan penjelasan dan prediksi harga pada pasar perumahan Boulder | Menjadi dasar konseptual untuk membandingkan model linear dan non-linear, dengan batas generalisasi |
| Jerry et al. (2023) | Linear Regression dan Random Forest untuk harga kos di Batam | Random Forest dan regresi linear menghasilkan kinerja berbeda pada data Batam | Menunjukkan perlunya membandingkan model pada data lokal dan evaluasi yang konsisten |
| Nazaha et al. (2024) | Keamanan, lingkungan, aturan, dan harga sewa kos di Yogyakarta | Lingkungan dilaporkan signifikan, sedangkan keamanan dan aturan tidak signifikan pada sampel studi | Menunjukkan hubungan faktor lingkungan tidak selalu sama untuk setiap variabel atau wilayah |
| Syawaludin dan Antonius Bagas Sunu W.A. (2025) | Perbandingan XGBoost, CatBoost, Random Forest, dan LightGBM untuk harga kos Jakarta | XGBoost memperoleh \(R^2\) 0,6333 pada studi tersebut; sejumlah fasilitas kamar penting dalam prediksi | Mendukung evaluasi beberapa model *ensemble* dan analisis kontribusi fitur |
| Dealmus dan Cahyaningtyas (2026) | Multiple Linear Regression untuk prediksi harga kos di Bengkayang | Menggunakan ukuran, fasilitas, lokasi, dan kondisi bangunan; melaporkan MAE Rp46.610,82 dan MAPE 7,76% | Sangat dekat dengan variabel dan tujuan penelitian, tetapi data wilayahnya berbeda |
| Samhadi, Basuki, dan Sugiono (t.t.) | Multiple Linear Regression untuk prediksi harga kos di Kota Malang | Menerapkan regresi linear berganda pada data harga kos; tahun terbit belum terkonfirmasi pada metadata yang diperiksa | Menambah contoh penerapan MLR pada konteks kos; hasilnya perlu dibaca dengan memperhatikan perbedaan data |
| Utomo et al. (2026) | Multiple Linear Regression dengan fitur polinomial untuk harga kos sekitar Universitas BSI Jatiwaringin | Studi melaporkan \(R^2\) 0,724 dan MAE Rp116.969 pada pengujian yang dilaporkan | Menunjukkan regresi linear dapat diperluas untuk menangkap pola non-linear tertentu |
| Paradipta, Prihatini, dan Puspita (2026) | Decision Tree Regression untuk harga kos Jimbaran | Artikel METHOMIKA melaporkan \(R^2\) uji 0,8326, MAE Rp225.438, dan RMSE Rp303.080 | Relevan pada pemodelan kos; perbedaan wilayah dan data membatasi perbandingan langsung |
| Bulanov et al. (2026) | Persepsi keadilan ekonomi pada penetapan harga sewa kos di Kubang Putiah | Menelaah kesesuaian harga dengan fasilitas dan persepsi penyewa | Memberi konteks tentang aspek kewajaran harga, bukan model prediksi harga |
| Ramadhan (t.t.) | Analisis harga, fasilitas, dan lokasi terhadap keputusan sewa kos karyawan PT Ungaran Sari Garment Pringapus | Naskah tugas akhir yang membahas keputusan sewa kos; metadata tahun tidak tercantum pada sampul PDF | Menjadi konteks lokal mengenai faktor yang dipertimbangkan dalam keputusan menyewa, bukan penelitian prediksi harga |

Secara umum, penelitian terdahulu menunjukkan penggunaan atribut fasilitas, ukuran
hunian, lokasi, dan algoritma regresi maupun *machine learning* untuk memahami atau
memprediksi harga sewa. Perbedaan lokasi, sumber data, jumlah observasi, fitur, dan
prosedur pengujian membuat angka performa dari penelitian tersebut tidak dapat
dibandingkan langsung. Penelitian ini berfokus pada pengujian ulang hubungan dan
kinerja model pada data survei Kabupaten Toba dengan definisi target dan pembagian data
yang konsisten.

## 2.3 Kerangka Pemikiran

Penelitian berangkat dari variasi tarif sewa antarunit kos. Variasi tersebut dianalisis
berdasarkan tiga kelompok informasi: (1) karakteristik fisik unit, seperti luas dan
posisi kamar; (2) spesifikasi fasilitas, seperti AC, Wi-Fi, kamar mandi, keamanan, dan
fasilitas lain yang tersedia; serta (3) aksesibilitas lokasi, yang direpresentasikan
oleh jarak menuju tujuan dan fasilitas. Wilayah dan periode sewa dapat digunakan
sebagai variabel kontrol sesuai rancangan fitur.

Kelompok prediktor tersebut digunakan dalam dua jalur analisis. Pertama, model regresi
linear dan koefisiennya digunakan untuk menganalisis hubungan kondisional antara
prediktor dan harga. Kedua, model linear dan non-linear dibandingkan untuk menilai
kemampuan prediksi pada data yang tidak digunakan saat pelatihan. Hasil kedua jalur
ditafsirkan sesuai tujuannya: koefisien menggambarkan hubungan dalam model, sementara
metrik data uji menggambarkan kesalahan prediksi.

**Skema konseptual:**

`Karakteristik unit + fasilitas + aksesibilitas lokasi + variabel kontrol`
→ `analisis hubungan statistik dan pemodelan regresi`
→ `interpretasi faktor yang berasosiasi dan evaluasi prediksi harga sewa bulanan`

## 2.4 Hipotesis Penelitian

Hipotesis berikut merupakan hipotesis kerja dan perlu disesuaikan dengan spesifikasi
model serta variabel yang benar-benar digunakan pada Bab III.

- **H1:** Spesifikasi fasilitas dan karakteristik fisik unit secara bersama-sama
  berhubungan dengan harga sewa ekuivalen bulanan pada data kos Kabupaten Toba setelah
  variabel kontrol dalam model diperhitungkan.
- **H2:** Ukuran aksesibilitas lokasi yang tersedia dalam dataset berhubungan dengan
  harga sewa ekuivalen bulanan setelah karakteristik unit dan fasilitas
  diperhitungkan.
- **H3:** Kinerja prediksi model non-linear berbeda dari model linear pada data uji;
  arah dan besarnya perbedaan ditentukan berdasarkan hasil evaluasi, bukan diasumsikan
  sejak awal.

## Daftar Pustaka yang Digunakan dalam Draf

Daftar berikut menggunakan gaya penulis–tahun sementara. Sesuaikan formatnya dengan
pedoman jurnal setelah jurnal target dipastikan.

1. Bulanov, A., Saro, A., Salwa, L., Fitriani, Y., Arkana, F., Putra, G. B., & Ramadan,
   P. (2026). *Persepsi Mahasiswa UIN Sjech M. Djamil Djambek Bukittinggi terhadap
   Keadilan Ekonomi dalam Praktik Penetapan Harga Sewa Kos di Kawasan Kubang Putiah*.
   EDU RESEARCH. https://iicls.org/index.php/jer/article/view/2650
2. Dealmus, & Cahyaningtyas, C. (2026). Penerapan Metode Multiple Linear Regression
   pada Sistem Prediksi Harga Sewa Kost Berbasis Web di Bengkayang. *Jurnal Komputer
   Teknologi Informasi Sistem Komputer (JUKTISI), 5*(2), 1829–1840.
   https://doi.org/10.62712/juktisi.v5i2.1476
3. Fahlepi, M. R., & Widjaja, A. (2019). Penerapan Metode Multiple Linear Regression
   Untuk Prediksi Harga Sewa Kamar Kost. *Jurnal STRATEGI, 1*(2), 615–629.
   https://www.strategi.it.maranatha.edu/index.php/strategi/article/view/140
4. Jerry, Yefta Christian, & Herman. (2023). Rental Price Prediction of Boarding
   Houses in Batam City Using Linear Regression and Random Forest Algorithms. *Journal
   of Applied Informatics and Computing, 7*(2), 263–270.
   https://doi.org/10.30871/jaic.v7i2.6732
5. Nazaha, F. A., Amalia, V., Putri, D. R., & Violita, V. (2024). Pengaruh Faktor
   Keamanan, Lingkungan, dan Aturan terhadap Harga Sewa Kos di Yogyakarta.
   *Jurnal Ekonomi Manajemen dan Sosial, 7*(1), 76–85.
   https://ojs.ejournalunigoro.com/index.php/JEMeS/article/download/779/591/
6. Paradipta, I. P. K., Prihatini, P. M., & Puspita, N. N. H. (2026). Pengembangan
   Model Prediksi Harga Kos di Wilayah Jimbaran Menggunakan Metode Decision Tree
   Regression. *METHOMIKA: Jurnal Manajemen Informatika & Komputerisasi Akuntansi,
   10*(2), 597–606. https://doi.org/10.46880/jmika.Vol10No2.pp597-606
7. Ramadhan, R. F. (t.t.). *Analisis Pengaruh Harga, Fasilitas, dan Lokasi terhadap
   Keputusan Sewa Kos Karyawan PT Ungaran Sari Garment Pringapus* [Naskah tugas akhir,
   Universitas Darul Ulum Islamic Centre Sudirman GUPPI]. PDF lokal:
   [PDF lokal](../referensi/n.d._Ramadhan_analisis-harga-fasilitas-lokasi-sewa-kos.pdf).
8. Samhadi, R. M., Basuki, B. M., & Sugiono. (t.t.). Implementasi Metode Multiple
   Linear Regression pada Machine Learning untuk Prediksi Harga Kost di Kota Malang.
   Laman jurnal JTE, Universitas Islam Malang.
   https://jim.unisma.ac.id/index.php/jte/article/view/17208
9. Syawaludin, & Antonius Bagas Sunu W. A. (2025). Perbandingan Model Ensemble
   Learning dalam Memprediksi Harga Sewa Indekos di Jakarta. *Jurnal Informatika dan
   Teknik Elektro Terapan, 13*(3S1). https://doi.org/10.23960/jitet.v13i3S1.7737
10. Utomo, D., Fauzi, A., & Sanjaya, A. (2026). Implementation of Machine Learning using
   the Multiple Linear Regression Method for Boarding House (Kost) Rental Price
   Prediction Around Universitas BSI Jatiwaringin Campus. *Journal of Artificial
   Intelligence and Engineering Applications, 6*(1), 440–445.
   https://doi.org/10.59934/jaiea.v6i1.2720
11. Wisnuadhi, B., & Setiawan, I. (2021). Rekomendasi Fitur yang Mempengaruhi Harga
   Sewa Menggunakan Pendekatan Machine Learning. *Jurnal Teknologi Informasi dan Ilmu
   Komputer*. https://doi.org/10.25126/jtiik.2021843305
12. Yazdani, M. (2021). *Machine Learning, Deep Learning, and Hedonic Methods for Real
    Estate Price Prediction*. arXiv:2110.07151. https://arxiv.org/abs/2110.07151

**Catatan sumber:** PDF *Prediksi Harga Kos di Wilayah Jimbaran Menggunakan Algoritma
Decision Tree Regression Berbasis Web* pada Jurnal Media Computer Science ditandai
“DITARIK” pada laman penerbit, sehingga tidak digunakan sebagai dasar klaim dalam draf
ini.
