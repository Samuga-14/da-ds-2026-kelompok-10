import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from etl import run_etl_star_schema, run_survey_star_schema


class EtlPipelineAutomationTests(unittest.TestCase):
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
                patch.object(run_survey_star_schema, "ACTIVE_DB_PATH", active_db_path),
                patch.object(run_survey_star_schema, "REPORT_PATH", report_path),
            ):
                summary = run_survey_star_schema.build_survey_warehouse(refresh_staging=False)

            self.assertEqual(summary["status"], "ok")
            self.assertEqual(summary["fact_rows"], 1)
            self.assertTrue(db_path.is_file())
            self.assertTrue(active_db_path.is_file())
            updated = json.loads(report_path.read_text(encoding="utf-8"))
            self.assertIn("warehouse_updated_at_utc", updated["etl_execution"])
            step_names = [s["step"] for s in updated["etl_execution"]["steps"]]
            self.assertIn("build_star_schema", step_names)


if __name__ == "__main__":
    unittest.main()
