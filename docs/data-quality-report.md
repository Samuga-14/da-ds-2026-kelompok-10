# Kualitas Data Survei Kos Toba

## Cakupan dan reproduksi

Analisis menggunakan `data/raw/data_fix.csv` (328 respons, 44 kolom). File raw tidak diubah.
Normalisasi memakai aturan pada `etl/normalize_survey.py` dan menghasilkan staging
`survey_clean_v1` (328 baris, 58 kolom). Notebook pelaksana adalah
`notebooks/01_profiling_survey.ipynb`.

Jalankan dari root repository:

```powershell
python reports/eda_survey_quality.py
```

Perintah tersebut membangun ulang staging/laporan kualitas dari raw, lalu menghasilkan lima
visualisasi di `reports/figures/survey-quality/`.

## Ringkasan temuan

| Pemeriksaan | Hasil |
|---|---:|
| Respons / kolom sumber | 328 / 44 |
| Kolom sumber yang memiliki nilai kosong | 13 |
| Kolom sumber yang kosong seluruhnya (termasuk whitespace) | 8 |
| Baris lolos validasi dasar | 312 |
| Baris `model_ready` | 260 |
| Exact duplicate | 0 |
| Baris terlibat duplikasi logis | 30 |
| Kandidat outlier harga IQR | 25 |
| Nilai lantai di luar rentang 1–3 | 1 |
| Jawaban AC yang tidak cocok dengan flag staging | 0 |
| Batas kandidat IQR harga bulanan | Rp125.000,50 – Rp1.258.332,50 |

Sebanyak 16 baris gagal validasi dasar: 15 memiliki harga/luas tidak valid dan 2 berstatus
kos tidak beroperasi; satu baris memiliki kedua alasan. Setelah itu, 52 baris dari subset
validasi dasar tidak masuk `model_ready`, yang mensyaratkan harga masih berlaku serta tidak
memiliki flag outlier IQR atau duplikasi logis. Flag dapat tumpang tindih dan tidak boleh
dijumlahkan sebagai jumlah baris unik.

## Visualisasi

### Kelengkapan sumber dan staging

![Kelengkapan data survei](../reports/figures/survey-quality/01_kelengkapan_data.png)

Delapan kolom sumber kosong pada seluruh respons dan lima kolom lain memiliki sebagian
nilai kosong.
Kolom kosong bisa merupakan pertanyaan opsional atau pertanyaan yang tidak diisi; tinjau
kuesioner sebelum menyimpulkan bahwa respons tidak valid. Setelah normalisasi, tahun mulai
menyewa kosong di semua baris karena informasinya tidak tersedia pada sumber. Kolom
`biaya_sewa_sudah_mencakup` kosong 6 baris, `ada_biaya_tambahan` 2 baris, dan tiga kolom
lainnya masing-masing 1 baris. Nilai kosong pada `rejection_reason` berarti tidak ada alasan
penolakan dan tidak dihitung sebagai missing.

### Dampak validasi dan flag audit

![Alur kualitas data](../reports/figures/survey-quality/02_alur_kualitas.png)

Sebanyak 312 baris lolos pemeriksaan dasar (harga bulanan Rp100.000–Rp20.000.000, luas
kamar lebih dari 0 sampai 100 m², kos aktif, dan bukan exact duplicate). `model_ready` adalah
subset konservatif 260 baris; ia bukan jumlah semua baris yang hanya lolos validasi dasar.

### Pemeriksaan harga terhadap luas

![Review harga dan luas kamar](../reports/figures/survey-quality/03_review_harga_luas.png)

Harga tahunan telah dinormalisasi menjadi setara bulanan. Garis IQR menandai kandidat yang
perlu diperiksa bersama periode sewa, lokasi, luas, dan fasilitas. Outlier statistik bukan
bukti kesalahan, sehingga tidak otomatis dihapus. Plot tidak menampilkan nama kos atau
identitas responden.

### Kewajaran jumlah lantai

![Review nilai jumlah lantai](../reports/figures/survey-quality/04_review_lantai.png)

Satu respons mencatat lantai 9 dan satu respons tidak memiliki nilai lantai. Nilai 9
perlu dikonfirmasi terhadap kondisi kos—bisa benar atau salah input. Pemeriksaan lantai
ini bersifat review domain dan belum menjadi aturan penolakan pada pipeline.

### Konsistensi parsing fasilitas AC

![Audit parsing fasilitas AC](../reports/figures/survey-quality/05_audit_parsing_ac.png)

Sumber berisi 25 jawaban “Ada” dan 303 “Tidak Ada”; seluruh flag kanonik cocok setelah
normalisasi. Audit ini mencegah jawaban “Tidak Ada” salah terbaca sebagai fasilitas tersedia.

## Keputusan penanganan

1. Pertahankan raw sebagai sumber immutable; semua normalisasi dan flag hanya di staging.
2. Jangan mengimputasi missing secara sembarang. Tahun mulai menyewa tidak tersedia pada
   ekspor ini dan perlu ditangani sebagai keterbatasan sumber.
3. Pertahankan duplikasi logis dan kandidat IQR sebagai flag untuk audit; tidak menghapusnya
   otomatis.
4. Gunakan `accepted_for_analysis` untuk EDA utama dan `model_ready` untuk baseline model.
5. Tinjau kembali kolom sumber yang 100% kosong terhadap desain/ekspor Google Form sebelum
   pemakaian survei berikutnya.
6. Konfirmasi nilai lantai 9 sebelum memakai baris tersebut dalam analisis/model; jangan
   menganggapnya salah tanpa verifikasi.
7. Normalisasi kategori biner harus mencocokkan jawaban positif secara eksplisit; substring
   seperti “Ada” tidak boleh mengklasifikasikan “Tidak Ada” sebagai positif.
