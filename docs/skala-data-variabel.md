# Skala Data dan Fitur Kandidat MLR

Dokumen ini mencatat klasifikasi skala, pengodean, dan kategori referensi untuk
kandidat MLR Issue #16. Nilai kategori dan hitungan berikut diverifikasi dari
`data/tobakost_survey_warehouse.db` setelah fakta dan dimensi digabungkan.

## Snapshot data yang diverifikasi

| Tahap | Jumlah |
|---|---:|
| Data survei mentah | 594 baris |
| Staging hasil normalisasi | 569 baris |
| Warehouse (`fact_sewa_kos`; `accepted_for_analysis = 1`) | 557 baris |
| `model_ready = 1` | 523 baris |
| Train / test (`random_state=42`, rasio 80/20) | 418 / 105 baris |

Fitur kandidat memakai 9 kolom numerik/ordinal, 17 indikator biner, 5 variabel
kategorikal, dan satu kontrol biner. One-hot menghasilkan 51 kolom fitur pada
warehouse saat ini. Jumlah ini dapat berubah jika kategori baru ditambahkan.

## Rasio dan numerik langsung

Semua jarak di bawah adalah variabel skala rasio. Unitnya mengikuti nama kolom;
kolom kilometer dan meter **tidak** dikonversi satu sama lain oleh feature
builder.

| Fitur | Skala | Perlakuan | Satuan |
|---|---|---|---|
| `luas_kamar_m2` | Rasio | Numerik langsung | meter persegi (m²) |
| `jarak_ke_kampus_kantor_sekolah_terdekat_km` | Rasio | Numerik langsung | kilometer (km) |
| `jarak_ke_pasar_km` | Rasio | Numerik langsung | kilometer (km) |
| `jarak_krusial_km` | Rasio | Numerik langsung | kilometer (km), fasilitas kesehatan |
| `jarak_laundry_m` | Rasio | Numerik langsung | meter (m) |
| `jarak_ibadah_m` | Rasio | Numerik langsung | meter (m) |
| `jarak_pusat_kota_m` | Rasio | Numerik langsung | meter (m) |
| `jarak_ke_jalan_raya_m` | Rasio | Numerik langsung | meter (m) |

## Ordinal

| Fitur | Nilai aktual / urutan | Pengodean dan pertimbangan |
|---|---|---|
| `jumlah_lantai` | Angka 1–4 | Dipakai sebagai angka ordinal yang sudah disiapkan ETL. Koefisien MLR mengasumsikan perubahan per satu tingkat lantai bersifat linear. |
| `kapasitas_kamar` | `1 orang` < `2 orang` < `3 orang atau lebih` | One-hot. Kategori terakhir terbuka, jadi jarak antarlevel tidak dianggap sama. |
| `area_tempat_makan` | Jauh < Cukup dekat < Sangat dekat | One-hot agar model tidak mengasumsikan jarak antarlevel yang sama. |

Kolom `klasifikasi_jarak_*` juga ordinal, tetapi tidak menjadi fitur kandidat;
jarak mentah dipakai agar informasi angka dan satuannya tidak hilang.

## Nominal

### Indikator biner

Semua indikator berikut berskala nominal biner dan dipertahankan sebagai 0/1,
bukan di-one-hot lagi.

| Fitur | Arti nilai 1 |
|---|---|
| `is_ac` | Kategori AC adalah `ac`. |
| `km_dalam` | Tipe kamar mandi adalah `dalam`. |
| `is_wifi` | Kategori Wi-Fi adalah `wifi`. |
| `parkir_mobil` | `lahan_parkir` memuat mobil (`Mobil & Motor`). |
| `dapur_pribadi` | Dapur berkategori `pribadi`. |
| `dapur_bersama` | Dapur berkategori `bersama`. |
| `keamanan_penjaga` | Nilai keamanan memuat `penjaga`, termasuk `Penjaga/Satpam` dan `Penjaga & CCTV`. |
| `keamanan_cctv` | Nilai keamanan memuat `CCTV`, termasuk `CCTV` dan `Penjaga & CCTV`. |
| `bebas_24jam` | Aturan masuk memuat `Bebas 24 Jam`. |
| `listrik_termasuk` | Skema listrik memuat `termasuk sewa`. |
| `ada_lemari` | Kamar memiliki lemari. |
| `ada_kasur` | Kamar memiliki kasur. |
| `ada_tv` | Kamar memiliki televisi. |
| `ada_meja_belajar` | Kamar memiliki meja belajar. |
| `kloset_duduk` | Kamar mandi memiliki kloset duduk. |
| `ada_shower` | Kamar mandi memiliki shower. |
| `ada_water_heater` | Kamar mandi memiliki water heater. |
| `is_tahunan` | Periode kontrak adalah `tahunan`; dipakai sebagai kontrol kontrak. |

### Kategorikal nominal dan One-Hot

Kategori di bawah adalah nilai yang ditemukan pada 557 baris warehouse. Nilai
frekuensi ditampilkan untuk membantu memilih referensi, bukan sebagai bobot
model.

| Fitur | Nilai aktual (jumlah baris) |
|---|---|
| `kecamatan` | Balige (221), Laguboti (143), Porsea (33), Ajibata (28), Borbor (25), Silaen (18), Habinsaran (16), Siantar Narumonda (11), Lumban Julu (10), Sigumpar (9), Parmaksian (9), Tampahan (9), Nassau (7), Uluan (7), Bonatua Lunasi (6), Pintu Pohan Meranti (5) |
| `kategori_penghuni` | Campur (258), Putri (154), Putra (145) |
| `sumber_air_utama` | Air PDAM (194), Air Sumur Bor (186), Air Sumur Gali (97), Air Gunung (80) |

Untuk variabel nominal tersebut, encoding menggunakan satu dummy per kategori
non-referensi. Referensi ditentukan eksplisit dalam `REFERENCE_BASELINES`:

| Fitur | Referensi | Alasan pemilihan |
|---|---|---|
| `kecamatan` | `Balige` | Kategori dengan frekuensi tertinggi (221); menjadi titik banding yang stabil untuk kecamatan lain. |
| `kategori_penghuni` | `Putra` | Dipertahankan sebagai kategori acuan yang mudah ditafsirkan dan konsisten dengan spesifikasi terdahulu; bukan kategori terbanyak. |
| `sumber_air_utama` | `Air PDAM` | Kategori dengan frekuensi tertinggi (194) dan acuan yang jelas untuk membandingkan sumber air lain. |

Kapasitas dan area makan juga di-one-hot, walaupun berskala ordinal, supaya
MLR tidak memaksakan efek linear atau jarak yang sama antarlevel:

| Fitur | Nilai aktual (jumlah baris) | Referensi | Alasan pemilihan |
|---|---|---|---|
| `kapasitas_kamar` | `1 orang` (247), `2 orang` (196), `3 orang atau lebih` (114) | `1 orang` | Kapasitas terkecil dan paling sering muncul; perbandingan kapasitas lebih besar mudah diinterpretasikan. |
| `area_tempat_makan` | `Ya, sangat dekat (bisa ditempuh dengan jalan kaki)` (384), `Cukup dekat (perlu kendaraan sebentar)` (133), `Jauh (harus menggunakan kendaraan)` (40) | `Jauh (harus menggunakan kendaraan)` | Kategori dengan akses terjauh; koefisien kategori lain dibaca sebagai perbedaan terhadap kondisi akses paling jauh. |

## Aturan encoding dan kategori yang tidak dikenal

- Baseline dihilangkan secara eksplisit, setara dengan `drop_first`, sehingga
  baseline direpresentasikan oleh semua dummy bernilai nol.
- Saat prediksi, berikan `columns` dari matriks training kepada
  `build_features`. Batch tidak harus memuat kategori baseline; urutan dan jumlah
  kolom akan diselaraskan ke skema tersebut.
- Jika skema `columns` diberikan, kategori yang tidak ada dalam skema training
  ditolak dengan `ValueError`, bukan diam-diam dianggap baseline.
- Tanpa `columns`, fungsi membentuk dummy dari kategori yang terlihat pada batch;
  hasilnya belum merupakan skema stabil untuk prediksi lintas-batch.

## Kolom yang dikecualikan

- Target/kebocoran: `harga_sewa`, `harga_bulanan_norm`, kolom `pred_*`,
  `selisih_*`, `abs_error`, dan `status_kewajaran`.
- Metadata/status: `rejection_reason`, `accepted_for_analysis`, `model_ready`,
  `id_kost`, `kode_unit_kos`, `nama_kost`, dan `source_url`.
- Lokasi/tahun identifikasi: `latitude`, `longitude`, dan `tahun_mulai_sewa`.
- Turunan redundan: `skor_kelengkapan_fasilitas` dan
  `indeks_aksesibilitas_lokasi`.
