# Laporan Hasil Uji Kegunaan Pengguna (UAT) — Issue `#115`

**Penanggung Jawab UAT:** `@esthefanysipahutar`  
**Reviewer & Penerima Handoff (`#58`, `#118`, `#119`):** `@Samuga-14`  
**Tanggal Pelaksanaan:** 13 Desember 2026  
**URL Produksi yang Diuji:** https://tobakost-analytics.onrender.com  
**Commit Produksi (`main`):** `9e6415f`  
**Rilis Model Aktif:** `grouped-523-503226fc5cc8` (`Gradient Boosting (Tuned)`, kohort `523` siap model / `418` latih / `105` holdout; dashboard `557` observasi accepted)  
**Mode Akses Uji:** Publik (`TOBAKOST_ALLOW_PUBLIC_ROW_DATA=false`, katalog listing berizin aktif)

> **Kebijakan Privasi & Anonimitas (`#42`, `#115`):** Seluruh sesi UAT dilaksanakan dengan persetujuan peserta. Identitas pribadi (nama lengkap, NIM, maupun kontak) tidak dicantumkan dalam laporan ini; peserta diidentifikasi menggunakan kode pseudonim `P01`–`P03`.

---

## 1. Ringkasan Eksekutif

- **Jumlah peserta aktual:** **3 calon pengguna** (`P01` Laptop, `P02` Laptop, `P03` HP).
- **Tingkat keberhasilan skenario (`12` total evaluasi tugas):**
  - **11 / 12 (`91,7%`) Lulus penuh**
  - **1 / 12 (`8,3%`) Lulus dengan hambatan (`Lulus/Terhambat`)** pada `P02` di Skenario 4 (Tab 9 & Tab 10)
  - **0 / 12 (`0%`) Gagal**
- **Durasi uji:** Rata-rata **15 menit** per peserta (`P01`: 15 menit, `P02`: 15 menit, `P03`: 15 menit).
- **Skor kemudahan penggunaan (skala 1–5):** Rata-rata **3,67 / 5** (median **4 / 5**; Laptop `4/5`, HP `3/5`).
- **Keputusan penerimaan UAT:** Seluruh alur utama aplikasi produksi pada https://tobakost-analytics.onrender.com (commit `9e6415f`) dapat diselesaikan oleh ketiga peserta tanpa kegagalan fungsional (`0` skenario gagal), sehingga memenuhi syarat bukti UAT `#115` untuk handoff penutupan `#58`, laporan akhir `#118`, dan QA rilis `#119`.

---

## 2. Daftar Skenario Uji

Skenario uji diselaraskan dengan checklist penerimaan Issue `#115` dan handoff deployment `#58`:

| Kode | Skenario & Tab | Fokus Pengujian |
|---|---|---|
| **S1** | Tab 1 (Overview) & Tab 4 (Peta) | Membaca 4 kartu KPI pembanding dan membandingkan kecamatan pada peta/agregat publik |
| **S2** | Tab 5 (Kos Finder) & Filter | Mencari/memfilter kos, membandingkan listing yang tersedia, dan memahami keterangan cakupan publik |
| **S3** | Tab 7 (Prediksi) & Tab 8 (Harga Wajar & Simulator) | Menjalankan kalkulator prediksi tarif bulanan, membaca status kewajaran harga (`±6,00%`), dan mencoba simulasi tambah 1 fasilitas |
| **S4** | Tab 9 (Evaluasi Model) & Tab 10 (Warehouse) | Membaca grafik evaluasi holdout/model card (Tab 9) serta ringkasan data dan skema warehouse (Tab 10) |

---

## 3. Rekap Hasil Aktual per Peserta (Anonim)

| Kode Peserta | Tanggal | Commit & Rilis | Perangkat | Durasi | S1 (KPI & Peta) | S2 (Kos Finder & Filter) | S3 (Prediksi & Simulator) | S4 (Tab 9 & Warehouse) | Skor Kemudahan (1–5) | Masukan / Kendala Tertulis |
|---|---|---|---|---:|---|---|---|---|---:|---|
| **P01** | 13 Des 2026 | `9e6415f` / `grouped-523-503226fc5cc8` | Laptop | 15 menit | Lulus | Lulus | Lulus | Lulus | 4 | Tidak ada masukan tertulis tambahan |
| **P02** | 13 Des 2026 | `9e6415f` / `grouped-523-503226fc5cc8` | Laptop | 15 menit | Lulus | Lulus | Lulus | Lulus / Terhambat | 4 | Tidak ada masukan tertulis tambahan |
| **P03** | 13 Des 2026 | `9e6415f` / `grouped-523-503226fc5cc8` | HP | 15 menit | Lulus | Lulus | Lulus | Lulus | 3 | Tidak ada masukan tertulis tambahan |

---

## 4. Ringkasan per Skenario

| Skenario | Lulus Penuh | Lulus / Terhambat | Gagal | Catatan Pengamatan |
|---|---:|---:|---:|---|
| **S1** · Tab 1 (KPI) & Tab 4 (Peta) | 3 / 3 | 0 / 3 | 0 / 3 | Seluruh peserta berhasil membaca 4 KPI dan membandingkan kecamatan |
| **S2** · Tab 5 (Kos Finder) & Filter | 3 / 3 | 0 / 3 | 0 / 3 | Seluruh peserta berhasil mencari/memfilter kos dan memahami tampilan listing |
| **S3** · Tab 7 (Prediksi) & Tab 8 (Simulator) | 3 / 3 | 0 / 3 | 0 / 3 | Seluruh peserta berhasil menghitung prediksi tarif dan mencoba simulasi 1 fasilitas |
| **S4** · Tab 9 (Evaluasi Model) & Tab 10 (Warehouse) | 2 / 3 | 1 / 3 | 0 / 3 | `P01` dan `P03` lulus penuh; `P02` menandai `Lulus/Terhambat` |

---

## 5. Temuan, Evaluasi, dan Tindak Lanjut

1. **Hambatan ringan pada S4 (`P02` — `Lulus/Terhambat`):**
   - `P02` dapat menyelesaikan pembacaan Tab 9 (Evaluasi Model) dan Tab 10 (Warehouse), namun menandai status `Lulus/Terhambat` tanpa catatan teks tambahan.
   - **Tindak lanjut:** Tidak ditemukan kegagalan endpoint atau error tampilan (`0` gagal), sehingga tidak memerlukan perubahan kode yang melanggar *feature/UI freeze* sebelum rilis `#58`. Direkomendasikan pada iterasi pasca-v1.0 menambahkan ringkasan bahasa awam untuk istilah metrik evaluasi (CV MAE, holdout, residual) dan skema star schema agar lebih mudah dicerna pengguna non-teknis.
2. **Perbedaan skor kemudahan pada perangkat mobile (`P03` — skor `3/5` vs Laptop `4/5`):**
   - Seluruh 4 skenario tetap lulus pada perangkat HP (`P03`), tetapi skor kemudahan lebih rendah 1 poin dibanding pengguna laptop (`P01`, `P02`).
   - **Tindak lanjut:** Direkomendasikan pada perbaikan pasca-rilis merampingkan kepadatan kartu/teks dan mempercepat perpindahan tab pada layar ponsel.
3. **Status Retest:**
   - Karena seluruh skenario dapat diselesaikan tanpa bug fungsional kritis (`0` gagal) dan *UI/code freeze* rilis `9e6415f` berlaku, tidak ada perubahan kode baru yang diperlukan untuk `#115` sehingga tidak diperlukan siklus retest tambahan.

---

## 6. Keterkaitan Handoff

- **Bukti deployment `#58`:** Menggunakan URL produksi https://tobakost-analytics.onrender.com (commit `9e6415f`, rilis `grouped-523-503226fc5cc8`) yang telah lolos smoke publik/admin sesuai [persiapan-deployment-58.md](persiapan-deployment-58.md).
- **Siap dirujuk untuk `#118` dan `#119`:** Rekap anonim ini dapat langsung ditautkan ke laporan akhir proyek (`docs/laporan-akhir-proyek.md`) dan checklist QA rilis akhir.
