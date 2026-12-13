# Handoff Render dan UAT (#58, #115)

Samuel menangani deployment #58. Esthefany menyerahkan paket model lewat jalur privat dan menangani UAT #115 setelah menerima URL beserta hasil smoke test dari Samuel. Deployment publik menunggu bukti izin, daftar pihak berwenang, pemeriksaan akses, dan approval rilis. Periksa akun Git yang dipakai layanan dan pastikan GitHub App Render hanya diberi akses ke repository privat yang diperlukan. [GitHub dan Render](https://render.com/docs/git-provider).

## Build dari paket privat

Pin commit yang disetujui setelah PR persiapan deployment direview. Esthefany menyerahkan ZIP privat rilis `grouped-523-503226fc5cc8`. Isinya harus datar.

| Berkas | Sumber |
| --- | --- |
| `model_manifest.json` | `models/registry/model_manifest.json` |
| `best_rf_model.pkl`, `metrics_summary.json`, `tuning_report.json`, `holdout_predictions.csv` | `models/artifacts/releases/grouped-523-503226fc5cc8/` |

Bandingkan hash bundle, holdout, metrik, tuning, raw, dan split terhadap [QA integrasi](qa-integrasi-end-to-end-119.md). Nama historis `best_rf_model.pkl` dipertahankan untuk kompatibilitas bundle. Manifest mengidentifikasi Gradient Boosting (Tuned) sebagai model aktif dengan 21 fitur. Warehouse dan sumber yang dipakai build tetap pada repository dan layanan privat sesuai izin. Build memeriksa snapshot 557 accepted dan 523 model-ready serta memakai publikasi manifest atomik yang sudah tersedia.

| Pengaturan Render | Nilai |
| --- | --- |
| `TOBAKOST_ALLOW_PUBLIC_ROW_DATA` | `false` |
| `TOBAKOST_RELEASE_ID` | `grouped-523-503226fc5cc8` |
| `TOBAKOST_RELEASE_MODEL_SHA256` | `503226fc5cc84c793c18bf5d9f39d2e3a9f8875b63b038c5bb64348ff5a7b0d4` |
| `TOBAKOST_RELEASE_URL` | URL HTTPS bertanda tangan untuk ZIP privat, dengan masa aktif yang mencakup build. Gunakan URL unduhan langsung. |
| `TOBAKOST_RELEASE_ZIP_SHA256` | SHA-256 dari ZIP yang diserahkan melalui kanal privat |
| `TOBAKOST_ADMIN_API_KEY` | Secret server untuk pihak berwenang |

Nilai sensitif diisi dari pengaturan Render. Hindari menyalin URL bertanda tangan, secret, ZIP, atau CSV holdout ke GitHub maupun bukti review. Gunakan `Get-FileHash <paket.zip> -Algorithm SHA256` untuk mencocokkan hash ZIP di Windows. `render.yaml` mematikan automatic deploy. Periksa pengaturannya juga pada dashboard jika memakai layanan lama. Terapkan Blueprint atau mulai deploy hanya setelah izin dan akses diterima. [Variabel lingkungan Render](https://render.com/docs/configure-environment-variables) · [Spesifikasi Blueprint](https://render.com/docs/blueprint-spec) · [Deploy Render](https://render.com/docs/deploys).

Untuk memeriksa build secara lokal dengan konfigurasi rilis dan hash yang sama, jalankan `python -m scripts.prepare_render_release --archive <paket.zip>`. Setelah server aktif, jalankan `python -m scripts.smoke_render http://127.0.0.1:8000` dengan key admin yang disiapkan di environment lokal. Ganti origin dengan URL HTTPS deployment setelah layanan diizinkan aktif. Gunakan build bersih dan secret untuk lingkungan yang diuji.

## Bukti penerimaan

- [ ] Dokumentasikan izin publikasi, cakupan ekspor, daftar pihak berwenang, serta akses GitHub dan Render.
- [ ] Verifikasi ZIP target dan catat SHA commit, rilis, hash, versi paket build, serta status health.
- [ ] Jalankan smoke publik/admin. Catat status endpoint dan bukti akses tanpa menyimpan respons individual. Uji Kos Finder, tombol ekspor, filter, dan Tab 9 melalui browser dalam mode publik.
- [ ] Serahkan URL dan ringkasan smoke kepada Esthefany setelah aplikasi dapat dipakai serta izin telah diterima. Simpan catatan deployment dan publikasi hasil UAT untuk laporan aktual.

Bukti lokal awal memakai rilis kompatibel `grouped-523-64b873217244`. Pemasangan dan pemasangan ulang paket lulus. Hash ZIP yang salah serta pemakaian ZIP itu dengan pin rilis target ditolak dan hash manifest aktif tetap sama. Smoke lokal lulus dengan health 557, holdout publik 105 dalam bentuk agregat, penolakan akses admin tanpa key dan dengan key keliru, akses internal dengan key valid, prediksi/simulasi valid serta invalid, dan HTTP 404 untuk file riset yang diuji. Verifikasi rilis target dan smoke Render tetap terbuka.

## Instrumen awal UAT (#115)

Esthefany menyiapkan 3–5 calon pengguna dan melakukan uji setelah smoke lulus. Gunakan kode peserta P01 dan seterusnya. Untuk setiap skenario catat lulus, gagal, atau terhambat, langkah yang menyebabkan masalah, dan ringkasan masukan tanpa identitas pribadi.

| Tugas | Indikator penerimaan |
| --- | --- |
| Bandingkan dua kecamatan yang memiliki agregat terbit dan temukan KPI | Pengguna dapat menemukan ukuran sampel, mengerti perbandingan, dan menyebutkan batas wilayah publik. |
| Gunakan kalkulator dengan contoh tarif bulanan | Pengguna dapat membedakan prediksi algoritma pilihannya dari referensi produksi dan memahami kategori API. |
| Coba upgrade satu fasilitas | Pengguna dapat membaca perubahan estimasi, melihat pembanding, dan memahami sifat kondisional simulasi. |
| Temukan alasan daftar kos individual atau ekspor terbatas | Pengguna menemukan penjelasan privasi dan tetap bisa menggunakan data agregat. |

Minta penilaian kemudahan skala 1–5 dan satu masukan terbuka. Simpan tanggapan internal sesuai izin. Laporkan jumlah peserta aktual, hasil tiap skenario, kendala dan tindak lanjut setelah sesi.

## Penerimaan paket produksi pada kandidat

Paket produksi yang disetujui lulus clean build pada kandidat `069e2df`, termasuk smoke publik/admin dan suite 141 Python serta 57 JavaScript. Deploy dari main setelah review dan approval. Samuel memeriksa izin dan akses sebelum layanan dibuka. URL yang telah lolos smoke diserahkan ke Esthefany untuk UAT #115.
