-- Canonical TobaKost survey star-schema contract.
-- Executed by etl/run_survey_star_schema.py.

CREATE TABLE dim_lokasi (
    id_lokasi TEXT NOT NULL PRIMARY KEY,
    kecamatan TEXT NOT NULL,
    desa_kelurahan TEXT NOT NULL,
    nama_kost TEXT,
    tujuan_utama TEXT,
    nama_tempat_krusial TEXT,
    area_tempat_makan TEXT,
    tujuan_kampus_it_del INTEGER CHECK (tujuan_kampus_it_del IN (0, 1)),
    tujuan_kampus INTEGER CHECK (tujuan_kampus IN (0, 1)),
    tujuan_sekolah INTEGER CHECK (tujuan_sekolah IN (0, 1)),
    tujuan_kantor INTEGER CHECK (tujuan_kantor IN (0, 1)),
    makan_sangat_dekat INTEGER CHECK (makan_sangat_dekat IN (0, 1)),
    makan_cukup_dekat INTEGER CHECK (makan_cukup_dekat IN (0, 1)),
    makan_jauh INTEGER CHECK (makan_jauh IN (0, 1)),
    CHECK (
        tujuan_kampus_it_del + tujuan_kampus + tujuan_sekolah + tujuan_kantor = 1
    ),
    CHECK (
        makan_sangat_dekat + makan_cukup_dekat + makan_jauh = 1
    )
);

CREATE TABLE dim_spesifikasi_kamar (
    id_spesifikasi TEXT NOT NULL PRIMARY KEY,
    luas_kamar_m2 REAL CHECK (luas_kamar_m2 BETWEEN 4.0 AND 36.0),
    jumlah_lantai REAL CHECK (jumlah_lantai BETWEEN 1.0 AND 4.0),
    kategori_lantai TEXT,
    tipe_kamar_mandi TEXT,
    km_dalam INTEGER CHECK (km_dalam IN (0, 1)),
    kelengkapan_kamar_mandi TEXT,
    ac INTEGER CHECK (ac IN (0, 1)),
    ac_non_ac TEXT,
    fasilitas TEXT,
    fasilitas_kamar_detail TEXT,
    ada_dipan INTEGER CHECK (ada_dipan IN (0, 1)),
    ada_kasur INTEGER CHECK (ada_kasur IN (0, 1)),
    ada_lemari INTEGER CHECK (ada_lemari IN (0, 1)),
    ada_meja_belajar INTEGER CHECK (ada_meja_belajar IN (0, 1)),
    ada_tv INTEGER CHECK (ada_tv IN (0, 1)),
    ada_cermin INTEGER CHECK (ada_cermin IN (0, 1)),
    ada_kulkas_pribadi INTEGER CHECK (ada_kulkas_pribadi IN (0, 1)),
    ada_ventilasi INTEGER CHECK (ada_ventilasi IN (0, 1)),
    ada_gorden INTEGER CHECK (ada_gorden IN (0, 1)),
    ada_rak_sepatu INTEGER CHECK (ada_rak_sepatu IN (0, 1)),
    ada_gantungan_baju INTEGER CHECK (ada_gantungan_baju IN (0, 1)),
    kloset_duduk INTEGER CHECK (kloset_duduk IN (0, 1)),
    kloset_jongkok INTEGER CHECK (kloset_jongkok IN (0, 1)),
    ada_shower INTEGER CHECK (ada_shower IN (0, 1)),
    ada_water_heater INTEGER CHECK (ada_water_heater IN (0, 1)),
    ada_bak_mandi INTEGER CHECK (ada_bak_mandi IN (0, 1)),
    ada_gayung INTEGER CHECK (ada_gayung IN (0, 1)),
    jumlah_fasilitas INTEGER CHECK (jumlah_fasilitas BETWEEN 0 AND 19),
    jenis_kos TEXT NOT NULL CHECK (jenis_kos IN ('ekonomi', 'eksekutif'))
);

CREATE TABLE dim_fasilitas_aturan (
    id_aturan TEXT NOT NULL PRIMARY KEY,
    kategori_penghuni TEXT,
    penghuni_putra INTEGER CHECK (penghuni_putra IN (0, 1)),
    penghuni_putri INTEGER CHECK (penghuni_putri IN (0, 1)),
    penghuni_campur INTEGER CHECK (penghuni_campur IN (0, 1)),
    status_penyewa TEXT,
    penyewa_mahasiswa INTEGER CHECK (penyewa_mahasiswa IN (0, 1)),
    penyewa_pekerja INTEGER CHECK (penyewa_pekerja IN (0, 1)),
    penyewa_pelajar INTEGER CHECK (penyewa_pelajar IN (0, 1)),
    penyewa_keluarga INTEGER CHECK (penyewa_keluarga IN (0, 1)),
    sumber_air TEXT,
    sumber_air_utama TEXT,
    air_pdam INTEGER CHECK (air_pdam IN (0, 1)),
    air_sumur_bor INTEGER CHECK (air_sumur_bor IN (0, 1)),
    air_sumur_gali INTEGER CHECK (air_sumur_gali IN (0, 1)),
    air_gunung INTEGER CHECK (air_gunung IN (0, 1)),
    wifi TEXT,
    wifi_non_wifi TEXT,
    is_wifi INTEGER CHECK (is_wifi IN (0, 1)),
    fasilitas_dapur TEXT,
    fasilitas_dapur_kulkas TEXT,
    dapur TEXT,
    dapur_pribadi INTEGER CHECK (dapur_pribadi IN (0, 1)),
    dapur_bersama INTEGER CHECK (dapur_bersama IN (0, 1)),
    ada_kulkas INTEGER CHECK (ada_kulkas IN (0, 1)),
    fasilitas_cuci_jemur TEXT,
    ada_mesin_cuci INTEGER CHECK (ada_mesin_cuci IN (0, 1)),
    ada_area_jemur INTEGER CHECK (ada_area_jemur IN (0, 1)),
    ada_laundry_kos INTEGER CHECK (ada_laundry_kos IN (0, 1)),
    lahan_parkir TEXT,
    parkir_mobil INTEGER CHECK (parkir_mobil IN (0, 1)),
    parkir_motor INTEGER CHECK (parkir_motor IN (0, 1)),
    keamanan_kos TEXT,
    ada_penjaga INTEGER CHECK (ada_penjaga IN (0, 1)),
    ada_cctv INTEGER CHECK (ada_cctv IN (0, 1)),
    aturan_jam_malam TEXT,
    aturan_jam_malam_masuk TEXT,
    bebas_24_jam INTEGER CHECK (bebas_24_jam IN (0, 1)),
    kapasitas_kamar TEXT,
    kapasitas_1_orang INTEGER CHECK (kapasitas_1_orang IN (0, 1)),
    kapasitas_2_orang INTEGER CHECK (kapasitas_2_orang IN (0, 1)),
    kapasitas_3_lebih INTEGER CHECK (kapasitas_3_lebih IN (0, 1)),
    skema_listrik TEXT,
    skema_biaya_listrik TEXT,
    listrik_termasuk INTEGER CHECK (listrik_termasuk IN (0, 1)),
    termasuk_air INTEGER CHECK (termasuk_air IN (0, 1)),
    termasuk_kebersihan INTEGER CHECK (termasuk_kebersihan IN (0, 1)),
    is_biaya_tambahan INTEGER CHECK (is_biaya_tambahan IN (0, 1)),
    CHECK (penghuni_putra + penghuni_putri + penghuni_campur = 1),
    CHECK (
        penyewa_mahasiswa + penyewa_pekerja + penyewa_pelajar + penyewa_keluarga = 1
    ),
    CHECK (air_pdam + air_sumur_bor + air_sumur_gali + air_gunung = 1),
    CHECK (
        kapasitas_1_orang + kapasitas_2_orang + kapasitas_3_lebih = 1
    )
);

CREATE TABLE dim_kontrak_sewa (
    id_kontrak TEXT NOT NULL PRIMARY KEY,
    periode_sewa TEXT,
    sewa_tahunan INTEGER NOT NULL CHECK (sewa_tahunan IN (0, 1)),
    sewa_tahunan_bulanan TEXT,
    is_tahunan INTEGER NOT NULL CHECK (is_tahunan IN (0, 1)),
    tahun_mulai_sewa TEXT,
    faktor_konversi_bulanan INTEGER NOT NULL CHECK (faktor_konversi_bulanan IN (1, 12)),
    CHECK (sewa_tahunan = is_tahunan),
    CHECK (
        (sewa_tahunan = 1 AND faktor_konversi_bulanan = 12)
        OR (sewa_tahunan = 0 AND faktor_konversi_bulanan = 1)
    )
);

CREATE TABLE fact_sewa_kos (
    id_kost TEXT NOT NULL PRIMARY KEY,
    kode_unit_kos TEXT,
    nama_kost TEXT,
    id_lokasi TEXT NOT NULL REFERENCES dim_lokasi(id_lokasi)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    id_spesifikasi TEXT NOT NULL REFERENCES dim_spesifikasi_kamar(id_spesifikasi)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    id_aturan TEXT NOT NULL REFERENCES dim_fasilitas_aturan(id_aturan)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    id_kontrak TEXT NOT NULL REFERENCES dim_kontrak_sewa(id_kontrak)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    harga_sewa REAL NOT NULL CHECK (harga_sewa > 0),
    harga_bulanan_norm REAL NOT NULL
        CHECK (harga_bulanan_norm BETWEEN 150000 AND 5000000),
    status_harga TEXT,
    harga_masih_berlaku INTEGER NOT NULL DEFAULT 1 CHECK (harga_masih_berlaku IN (0, 1)),
    kos_aktif INTEGER NOT NULL DEFAULT 1 CHECK (kos_aktif = 1),
    jarak_kampus_sekolah_tempatkerja_m REAL,
    jarak_pasar_minimarket_m REAL,
    jarak_fasilitas_kesehatan_m REAL,
    jarak_tempat_ibadah_m REAL,
    jarak_laundry_m INTEGER,
    jarak_pusat_kota_m INTEGER,
    jarak_jalan_raya_m REAL,
    jarak_ke_kampus_kantor_sekolah_terdekat_km REAL,
    jarak_ke_pasar_km REAL,
    jarak_krusial_km REAL,
    jarak_ibadah_m INTEGER,
    jarak_ke_jalan_raya_m INTEGER,
    klasifikasi_jarak_kampus_sekolah_tempatkerja TEXT,
    klasifikasi_jarak_pasar_minimarket TEXT,
    klasifikasi_jarak_fasilitas_kesehatan TEXT,
    klasifikasi_jarak_tempat_ibadah TEXT,
    klasifikasi_jarak_laundry TEXT,
    klasifikasi_jarak_pusat_kota TEXT,
    klasifikasi_jarak_jalan_raya TEXT,
    area_tempat_makan TEXT,
    biaya_tambahan_rp REAL,
    skor_kelengkapan_fasilitas REAL,
    indeks_aksesibilitas_lokasi REAL,
    latitude REAL,
    longitude REAL,
    source_url TEXT,
    exact_duplicate INTEGER NOT NULL DEFAULT 0 CHECK (exact_duplicate = 0),
    duplicate_logis INTEGER NOT NULL DEFAULT 0 CHECK (duplicate_logis = 0),
    price_anomaly_iqr INTEGER NOT NULL DEFAULT 0 CHECK (price_anomaly_iqr IN (0, 1)),
    accepted_for_analysis INTEGER NOT NULL DEFAULT 1 CHECK (accepted_for_analysis = 1),
    model_ready INTEGER NOT NULL DEFAULT 0 CHECK (model_ready IN (0, 1)),
    CHECK (model_ready <= accepted_for_analysis),
    CHECK (
        model_ready = 0
        OR (
            harga_masih_berlaku = 1
            AND price_anomaly_iqr = 0
            AND duplicate_logis = 0
        )
    )
);

CREATE INDEX idx_dim_lokasi_kecamatan ON dim_lokasi(kecamatan);
CREATE INDEX idx_dim_spesifikasi_api_lookup
    ON dim_spesifikasi_kamar(tipe_kamar_mandi, ac_non_ac);
CREATE INDEX idx_dim_fasilitas_api_lookup
    ON dim_fasilitas_aturan(wifi_non_wifi);
CREATE INDEX idx_fact_id_lokasi ON fact_sewa_kos(id_lokasi);
CREATE INDEX idx_fact_id_spesifikasi ON fact_sewa_kos(id_spesifikasi);
CREATE INDEX idx_fact_id_aturan ON fact_sewa_kos(id_aturan);
CREATE INDEX idx_fact_id_kontrak ON fact_sewa_kos(id_kontrak);
CREATE INDEX idx_fact_model_ready ON fact_sewa_kos(model_ready);

CREATE VIEW vw_mart_kos_lengkap AS
SELECT
    f.*,
    l.kecamatan,
    l.desa_kelurahan,
    l.tujuan_utama,
    l.nama_tempat_krusial,
    l.tujuan_kampus_it_del,
    l.tujuan_kampus,
    l.tujuan_sekolah,
    l.tujuan_kantor,
    l.makan_sangat_dekat,
    l.makan_cukup_dekat,
    l.makan_jauh,
    s.luas_kamar_m2,
    s.jumlah_lantai,
    s.kategori_lantai,
    s.tipe_kamar_mandi,
    s.km_dalam,
    s.kelengkapan_kamar_mandi,
    s.ac,
    s.ac_non_ac,
    s.fasilitas,
    s.fasilitas_kamar_detail,
    s.ada_dipan,
    s.ada_kasur,
    s.ada_lemari,
    s.ada_meja_belajar,
    s.ada_tv,
    s.ada_cermin,
    s.ada_kulkas_pribadi,
    s.ada_ventilasi,
    s.ada_gorden,
    s.ada_rak_sepatu,
    s.ada_gantungan_baju,
    s.kloset_duduk,
    s.kloset_jongkok,
    s.ada_shower,
    s.ada_water_heater,
    s.ada_bak_mandi,
    s.ada_gayung,
    s.jumlah_fasilitas,
    s.jenis_kos,
    a.kategori_penghuni,
    a.penghuni_putra,
    a.penghuni_putri,
    a.penghuni_campur,
    a.status_penyewa,
    a.penyewa_mahasiswa,
    a.penyewa_pekerja,
    a.penyewa_pelajar,
    a.penyewa_keluarga,
    a.sumber_air,
    a.sumber_air_utama,
    a.air_pdam,
    a.air_sumur_bor,
    a.air_sumur_gali,
    a.air_gunung,
    a.wifi,
    a.wifi_non_wifi,
    a.is_wifi,
    a.fasilitas_dapur,
    a.fasilitas_dapur_kulkas,
    a.dapur,
    a.dapur_pribadi,
    a.dapur_bersama,
    a.ada_kulkas,
    a.fasilitas_cuci_jemur,
    a.ada_mesin_cuci,
    a.ada_area_jemur,
    a.ada_laundry_kos,
    a.lahan_parkir,
    a.parkir_mobil,
    a.parkir_motor,
    a.keamanan_kos,
    a.ada_penjaga,
    a.ada_cctv,
    a.aturan_jam_malam,
    a.aturan_jam_malam_masuk,
    a.bebas_24_jam,
    a.kapasitas_kamar,
    a.kapasitas_1_orang,
    a.kapasitas_2_orang,
    a.kapasitas_3_lebih,
    a.skema_listrik,
    a.skema_biaya_listrik,
    a.listrik_termasuk,
    a.termasuk_air,
    a.termasuk_kebersihan,
    a.is_biaya_tambahan,
    k.periode_sewa,
    k.sewa_tahunan,
    k.sewa_tahunan_bulanan,
    k.is_tahunan,
    k.tahun_mulai_sewa
FROM fact_sewa_kos f
JOIN dim_lokasi l ON f.id_lokasi = l.id_lokasi
JOIN dim_spesifikasi_kamar s ON f.id_spesifikasi = s.id_spesifikasi
JOIN dim_fasilitas_aturan a ON f.id_aturan = a.id_aturan
JOIN dim_kontrak_sewa k ON f.id_kontrak = k.id_kontrak;
