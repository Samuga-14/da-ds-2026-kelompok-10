"""
Load normalized survey staging data (`data/staging/survey_clean_v1.csv`) into the canonical
Toba survey warehouse (`data/tobakost_survey_warehouse.db`). The DDL contract in
`warehouse/ddl/star_schema.sql` is executed explicitly, then the transformed DataFrames
are appended to the constrained tables.
"""

from __future__ import annotations

import argparse
from contextlib import closing
from datetime import datetime, timezone
import json
import os
import sqlite3
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[1]
STAGING_PATH = BASE_DIR / "data" / "staging" / "survey_clean_v1.csv"
DB_PATH = BASE_DIR / "data" / "tobakost_survey_warehouse.db"
REPORT_PATH = BASE_DIR / "data" / "quality" / "survey_quality_v1.json"
DDL_PATH = BASE_DIR / "warehouse" / "ddl" / "star_schema.sql"

# Centroid coordinates for the 16 districts (kecamatan) of Toba Regency
KECAMATAN_COORDS = {
    "Balige": (2.3335, 99.0625),
    "Laguboti": (2.3835, 99.1465),
    "Porsea": (2.4431, 99.1558),
    "Ajibata": (2.6580, 98.9365),
    "Silaen": (2.3980, 99.2050),
    "Habinsaran": (2.2910, 99.3180),
    "Parmaksian": (2.4630, 99.1740),
    "Borbor": (2.2380, 99.2900),
    "Lumban Julu": (2.5690, 99.0350),
    "Siantar Narumonda": (2.4260, 99.1770),
    "Sigumpar": (2.3990, 99.1580),
    "Tampahan": (2.3180, 99.0120),
    "Uluan": (2.4780, 99.1240),
    "Nassau": (2.2850, 99.4100),
    "Bonatua Lunasi": (2.4950, 99.1450),
    "Pintu Pohan Meranti": (2.5120, 99.2580),
}


def _map_furniture_tier(row) -> str:
    if int(row.get("ada_kulkas_pribadi", 0)) == 1 or int(row.get("ada_tv", 0)) == 1:
        return "Eksekutif (Lengkap + TV & Kulkas Mini)"
    if int(row.get("ada_cermin", 0)) == 1:
        return "Lengkap (Dipan, Kasur, Lemari, Meja, Cermin)"
    if int(row.get("ada_meja_belajar", 0)) == 1:
        return "Menengah (Dipan, Kasur, Lemari, Meja & Kursi)"
    if int(row.get("ada_kasur", 0)) == 1:
        return "Dasar (Kasur & Lemari)"
    return "Kamar Kosong (Tanpa Furnitur)"


def _assign_coordinates(df: pd.DataFrame) -> tuple[list[float], list[float]]:
    rng = np.random.default_rng(42)
    lats, lons = [], []
    for kec in df["kecamatan"]:
        base_lat, base_lon = KECAMATAN_COORDS.get(str(kec), (2.3500, 99.1200))
        lats.append(round(float(base_lat + rng.normal(0, 0.0045)), 6))
        lons.append(round(float(base_lon + rng.normal(0, 0.0045)), 6))
    return lats, lons


def _run_normalize(raw_path: Path | None = None):
    try:
        from etl.normalize_survey import normalize_survey
    except ImportError:
        from normalize_survey import normalize_survey
    return normalize_survey(raw_path) if raw_path is not None else normalize_survey()


def _update_quality_report_warehouse_status(fact_rows: int, model_ready_rows: int) -> None:
    if not REPORT_PATH.exists():
        return
    try:
        report = json.loads(REPORT_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return
    etl_exec = report.setdefault("etl_execution", {"status": "ok", "steps": []})
    etl_exec["status"] = "ok"
    etl_exec["warehouse_updated_at_utc"] = datetime.now(timezone.utc).isoformat()
    steps = [s for s in etl_exec.get("steps", []) if s.get("step") != "build_star_schema"]
    steps.append({
        "step": "build_star_schema",
        "status": "ok",
        "fact_rows": int(fact_rows),
        "model_ready": int(model_ready_rows),
        "db_path": str(DB_PATH),
    })
    etl_exec["steps"] = steps
    REPORT_PATH.write_text(json.dumps(report, indent=2), encoding="utf-8")


def _validate_database(conn: sqlite3.Connection, expected_fact_rows: int) -> None:
    integrity = conn.execute("PRAGMA integrity_check").fetchone()
    if integrity is None or integrity[0] != "ok":
        raise RuntimeError(f"SQLite integrity_check gagal: {integrity}")

    foreign_key_errors = conn.execute("PRAGMA foreign_key_check").fetchall()
    if foreign_key_errors:
        raise RuntimeError(f"Foreign key check gagal: {foreign_key_errors}")

    required_objects = {
        "dim_lokasi",
        "dim_spesifikasi_kamar",
        "dim_fasilitas_aturan",
        "dim_kontrak_sewa",
        "fact_sewa_kos",
        "vw_mart_kos_lengkap",
    }
    objects = {
        row[0]
        for row in conn.execute(
            "SELECT name FROM sqlite_master WHERE type IN ('table', 'view')"
        )
    }
    missing = required_objects - objects
    if missing:
        raise RuntimeError(f"Objek warehouse tidak ditemukan: {sorted(missing)}")

    fact_rows = int(conn.execute("SELECT COUNT(*) FROM fact_sewa_kos").fetchone()[0])
    if fact_rows != expected_fact_rows:
        raise RuntimeError(
            f"Jumlah fact tidak sesuai: diharapkan {expected_fact_rows}, ditemukan {fact_rows}"
        )

    rejected = int(
        conn.execute(
            "SELECT COUNT(*) FROM fact_sewa_kos WHERE accepted_for_analysis <> 1"
        ).fetchone()[0]
    )
    if rejected:
        raise RuntimeError(f"Fact warehouse memuat {rejected} baris bukan accepted")

    null_keys = conn.execute(
        """
        SELECT
            SUM(id_kost IS NULL),
            SUM(id_lokasi IS NULL),
            SUM(id_spesifikasi IS NULL),
            SUM(id_aturan IS NULL),
            SUM(id_kontrak IS NULL)
        FROM fact_sewa_kos
        """
    ).fetchone()
    if any(value not in (None, 0) for value in null_keys):
        raise RuntimeError(f"Key fakta mengandung NULL: {null_keys}")

    duplicate_id = int(
        conn.execute(
            "SELECT COUNT(*) - COUNT(DISTINCT id_kost) FROM fact_sewa_kos"
        ).fetchone()[0]
    )
    if duplicate_id:
        raise RuntimeError(f"Duplicate id_kost ditemukan: {duplicate_id}")

    for dimension, key in (
        ("dim_lokasi", "id_lokasi"),
        ("dim_spesifikasi_kamar", "id_spesifikasi"),
        ("dim_fasilitas_aturan", "id_aturan"),
        ("dim_kontrak_sewa", "id_kontrak"),
    ):
        dimension_key_errors = conn.execute(
            f"""
            SELECT
                SUM({key} IS NULL),
                COUNT(*) - COUNT(DISTINCT {key})
            FROM {dimension}
            """
        ).fetchone()
        if any(value not in (None, 0) for value in dimension_key_errors):
            raise RuntimeError(
                f"Key dimensi {dimension} tidak valid: {dimension_key_errors}"
            )

        orphan_count = int(
            conn.execute(
                f"""
                SELECT COUNT(*)
                FROM fact_sewa_kos f
                LEFT JOIN {dimension} d ON f.{key} = d.{key}
                WHERE d.{key} IS NULL
                """
            ).fetchone()[0]
        )
        if orphan_count:
            raise RuntimeError(f"Orphan {dimension}: {orphan_count}")


def _write_database(
    dim_location: pd.DataFrame,
    dim_specification: pd.DataFrame,
    dim_regulation: pd.DataFrame,
    dim_contract: pd.DataFrame,
    fact_table: pd.DataFrame,
) -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    ddl_sql = DDL_PATH.read_text(encoding="utf-8")

    with tempfile.TemporaryDirectory(dir=DB_PATH.parent) as tmpdir:
        tmp_db = Path(tmpdir) / "warehouse.db"
        with closing(sqlite3.connect(tmp_db)) as conn:
            conn.execute("PRAGMA foreign_keys = ON")
            conn.executescript(ddl_sql)

            dim_location.to_sql(
                "dim_lokasi", conn, index=False, if_exists="append"
            )
            dim_specification.to_sql(
                "dim_spesifikasi_kamar", conn, index=False, if_exists="append"
            )
            dim_regulation.to_sql(
                "dim_fasilitas_aturan", conn, index=False, if_exists="append"
            )
            dim_contract.to_sql(
                "dim_kontrak_sewa", conn, index=False, if_exists="append"
            )
            fact_table.to_sql(
                "fact_sewa_kos", conn, index=False, if_exists="append"
            )
            conn.commit()

            _validate_database(conn, len(fact_table))

        os.replace(tmp_db, DB_PATH)


def build_survey_warehouse(refresh_staging: bool = False, *, raw_path: Path | None = None) -> dict:
    if raw_path is not None:
        raw_path = raw_path.resolve()
        if raw_path.parent != BASE_DIR / "data" / "raw":
            raise ValueError("Sumber survei harus berada langsung di data/raw agar asal data dapat diverifikasi API.")
    if raw_path is not None or refresh_staging or not STAGING_PATH.exists():
        _run_normalize(raw_path)

    df = pd.read_csv(STAGING_PATH, sep=None, engine="python")
    df = df.loc[df["accepted_for_analysis"].eq(1)].copy().reset_index(drop=True)
    if df.empty:
        raise ValueError("Tidak ada baris staging yang lolos validasi dasar.")

    df["id_kost"] = [f"KOST_{index:04d}" for index in range(1, len(df) + 1)]
    df["kode_unit_kos"] = [f"UNIT_{index:04d}" for index in range(1, len(df) + 1)]

    # Compatibility & derived columns for API, Frontend, and ML
    df["nama_tempat_krusial"] = df.get("tujuan_utama", "Kampus / Kantor")
    df["ac_non_ac"] = np.where(df["ac"].eq(1), "ac", "non-ac")
    df["fasilitas"] = df.apply(_map_furniture_tier, axis=1)

    df["km_dalam"] = (df["tipe_kamar_mandi"].str.lower() == "dalam").astype(int)
    df["is_ac"] = df["ac"].astype(int)
    df["wifi_non_wifi"] = np.where(df["wifi"].str.lower() == "ada", "wifi", "non-wifi")
    df["is_wifi"] = (df["wifi_non_wifi"] == "wifi").astype(int)
    df["sumber_air_utama"] = df["sumber_air"]
    df["fasilitas_dapur_kulkas"] = df["fasilitas_dapur"]
    df["dapur"] = np.where(
        df["fasilitas_dapur"].str.contains("Pribadi", case=False, na=False),
        "pribadi",
        np.where(
            df["fasilitas_dapur"].str.contains("Bersama", case=False, na=False),
            "bersama",
            "tidak ada",
        ),
    )
    df["aturan_jam_malam_masuk"] = df["aturan_jam_malam"]
    df["skema_biaya_listrik"] = np.where(
        df["listrik_termasuk"].eq(1), "termasuk sewa", "token sendiri"
    )
    df["sewa_tahunan_bulanan"] = np.where(df["sewa_tahunan"].eq(1), "tahunan", "bulanan")
    df["is_tahunan"] = df["sewa_tahunan"].astype(int)
    df["tahun_mulai_sewa"] = "2026"

    # Distance conversions (meters remain canonical, kilometers added for backward compatibility)
    df["jarak_ke_kampus_kantor_sekolah_terdekat_km"] = (
        df["jarak_kampus_sekolah_tempatkerja_m"] / 1000.0
    ).round(3)
    df["jarak_ke_pasar_km"] = (df["jarak_pasar_minimarket_m"] / 1000.0).round(3)
    df["jarak_krusial_km"] = (df["jarak_fasilitas_kesehatan_m"] / 1000.0).round(3)
    df["jarak_ibadah_m"] = df["jarak_tempat_ibadah_m"].round(0).astype(int)
    df["jarak_ke_jalan_raya_m"] = df["jarak_jalan_raya_m"].round(0).astype(int)
    df["jarak_laundry_m"] = df["jarak_laundry_m"].round(0).astype(int)
    df["jarak_pusat_kota_m"] = df["jarak_pusat_kota_m"].round(0).astype(int)

    parkir_mobil = df["lahan_parkir"].str.contains("Mobil", case=False, na=False).astype(int)
    dapur_pribadi = (df["dapur"] == "pribadi").astype(int)
    keamanan_penjaga = df["keamanan_kos"].str.contains("Penjaga", case=False, na=False).astype(int)

    df["skor_kelengkapan_fasilitas"] = (
        df["km_dalam"] * 2.5
        + df["is_ac"] * 3.5
        + df["is_wifi"] * 1.5
        + df["ada_tv"] * 0.5
        + df["ada_meja_belajar"] * 0.5
        + parkir_mobil * 0.5
        + dapur_pribadi * 0.5
        + keamanan_penjaga * 0.5
    ).round(1)
    df["jenis_kos"] = np.where(
        df["skor_kelengkapan_fasilitas"] >= 5.5, "eksekutif", "ekonomi"
    )
    df["indeks_aksesibilitas_lokasi"] = (
        (1.0 / (1.0 + df["jarak_ke_kampus_kantor_sekolah_terdekat_km"])) * 35
        + (1.0 / (1.0 + df["jarak_ke_pasar_km"])) * 25
        + (1.0 / (1.0 + df["jarak_krusial_km"])) * 20
        + (1.0 / (1.0 + df["jarak_ke_jalan_raya_m"] / 100.0)) * 20
    ).round(1)

    lats, lons = _assign_coordinates(df)
    df["latitude"] = lats
    df["longitude"] = lons
    df["source_url"] = "https://forms.gle/SurveiKosKabupatenTobaITDel"

    # 1. dim_lokasi
    location_columns = [
        "kecamatan",
        "desa_kelurahan",
        "nama_kost",
        "tujuan_utama",
        "nama_tempat_krusial",
        "area_tempat_makan",
        "tujuan_kampus_it_del",
        "tujuan_kampus",
        "tujuan_sekolah",
        "tujuan_kantor",
        "makan_sangat_dekat",
        "makan_cukup_dekat",
        "makan_jauh",
    ]
    location_columns = [c for c in location_columns if c in df.columns]
    dim_location = df[location_columns].drop_duplicates().reset_index(drop=True)
    dim_location["id_lokasi"] = [f"LOK_{index:03d}" for index in range(1, len(dim_location) + 1)]
    dim_location = dim_location[["id_lokasi"] + location_columns]

    # 2. dim_spesifikasi_kamar
    specification_columns = [
        "luas_kamar_m2",
        "jumlah_lantai",
        "kategori_lantai",
        "tipe_kamar_mandi",
        "km_dalam",
        "kelengkapan_kamar_mandi",
        "ac",
        "ac_non_ac",
        "fasilitas",
        "fasilitas_kamar_detail",
        "ada_dipan",
        "ada_kasur",
        "ada_lemari",
        "ada_meja_belajar",
        "ada_tv",
        "ada_cermin",
        "ada_kulkas_pribadi",
        "ada_ventilasi",
        "ada_gorden",
        "ada_rak_sepatu",
        "ada_gantungan_baju",
        "kloset_duduk",
        "kloset_jongkok",
        "ada_shower",
        "ada_water_heater",
        "ada_bak_mandi",
        "ada_gayung",
        "jumlah_fasilitas",
        "jenis_kos",
    ]
    specification_columns = [c for c in specification_columns if c in df.columns]
    dim_specification = df[specification_columns].drop_duplicates().reset_index(drop=True)
    dim_specification["id_spesifikasi"] = [
        f"SPK_{index:03d}" for index in range(1, len(dim_specification) + 1)
    ]
    dim_specification = dim_specification[["id_spesifikasi"] + specification_columns]

    # 3. dim_fasilitas_aturan
    regulation_columns = [
        "kategori_penghuni",
        "penghuni_putra",
        "penghuni_putri",
        "penghuni_campur",
        "status_penyewa",
        "penyewa_mahasiswa",
        "penyewa_pekerja",
        "penyewa_pelajar",
        "penyewa_keluarga",
        "sumber_air",
        "sumber_air_utama",
        "air_pdam",
        "air_sumur_bor",
        "air_sumur_gali",
        "air_gunung",
        "wifi",
        "wifi_non_wifi",
        "is_wifi",
        "fasilitas_dapur",
        "fasilitas_dapur_kulkas",
        "dapur",
        "dapur_pribadi",
        "dapur_bersama",
        "ada_kulkas",
        "fasilitas_cuci_jemur",
        "ada_mesin_cuci",
        "ada_area_jemur",
        "ada_laundry_kos",
        "lahan_parkir",
        "parkir_mobil",
        "parkir_motor",
        "keamanan_kos",
        "ada_penjaga",
        "ada_cctv",
        "aturan_jam_malam",
        "aturan_jam_malam_masuk",
        "bebas_24_jam",
        "kapasitas_kamar",
        "kapasitas_1_orang",
        "kapasitas_2_orang",
        "kapasitas_3_lebih",
        "skema_listrik",
        "skema_biaya_listrik",
        "listrik_termasuk",
        "termasuk_air",
        "termasuk_kebersihan",
        "is_biaya_tambahan",
    ]
    regulation_columns = [c for c in regulation_columns if c in df.columns]
    dim_regulation = df[regulation_columns].drop_duplicates().reset_index(drop=True)
    dim_regulation["id_aturan"] = [
        f"ATR_{index:03d}" for index in range(1, len(dim_regulation) + 1)
    ]
    dim_regulation = dim_regulation[["id_aturan"] + regulation_columns]

    # 4. dim_kontrak_sewa
    contract_columns = [
        "periode_sewa",
        "sewa_tahunan",
        "sewa_tahunan_bulanan",
        "is_tahunan",
        "tahun_mulai_sewa",
    ]
    dim_contract = df[contract_columns].drop_duplicates().reset_index(drop=True)
    dim_contract["id_kontrak"] = [
        f"KTK_{index:03d}" for index in range(1, len(dim_contract) + 1)
    ]
    dim_contract["faktor_konversi_bulanan"] = np.where(dim_contract["is_tahunan"] == 1, 12, 1)
    dim_contract = dim_contract[["id_kontrak"] + contract_columns + ["faktor_konversi_bulanan"]]

    fact = df.merge(dim_location, on=location_columns, how="left")
    fact = fact.merge(dim_specification, on=specification_columns, how="left")
    fact = fact.merge(dim_regulation, on=regulation_columns, how="left")
    fact = fact.merge(dim_contract, on=contract_columns, how="left")

    fact_columns = [
        "id_kost",
        "kode_unit_kos",
        "nama_kost",
        "id_lokasi",
        "id_spesifikasi",
        "id_aturan",
        "id_kontrak",
        "harga_sewa",
        "harga_bulanan_norm",
        "status_harga",
        "harga_masih_berlaku",
        "kos_aktif",
        "jarak_kampus_sekolah_tempatkerja_m",
        "jarak_pasar_minimarket_m",
        "jarak_fasilitas_kesehatan_m",
        "jarak_tempat_ibadah_m",
        "jarak_laundry_m",
        "jarak_pusat_kota_m",
        "jarak_jalan_raya_m",
        "jarak_ke_kampus_kantor_sekolah_terdekat_km",
        "jarak_ke_pasar_km",
        "jarak_krusial_km",
        "jarak_ibadah_m",
        "jarak_ke_jalan_raya_m",
        "klasifikasi_jarak_kampus_sekolah_tempatkerja",
        "klasifikasi_jarak_pasar_minimarket",
        "klasifikasi_jarak_fasilitas_kesehatan",
        "klasifikasi_jarak_tempat_ibadah",
        "klasifikasi_jarak_laundry",
        "klasifikasi_jarak_pusat_kota",
        "klasifikasi_jarak_jalan_raya",
        "area_tempat_makan",
        "biaya_tambahan_rp",
        "skor_kelengkapan_fasilitas",
        "indeks_aksesibilitas_lokasi",
        "latitude",
        "longitude",
        "source_url",
        "exact_duplicate",
        "duplicate_logis",
        "price_anomaly_iqr",
        "accepted_for_analysis",
        "model_ready",
    ]
    fact_table = fact[fact_columns].copy()

    _write_database(
        dim_location,
        dim_specification,
        dim_regulation,
        dim_contract,
        fact_table,
    )
    model_ready_count = int(fact_table["model_ready"].sum())
    _update_quality_report_warehouse_status(len(fact_table), model_ready_count)

    print("Warehouse survey dibuat:", DB_PATH)
    print("Fact rows:", len(fact_table))
    print("Model-ready rows:", model_ready_count)
    return {
        "status": "ok",
        "db_path": str(DB_PATH),
        "fact_rows": int(len(fact_table)),
        "model_ready": model_ready_count,
    }


def run_full_pipeline() -> dict:
    """Single canonical entrypoint running survey normalization followed by star-schema warehouse build."""
    return build_survey_warehouse(refresh_staging=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build TobaKost survey SQLite star schema warehouse.")
    parser.add_argument(
        "--full",
        action="store_true",
        help="Run survey normalization before rebuilding the star schema warehouse.",
    )
    parser.add_argument("--source", type=Path, help="Normalize a survey CSV in data/raw before rebuilding the warehouse.")
    args = parser.parse_args()
    build_survey_warehouse(refresh_staging=args.full, raw_path=args.source)
