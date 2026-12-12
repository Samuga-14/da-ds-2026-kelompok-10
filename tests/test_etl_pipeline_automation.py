import json
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from etl import run_etl_star_schema, run_survey_star_schema


class EtlPipelineAutomationTests(unittest.TestCase):
    def test_ddl_defines_constraints_indexes_and_view(self):
        ddl = (BASE_DIR / "warehouse" / "ddl" / "star_schema.sql").read_text(
            encoding="utf-8"
        )
        with sqlite3.connect(":memory:") as conn:
            conn.executescript(ddl)

            for table, key in (
                ("dim_lokasi", "id_lokasi"),
                ("dim_spesifikasi_kamar", "id_spesifikasi"),
                ("dim_fasilitas_aturan", "id_aturan"),
                ("dim_kontrak_sewa", "id_kontrak"),
                ("fact_sewa_kos", "id_kost"),
            ):
                table_info = {
                    row[1]: (row[3], row[5])
                    for row in conn.execute(f"PRAGMA table_info({table})")
                }
                self.assertEqual(table_info[key], (1, 1))

            fact_fks = conn.execute(
                "PRAGMA foreign_key_list(fact_sewa_kos)"
            ).fetchall()
            self.assertEqual(len(fact_fks), 4)
            self.assertTrue(
                conn.execute(
                    "SELECT 1 FROM sqlite_master "
                    "WHERE type='view' AND name='vw_mart_kos_lengkap'"
                ).fetchone()
            )
            index_names = {
                row[0]
                for row in conn.execute(
                    "SELECT name FROM sqlite_master "
                    "WHERE type='index' AND name NOT LIKE 'sqlite_%'"
                )
            }
            self.assertIn("idx_fact_id_lokasi", index_names)
            self.assertIn("idx_fact_id_spesifikasi", index_names)
            self.assertIn("idx_fact_id_aturan", index_names)
            self.assertIn("idx_fact_id_kontrak", index_names)

    def test_ddl_accepts_current_canonical_data(self):
        ddl = (BASE_DIR / "warehouse" / "ddl" / "star_schema.sql").read_text(
            encoding="utf-8"
        )
        source_db = BASE_DIR / "data" / "tobakost_survey_warehouse.db"

        with closing(sqlite3.connect(f"file:{source_db}?mode=ro", uri=True)) as source:
            with closing(sqlite3.connect(":memory:")) as conn:
                conn.execute("PRAGMA foreign_keys = ON")
                conn.executescript(ddl)
                for table in (
                    "dim_lokasi",
                    "dim_spesifikasi_kamar",
                    "dim_fasilitas_aturan",
                    "dim_kontrak_sewa",
                    "fact_sewa_kos",
                ):
                    frame = pd.read_sql(f"SELECT * FROM {table}", source)
                    frame.to_sql(table, conn, index=False, if_exists="append")

                self.assertEqual(conn.execute("PRAGMA foreign_key_check").fetchall(), [])
                self.assertEqual(
                    conn.execute("PRAGMA integrity_check").fetchone()[0], "ok"
                )

    def test_run_etl_star_schema_delegates_to_active_survey_pipeline(self):
        expected = {"status": "ok", "fact_rows": 557, "model_ready": 523}
        with (
            patch.dict("os.environ", {}, clear=True),
            patch("etl.run_survey_star_schema.run_full_pipeline", return_value=expected) as mock_pipeline,
        ):
            result = run_etl_star_schema.run_etl()

        mock_pipeline.assert_called_once()
        self.assertEqual(result, expected)

    def test_build_survey_warehouse_updates_quality_report_etl_execution_log(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            staging_path = root / "survey_clean_v1.csv"
            db_path = root / "tobakost_survey_warehouse.db"
            active_db_path = root / "tobakost_warehouse.db"
            report_path = root / "survey_quality_v1.json"

            pd.DataFrame([
                {
                    "accepted_for_analysis": 1,
                    "model_ready": 1,
                    "nama_kost": "Kos Test",
                    "kecamatan": "Laguboti",
                    "desa_kelurahan": "Sitoluama",
                    "tujuan_utama": "Kampus IT Del",
                    "dekat_tempat_makan": "Sangat Dekat",
                    "luas_kamar_m2": 12.0,
                    "jumlah_lantai": 1,
                    "kategori_lantai": "1",
                    "tipe_kamar_mandi": "dalam",
                    "kelengkapan_kamar_mandi": "Shower",
                    "ac": 0,
                    "fasilitas_kamar": "Kasur, Lemari",
                    "ada_dipan": 1,
                    "ada_kasur": 1,
                    "ada_lemari": 1,
                    "ada_meja_belajar": 1,
                    "ada_tv": 0,
                    "ada_cermin": 0,
                    "ada_kulkas_pribadi": 0,
                    "ada_ventilasi": 1,
                    "ada_gorden": 1,
                    "ada_rak_sepatu": 0,
                    "ada_gantungan_baju": 1,
                    "is_kamar_kosong": 0,
                    "kloset_duduk": 0,
                    "ada_shower": 1,
                    "ada_water_heater": 0,
                    "kategori_penghuni": "Putra",
                    "status_penyewa": "Mahasiswa",
                    "sumber_air": "Air PDAM",
                    "wifi": "Ada",
                    "fasilitas_dapur": "Dapur Bersama",
                    "fasilitas_cuci_jemur": "Area Jemuran",
                    "lahan_parkir": "Motor Saja",
                    "keamanan_kos": "CCTV",
                    "aturan_jam_malam": "Bebas 24 Jam",
                    "kapasitas_kamar": "1 orang",
                    "listrik_termasuk": 0,
                    "periode_sewa": "bulanan",
                    "sewa_tahunan": 0,
                    "skema_listrik": "Token Mandiri",
                    "status_harga": "Masih berlaku",
                    "harga_masih_berlaku": 1,
                    "kos_aktif": 1,
                    "klasifikasi_jarak_pasar_minimarket": "Dekat (501 - 1000 m)",
                    "klasifikasi_jarak_fasilitas_kesehatan": "Sedang (1001 - 3000 m)",
                    "klasifikasi_jarak_tempat_ibadah": "Sangat Dekat (<= 500 m)",
                    "klasifikasi_jarak_laundry": "Sangat Dekat (<= 500 m)",
                    "klasifikasi_jarak_pusat_kota": "Sedang (1001 - 3000 m)",
                    "area_tempat_makan": "Sangat Dekat",
                    "biaya_tambahan_rp": 0,
                    "exact_duplicate": 0,
                    "duplicate_logis": 0,
                    "harga_sewa": 700000,
                    "harga_bulanan_norm": 700000,
                    "jarak_kampus_sekolah_tempatkerja_m": 400.0,
                    "jarak_pasar_minimarket_m": 600.0,
                    "jarak_fasilitas_kesehatan_m": 1200.0,
                    "jarak_laundry_m": 300.0,
                    "jarak_tempat_ibadah_m": 450.0,
                    "jarak_pusat_kota_m": 1500.0,
                    "jarak_jalan_raya_m": 100.0,
                    "klasifikasi_jarak_kampus_sekolah_tempatkerja": "Sangat Dekat (<= 500 m)",
                    "klasifikasi_jarak_jalan_raya": "Sangat Dekat (<= 500 m)",
                    "parkir_mobil": 0,
                    "dapur_pribadi": 0,
                    "dapur_bersama": 1,
                    "ada_penjaga": 0,
                    "ada_cctv": 1,
                    "bebas_24_jam": 1,
                    "jumlah_fasilitas": 8,
                    "price_anomaly_iqr": 0,
                }
            ]).to_csv(staging_path, index=False)

            report_path.write_text(
                json.dumps({"raw_rows": 1, "etl_execution": {"status": "ok", "steps": []}}),
                encoding="utf-8",
            )

            with (
                patch.object(run_survey_star_schema, "STAGING_PATH", staging_path),
                patch.object(run_survey_star_schema, "DB_PATH", db_path),
                patch.object(run_survey_star_schema, "REPORT_PATH", report_path),
            ):
                summary = run_survey_star_schema.build_survey_warehouse(refresh_staging=False)

            self.assertEqual(summary["status"], "ok")
            self.assertEqual(summary["fact_rows"], 1)
            self.assertTrue(db_path.is_file())
            self.assertFalse(active_db_path.exists())

            with closing(sqlite3.connect(db_path)) as conn:
                self.assertEqual(
                    conn.execute("PRAGMA integrity_check").fetchone()[0], "ok"
                )
                self.assertEqual(conn.execute("PRAGMA foreign_key_check").fetchall(), [])
                fact_info = {
                    row[1]: (row[3], row[5])
                    for row in conn.execute("PRAGMA table_info(fact_sewa_kos)")
                }
                self.assertEqual(fact_info["id_kost"], (1, 1))
                self.assertEqual(
                    len(conn.execute("PRAGMA foreign_key_list(fact_sewa_kos)").fetchall()),
                    4,
                )
                self.assertEqual(
                    conn.execute(
                        "SELECT COUNT(*) FROM fact_sewa_kos "
                        "WHERE accepted_for_analysis = 1"
                    ).fetchone()[0],
                    1,
                )

            updated = json.loads(report_path.read_text(encoding="utf-8"))
            self.assertIn("warehouse_updated_at_utc", updated["etl_execution"])
            step_names = [s["step"] for s in updated["etl_execution"]["steps"]]
            self.assertIn("build_star_schema", step_names)

    def test_api_insert_uses_existing_canonical_contract_id(self):
        from backend.api import http as api

        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "warehouse.db"
            ddl = (BASE_DIR / "warehouse" / "ddl" / "star_schema.sql").read_text(
                encoding="utf-8"
            )
            with closing(sqlite3.connect(db_path)) as conn:
                conn.executescript(ddl)
                conn.execute(
                    "INSERT INTO dim_lokasi "
                    "(id_lokasi, kecamatan, desa_kelurahan) "
                    "VALUES ('LOK_001', 'Laguboti', 'Sitoluama')"
                )
                conn.execute(
                    "INSERT INTO dim_spesifikasi_kamar "
                    "(id_spesifikasi, tipe_kamar_mandi, ac_non_ac, jenis_kos) "
                    "VALUES ('SPK_001', 'dalam', 'ac', 'ekonomi')"
                )
                conn.execute(
                    "INSERT INTO dim_fasilitas_aturan "
                    "(id_aturan, wifi_non_wifi) VALUES ('ATR_001', 'wifi')"
                )
                conn.execute(
                    "INSERT INTO dim_kontrak_sewa "
                    "(id_kontrak, sewa_tahunan, is_tahunan, faktor_konversi_bulanan) "
                    "VALUES ('KTK_001', 0, 0, 1)"
                )
                conn.commit()

            def connect():
                connection = sqlite3.connect(db_path)
                connection.execute("PRAGMA foreign_keys = ON")
                return connection

            with (
                patch.object(api, "ensure_database"),
                patch.object(api, "connect", side_effect=connect),
            ):
                result = api.insert_new_kos_to_dw(
                    {
                        "nama_kost": "Kos Test",
                        "kecamatan": "Laguboti",
                        "desa_kelurahan": "Sitoluama",
                        "km_dalam": 1,
                        "is_ac": 1,
                        "is_wifi": 1,
                    }
                )

            self.assertEqual(result["status"], "ok")
            with closing(sqlite3.connect(db_path)) as conn:
                row = conn.execute(
                    "SELECT id_kontrak, accepted_for_analysis, model_ready "
                    "FROM fact_sewa_kos WHERE id_kost = 'TOBA_001'"
                ).fetchone()
            self.assertEqual(row, ("KTK_001", 1, 0))


if __name__ == "__main__":
    unittest.main()
