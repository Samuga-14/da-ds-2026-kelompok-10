import json
import sqlite3
import tempfile
import threading
import unittest
from collections import Counter
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from unittest import mock

import pandas as pd

from backend.api import http as server


class ActiveAcceptedDataApiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.httpd = server.HTTPServer(
            ("127.0.0.1", 0),
            server.PaketARequestHandler,
        )
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()
        cls.url = f"http://127.0.0.1:{cls.httpd.server_port}/api/issue44/data"
        cls.analytics_url = f"http://127.0.0.1:{cls.httpd.server_port}/api/data"

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()
        cls.thread.join()

    def get_active_data(self, headers=None):
        req = Request(self.url, headers=headers or {})
        try:
            with urlopen(req) as response:
                return response.status, json.loads(response.read())
        except HTTPError as error:
            return error.code, json.loads(error.read())

    def test_analytics_endpoint_loads_with_the_active_staging_csv(self):
        try:
            with urlopen(self.analytics_url) as response:
                status, payload = response.status, json.loads(response.read())
        except HTTPError as error:
            status, payload = error.code, json.loads(error.read())

        self.assertEqual(status, 200, payload)
        self.assertEqual(payload["status"], "ok")
        self.assertEqual(payload["total_records"], 557)
        self.assertEqual(payload["survey_eda"]["quality"]["accepted_rows"], 557)

    def test_staging_reader_supports_semicolon_delimited_csv(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "staging.csv"
            path.write_text(
                "accepted_for_analysis;harga_bulanan_norm\n1;500000\n",
                encoding="utf-8",
            )

            staging = server._read_survey_staging_csv(path)

        self.assertEqual(staging.loc[0, "accepted_for_analysis"], 1)
        self.assertEqual(staging.loc[0, "harga_bulanan_norm"], 500000)

    def test_endpoint_returns_the_complete_active_accepted_cohort(self):
        status, payload = self.get_active_data()

        self.assertEqual(status, 200)
        self.assertEqual(payload["privacy_mode"], "public_aggregate_only")
        self.assertTrue(payload["row_access_restricted"])
        self.assertEqual(payload["dataset_id"], "survey_clean_v1")
        self.assertEqual(payload["source_raw_file"], "SurveyKosTobaNew.csv")
        self.assertEqual(payload["raw_rows"], 594)
        self.assertEqual(payload["staging_rows"], 569)
        self.assertEqual(payload["accepted_rows"], 557)
        self.assertEqual(payload["rejected_rows"], 12)
        self.assertEqual(payload["records"], [])

        with mock.patch.object(server, "ALLOW_PUBLIC_ROW_DATA", True):
            opt_status, opt_payload = self.get_active_data()
        self.assertEqual(opt_status, 200)
        self.assertEqual(opt_payload["privacy_mode"], "public_redacted")
        self.assertFalse(opt_payload["row_access_restricted"])
        self.assertEqual(len(opt_payload["records"]), 557)
        self.assertTrue(all(row["accepted_for_analysis"] == 1 for row in opt_payload["records"]))
        self.assertEqual(len({row["id_kost"] for row in opt_payload["records"]}), 557)
        self.assertEqual(len({row["kode_unit_kos"] for row in opt_payload["records"]}), 557)
        self.assertTrue(all(row["harga_bulanan_norm"] > 0 for row in opt_payload["records"]))

    def test_staging_manifest_acceptance_and_rejections_match(self):
        manifest_path = Path(server.SURVEY_QUALITY_PATH)
        staging_path = Path(server.SURVEY_STAGING_PATH)
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        raw_name = Path(manifest["raw_path"]).name
        raw_path = Path(server.BASE_DIR) / "data" / "raw" / raw_name
        raw = pd.read_csv(raw_path)
        staging = pd.read_csv(staging_path, sep=None, engine="python")
        accepted = pd.to_numeric(staging["accepted_for_analysis"]).eq(1)
        rejected = pd.to_numeric(staging["accepted_for_analysis"]).eq(0)

        self.assertEqual(raw_name, "SurveyKosTobaNew.csv")
        self.assertEqual(len(raw), manifest["raw_rows"])
        self.assertEqual(len(raw), 594)
        self.assertEqual(len(raw.columns), manifest["raw_columns"])
        self.assertEqual(len(raw.columns), 35)
        self.assertEqual(len(staging), manifest["staging_rows"])
        self.assertEqual(len(staging), 569)
        self.assertEqual(len(staging.columns), manifest["staging_columns"])
        self.assertEqual(len(staging.columns), 109)
        self.assertEqual(int(accepted.sum()), manifest["accepted_for_analysis"])
        self.assertEqual(int(accepted.sum()), 557)
        self.assertEqual(int(rejected.sum()), 12)
        self.assertTrue(staging.loc[rejected, "rejection_reason"].astype(str).str.strip().ne("").all())
        self.assertEqual(int(staging["exact_duplicate"].sum()), 0)
        self.assertEqual(int(staging["duplicate_logis"].sum()), 0)
        self.assertEqual(manifest["exact_duplicates"], 0)
        self.assertEqual(manifest["logical_duplicate_rows"], 0)
        self.assertEqual(int(staging["model_ready"].sum()), 523)

    def test_warehouse_records_match_accepted_staging_rows_without_duplicates(self):
        with mock.patch.object(server, "ALLOW_PUBLIC_ROW_DATA", True):
            status, payload = self.get_active_data()
        self.assertEqual(status, 200)
        self.assertEqual(payload["privacy_mode"], "public_redacted")
        staging = pd.read_csv(server.SURVEY_STAGING_PATH, sep=None, engine="python")
        accepted = staging.loc[staging["accepted_for_analysis"].eq(1)]
        records = pd.DataFrame(payload["records"])
        public_fields = [
            "kecamatan",
            "desa_kelurahan",
            "harga_bulanan_norm",
            "luas_kamar_m2",
            "kategori_lantai",
            "kategori_penghuni",
            "tipe_kamar_mandi",
            "periode_sewa",
        ]
        staging_signatures = accepted[public_fields].fillna("").astype(str)
        api_signatures = records[public_fields].fillna("").astype(str)
        def signature_counts(frame):
            return Counter(map(tuple, frame.to_numpy()))

        self.assertEqual(signature_counts(staging_signatures), signature_counts(api_signatures))
        self.assertTrue(records["id_kost"].astype(str).str.startswith("PUB_").all())

        with mock.patch.object(server, "ADMIN_API_KEY", "audit-key-issue44"):
            admin_status, admin_payload = self.get_active_data(
                headers={"X-API-Key": "audit-key-issue44"}
            )
        self.assertEqual(admin_status, 200)
        self.assertEqual(admin_payload["privacy_mode"], "authorized_admin")
        admin_records = pd.DataFrame(admin_payload["records"])
        full_fields = ["nama_kost", *public_fields]
        self.assertEqual(
            signature_counts(accepted[full_fields].fillna("").astype(str)),
            signature_counts(admin_records[full_fields].fillna("").astype(str)),
        )

        conn = sqlite3.connect(server.DB_PATH)
        try:
            counts = conn.execute(
                """
                SELECT COUNT(*),
                       SUM(CASE WHEN accepted_for_analysis = 1 THEN 1 ELSE 0 END),
                       SUM(CASE WHEN accepted_for_analysis = 0 THEN 1 ELSE 0 END),
                       COUNT(DISTINCT id_kost),
                       COUNT(DISTINCT kode_unit_kos)
                FROM fact_sewa_kos
                """
            ).fetchone()
        finally:
            conn.close()
        self.assertEqual(counts, (557, 557, 0, 557, 557))


if __name__ == "__main__":
    unittest.main()
