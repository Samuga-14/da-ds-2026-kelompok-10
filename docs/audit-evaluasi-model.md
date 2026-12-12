# Audit split dan preprocessing evaluasi model

## Kohort dan pembagian

Kohort historis memakai 523 observasi model-ready dari 557 observasi accepted. Grup properti dibentuk dari nama kos, kecamatan, dan desa/kelurahan setelah normalisasi huruf dan spasi. Nama generik yang sama di wilayah yang sama dikelompokkan bersama secara konservatif.

| Protokol | Observasi | Latih | Uji | Grup latih/uji | Ukuran fold validasi |
| --- | ---: | ---: | ---: | --- | --- |
| Historis, dengan filter IQR survei | 523 | 418 | 105 | 236 / 59 | 84, 84, 84, 83, 83 |
| Aturan tetap, tanpa filter IQR survei | 544 | 435 | 109 | 239 / 59 | 87, 87, 87, 87, 87 |

Pembagian historis lama mempunyai 45 grup yang muncul di kedua partisi. Pada split baru hasil pemeriksaan adalah 0 ID dan 0 grup yang beririsan antara latih dan uji, serta 0 grup yang melintasi fold validasi. Lima fold dikelompokkan hanya pada partisi latih.

## Verifikasi kandidat identitas properti untuk #132

Pemeriksaan menggunakan CSV canonical 594 respons, workbook ekspor survei 594 respons,
dan dua ekspor formulir tambahan berisi 333 dan 68 respons. Workbook memuat himpunan
nama, kecamatan, dan desa/kelurahan yang sama. Waktu respons dari kedua ekspor tambahan
juga sudah tercakup pada sumber canonical. Kolom tautan Google Maps pada ekspor 68
respons tidak terisi. Sumber yang diperiksa tidak menyediakan pengenal properti tetap
untuk membedakan unit dengan nama dan lokasi administratif yang sama. Koordinat
warehouse berasal dari penempatan sintetis di sekitar kecamatan sehingga tidak dipakai
sebagai bukti identitas fisik.

Pada kohort 523, 114 dari 295 grup memuat lebih dari satu observasi. Terdapat 13 nama
ternormalisasi yang berulang pada kombinasi lokasi administratif yang berbeda. Aturan
konservatif mempertahankan nama ternormalisasi yang sama pada kecamatan dan
desa/kelurahan yang sama sebagai satu grup. Nama yang sama pada lokasi administratif
berbeda tetap terpisah. Grup dapat mencakup beberapa properti berbeda dengan nama
generik, atau memisahkan properti yang dicatat dengan nama dan lokasi berbeda.

Reproduksi pada `6f027fe` cocok dengan seluruh ID, grup, partisi, dan fold pada
`data/split_ids_ablation.csv`. Nol irisan grup berlaku pada kunci tersebut. Eksperimen
[#133](../reports/experiments/issue-133/README.md) memakai pembagian ini; konfirmasi
atas batas verifikasi identitas dan aturan konservatif dicatat melalui review #132/#133.
Jika bukti lapangan kemudian mengubah grup, perbarui split dan ulangi evaluasi terkait.

## Pemakaian

Jalankan perintah dari akar repositori untuk mereproduksi daftar split historis.

```powershell
python -m models.grouped_evaluation data/split_ids_ablation.csv
```

Untuk mengevaluasi sensitivitas terhadap aturan pencilan, buat CSV terpisah dengan menambahkan `--include-price-outliers`. Protokol ini memakai baris accepted dengan harga yang masih berlaku dan tanpa duplikasi logis. Ia menambahkan 21 observasi yang dikeluarkan oleh filter IQR historis. Batas IQR historis berasal dari seluruh survei. Karena itu, skor kohort 523 hanya berlaku untuk sampel yang sudah tersaring. Laporkan metrik kedua kohort sesuai pembagian masing-masing.

Berikut alur yang digunakan oleh #112 dan #133 untuk fitur produksi 21 kolom.

```python
from models.grouped_evaluation import build_fold_features, build_grouped_split, load_evaluation_rows

rows = load_evaluation_rows()
rows = rows.merge(build_grouped_split(rows), on="id_kost", validate="one_to_one")
train = rows.loc[rows["bagian"].eq("train")]

for fold in range(1, 6):
    fit = train.loc[train["fold_cv"].ne(fold)]
    validation = train.loc[train["fold_cv"].eq(fold)]
    X_fit, X_validation = build_fold_features(fit, validation)
    y_fit = fit["harga_bulanan_norm"]
    y_validation = validation["harga_bulanan_norm"]
    # Fit dan ukur tiap kandidat pada fold yang sama.
```

Pilih model dan konfigurasi berdasarkan MAE validasi. Untuk evaluasi akhir, panggil `build_fold_features` dengan seluruh bagian latih dan bagian uji. Gunakan daftar fitur tetap dan hitung ulang fitur turunan pada setiap pemanggilan. Tahan partisi uji dari perbandingan skenario ablation dan pencarian parameter.

## Temuan preprocessing

- Keempat jarak yang dipakai model produksi dibaca lagi sebelum imputasi global ETL. Pada kohort historis terdapat satu jarak kampus/sekolah/tempat kerja yang kosong. Per fold, nilai kosong diisi dengan median kecamatan pada bagian latih dan cadangan median latih keseluruhan. Indeks aksesibilitas dihitung kembali dari jarak hasil imputasi.
- Matriks fitur produksi hanya mengambil kolom yang ditetapkan di `models/features.py`. Harga target dipakai sebagai label. ID dan grup properti hanya dipakai untuk pembagian.
- Eksperimen MLR 40 kolom juga memakai kategori penyewa. Ada tiga status penyewa yang tidak tercatat pada kohort historis. `load_evaluation_rows` menyediakan `status_penyewa_observed` sebagai sumber awal bagi eksperimen tersebut. Untuk evaluasi MLR, pelajari pengisian status dan skema kategori pada setiap fold latih sebelum membentuk dummy.
- Split ini memisahkan properti di dalam satu periode survei. Evaluasi kecamatan baru dan ablation dibahas pada #133. Metrik rilis dihitung kembali pada #112 setelah protokol dipilih.
