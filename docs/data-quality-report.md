# Kualitas Data Survei Kos Toba

> **Dokumen historis:** laporan ini menggunakan snapshot lama `data/raw/data_fix.csv`
> (328 respons / 44 kolom). Bukan laporan kualitas data aktif untuk Issue #17.
> Gunakan [`docs/laporan-kualitas-data.md`](./laporan-kualitas-data.md) dan
> `data/quality/survey_quality_v1.json` untuk sumber aktif `SurveyKosTobaNew.csv`.

## Cakupan dan reproduksi

Analisis menggunakan `data/raw/data_fix.csv` (328 respons, 44 kolom). File raw tidak diubah.
Normalisasi memakai aturan pada `etl/normalize_survey.py` dan menghasilkan staging
`survey_clean_v1` (307 baris, 109 kolom). Notebook pelaksana adalah
`notebooks/01_profiling_survey.ipynb`.

Jalankan dari root repository:

```powershell
python reports/eda_survey_quality.py
```

Perintah tersebut membangun ulang staging/laporan kualitas dari raw, lalu menghasilkan lima
grafik HTML interaktif di `reports/figures/survey-quality/`. Grafik memakai Plotly CDN sehingga
perlu koneksi internet saat dibuka.

## Ringkasan temuan

| Pemeriksaan | Hasil |
|---|---:|
| Respons / kolom sumber | 328 / 44 |
| Kolom sumber yang memiliki nilai kosong | 13 |
| Kolom sumber yang kosong seluruhnya (termasuk whitespace) | 8 |
| Baris lolos validasi dasar | 297 |
| Baris `model_ready` | 274 |
| Exact duplicate | 0 |
| Duplikasi logis yang dikeluarkan sebelum staging | 20 |
| Baris duplikasi logis tersisa di staging | 0 |
| Kandidat outlier harga IQR | 14 |
| Nilai lantai di luar rentang 1–3 / nilai kosong | 1 / 0 |
| Jawaban sumber AC (Ada / Tidak Ada) | 25 / 303 |
| Batas kandidat IQR harga bulanan | Rp100.000 – Rp1.300.000 |

Normalisasi awal mengeluarkan 1 respons non-kos dan 20 baris duplikasi logis, sehingga 307
baris masuk staging. Dari jumlah tersebut, 10 baris gagal validasi dasar: 9 memiliki
harga/luas tidak valid dan 2 berstatus kos tidak beroperasi; satu baris memiliki kedua alasan.
Setelah itu, 23 baris dari subset validasi dasar tidak masuk `model_ready`, yang mensyaratkan
harga masih berlaku serta tidak memiliki flag outlier IQR atau duplikasi logis. Flag dapat
tumpang tindih dan tidak boleh dijumlahkan sebagai jumlah baris unik.

## Visualisasi

### Kelengkapan sumber dan staging

[Buka visualisasi interaktif kelengkapan data](../reports/figures/survey-quality/01_kelengkapan_data.html)

Delapan kolom sumber kosong pada seluruh respons dan lima kolom lain memiliki sebagian
nilai kosong.
Kolom kosong bisa merupakan pertanyaan opsional atau pertanyaan yang tidak diisi; tinjau
kuesioner sebelum menyimpulkan bahwa respons tidak valid. Setelah normalisasi, tahun mulai
menyewa dan kolom kanonik lain tidak memiliki nilai kosong pada staging saat ini. Nilai kosong
pada `rejection_reason` berarti tidak ada alasan penolakan dan tidak dihitung sebagai missing.

### Dampak validasi dan flag audit

[Buka visualisasi interaktif alur kualitas data](../reports/figures/survey-quality/02_alur_kualitas.html)

Dari 328 respons sumber, 307 baris masuk staging setelah pembersihan awal, 297 lolos validasi
dasar (harga bulanan Rp150.000–Rp5.000.000, luas kamar 4–36 m², dan kos aktif), lalu 274
masuk subset `model_ready`. Baris yang tidak masuk subset model bukan otomatis data salah;
kriteria `model_ready` lebih ketat, termasuk harga masih berlaku dan bukan kandidat outlier
IQR.

### Pemeriksaan harga terhadap luas

[Buka visualisasi interaktif harga dan luas kamar](../reports/figures/survey-quality/03_review_harga_luas.html)

Harga tahunan telah dinormalisasi menjadi setara bulanan. Garis IQR menandai kandidat yang
perlu diperiksa bersama periode sewa, lokasi, luas, dan fasilitas. Outlier statistik bukan
bukti kesalahan, sehingga tidak otomatis dihapus. Plot tidak menampilkan nama kos atau
identitas responden.

### Kewajaran jumlah lantai

[Buka visualisasi interaktif nilai jumlah lantai](../reports/figures/survey-quality/04_review_lantai.html)

Satu respons mencatat lantai 9 dan tidak ada respons yang kehilangan nilai lantai. Nilai 9
perlu dikonfirmasi terhadap kondisi kos—bisa benar atau salah input. Pemeriksaan lantai
ini bersifat review domain dan belum menjadi aturan penolakan pada pipeline.

### Konsistensi parsing fasilitas AC

[Buka visualisasi interaktif audit parsing AC](../reports/figures/survey-quality/05_audit_parsing_ac.html)

Sumber berisi 25 jawaban “Ada” dan 303 “Tidak Ada”. Grafik membandingkan jumlah agregat
jawaban sumber dengan flag pada staging; sebagian jawaban tidak masuk staging saat validasi.
Audit ini mencegah jawaban “Tidak Ada” salah terbaca sebagai fasilitas tersedia.

## Keputusan penanganan

1. Pertahankan raw sebagai sumber immutable; semua normalisasi dan flag hanya di staging.
2. Jangan mengimputasi missing secara sembarang. Tahun mulai menyewa tidak tersedia pada
   ekspor ini dan perlu ditangani sebagai keterbatasan sumber.
3. Normalisasi saat ini mengeluarkan 20 baris duplikasi logis sebelum staging; kandidat IQR
   tetap ditandai untuk audit dan tidak dihapus otomatis.
4. Gunakan `accepted_for_analysis` untuk EDA utama dan `model_ready` untuk baseline model.
5. Tinjau kembali kolom sumber yang 100% kosong terhadap desain/ekspor Google Form sebelum
   pemakaian survei berikutnya.
6. Konfirmasi nilai lantai 9 sebelum memakai baris tersebut dalam analisis/model; jangan
   menganggapnya salah tanpa verifikasi.
7. Normalisasi kategori biner harus mencocokkan jawaban positif secara eksplisit; substring
   seperti “Ada” tidak boleh mengklasifikasikan “Tidak Ada” sebagai positif.
