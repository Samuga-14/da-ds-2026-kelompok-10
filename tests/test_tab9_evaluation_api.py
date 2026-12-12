import json
import sqlite3
import tempfile
import threading
import unittest
from http.server import HTTPServer
from pathlib import Path
from unittest import mock
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import pandas as pd

from backend.api import http as server
from models.train_grouped_candidate import GB, OLS, RF, RIDGE


class Tab9HoldoutEvaluationApiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.httpd = HTTPServer(("127.0.0.1", 0), server.PaketARequestHandler)
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()
        cls.base_url = f"http://127.0.0.1:{cls.httpd.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()
        cls.thread.join()

    def _get_json(self, path, headers=None):
        req = Request(f"{self.base_url}{path}", headers=headers or {})
        try:
            with urlopen(req) as response:
                return response.status, json.loads(response.read())
        except HTTPError as error:
            return error.code, json.loads(error.read())

    def test_default_public_api_is_aggregate_only_with_zero_unit_rows_and_no_order_stats(self):
        with mock.patch.object(server, "ALLOW_PUBLIC_ROW_DATA", False):
            status, payload = self._get_json("/api/data")
            status_i44, i44_payload = self._get_json("/api/issue44/data")
            status_wh, wh_payload = self._get_json("/api/warehouse?table=fact_sewa_kos")

        self.assertEqual((status, status_i44, status_wh), (200, 200, 200))
        self.assertEqual(payload["status"], "ok")
        self.assertEqual(payload["privacy_mode"], "public_aggregate_only")
        self.assertTrue(payload["row_access_restricted"])
        self.assertEqual(payload["total_records"], 557)
        self.assertEqual(payload["records"], [])
        for tbl_info in payload["star_schema"].values():
            self.assertEqual(tbl_info["rows"], [])
            self.assertTrue(
                set(tbl_info["columns"]).isdisjoint(server._PUBLIC_WAREHOUSE_STRIPPED_COLUMNS)
            )

        self.assertEqual(i44_payload["privacy_mode"], "public_aggregate_only")
        self.assertTrue(i44_payload["row_access_restricted"])
        self.assertEqual(i44_payload["accepted_rows"], 557)
        self.assertEqual(i44_payload["records"], [])

        self.assertEqual(wh_payload["privacy_mode"], "public_schema_only")
        self.assertTrue(wh_payload["row_access_restricted"])
        self.assertEqual(wh_payload["total_rows"], 557)
        self.assertEqual(wh_payload["rows"], [])
        self.assertTrue(
            set(wh_payload["columns"]).isdisjoint(server._PUBLIC_WAREHOUSE_STRIPPED_COLUMNS)
        )

        # Verify zero holdout IDs or kos names appear anywhere in default public responses.
        split_df = pd.read_csv(server.GROUPED_SPLIT_PATH, dtype={"id_kost": str})
        holdout_ids = set(split_df.loc[split_df["bagian"].eq("test"), "id_kost"])
        with sqlite3.connect(server.DB_PATH) as conn:
            raw_names = {
                name
                for (name,) in conn.execute(
                    "SELECT nama_kost FROM fact_sewa_kos WHERE accepted_for_analysis = 1"
                ).fetchall()
                if name and len(str(name).strip()) >= 4
            }
        combined_public = json.dumps(
            {"data": payload, "issue44": i44_payload, "warehouse": wh_payload}
        )
        for ident in holdout_ids:
            self.assertNotIn(ident, combined_public)
        self.assertNotIn("TEST_001", combined_public)
        for sample_name in list(raw_names)[:25]:
            self.assertNotIn(sample_name, combined_public)

        # Verify survey_eda exposes only binned/distribution aggregates (zero 557-unit arrays).
        survey_eda = payload["survey_eda"]
        self.assertEqual(survey_eda["privacy_mode"], "aggregate_public")
        self.assertNotIn("area_scatter", survey_eda)
        self.assertNotIn("prices", survey_eda["outlier"])
        self.assertEqual(len(survey_eda["area_price_bins"]), 12)
        self.assertEqual(sum(b["n"] for b in survey_eda["area_price_bins"]), 557)
        for item in survey_eda["area_price_bins"]:
            self.assertGreaterEqual(item["n"], 20)
            self.assertEqual(item["price_mean_rp"] % 5000, 0)
        for rp_key in ("q1_rp", "median_rp", "q3_rp", "lower_fence_rp", "upper_fence_rp"):
            self.assertEqual(survey_eda["outlier"][rp_key] % 5000, 0)

        # Recursive guard: no array anywhere in default public /api/data may carry per-unit lengths (>= 100).
        def assert_no_unit_arrays(node, path="root"):
            if isinstance(node, dict):
                for key, val in node.items():
                    assert_no_unit_arrays(val, f"{path}.{key}")
            elif isinstance(node, list):
                self.assertLess(
                    len(node),
                    100,
                    f"Per-unit list leaked in public payload at {path} (len={len(node)})",
                )
                for idx, val in enumerate(node):
                    assert_no_unit_arrays(val, f"{path}[{idx}]")

        assert_no_unit_arrays(payload)

        # Verify coarsened aggregate-only holdout evaluation remains available publicly.
        self.assertIsNone(payload["evaluation_error"])
        evaluation = payload["evaluation"]
        self.assertIsNotNone(evaluation)
        self.assertEqual(evaluation["scope"], "holdout_only")
        self.assertEqual(evaluation["privacy_mode"], "aggregate_public")
        self.assertTrue(evaluation["individual_access_restricted"])
        self.assertEqual(evaluation["min_bin_size"], 10)
        self.assertEqual(evaluation["coarsen_rp_step"], 5000)
        self.assertEqual(evaluation["n_test"], 105)
        self.assertEqual(evaluation["best_algorithm"], payload["best_algorithm"])
        self.assertNotIn("by_model", evaluation)

        aggregates = evaluation["aggregates_by_model"]
        self.assertEqual(set(aggregates), {OLS, RIDGE, RF, GB})
        winner_agg = aggregates[evaluation["best_algorithm"]]
        self.assertEqual(winner_agg["n_test"], 105)

        bins = winner_agg["actual_vs_pred_bins"]
        self.assertEqual(len(bins), 10)
        self.assertEqual(sum(b["n"] for b in bins), 105)
        for item in bins:
            self.assertGreaterEqual(item["n"], 10)
            self.assertNotIn("residual_median_rp", item)
            for rp_field in (
                "actual_mean_rp",
                "predicted_mean_rp",
                "residual_mean_rp",
                "abs_error_mean_rp",
            ):
                self.assertEqual(item[rp_field] % 5000, 0)

        summary = winner_agg["residual_summary"]
        for forbidden in (
            "min_rp",
            "max_rp",
            "median_rp",
            "q25_rp",
            "q75_rp",
            "iqr_rp",
            "abs_median_rp",
            "abs_p90_rp",
            "within_6pct_count",
            "underpredicted_count",
            "overpredicted_count",
        ):
            self.assertNotIn(forbidden, summary)
        for rp_field in ("mean_rp", "mae_rp", "rmse_rp"):
            self.assertEqual(summary[rp_field] % 5000, 0)

        protocol = payload["evaluation_protocol"]
        self.assertEqual(protocol["n_rows"], 523)
        self.assertEqual(protocol["n_train"], 418)
        self.assertEqual(protocol["n_test"], 105)
        self.assertEqual(protocol["selection"], "minimum_mean_training_cv_mae")

    def test_opt_in_public_row_mode_enforces_strict_allowlist_and_salted_ids(self):
        split_df = pd.read_csv(server.GROUPED_SPLIT_PATH, dtype={"id_kost": str})
        holdout_ids = set(split_df.loc[split_df["bagian"].eq("test"), "id_kost"])
        self.assertEqual(len(holdout_ids), 105)

        with sqlite3.connect(server.DB_PATH) as conn:
            raw_rows = conn.execute(
                "SELECT id_kost, nama_kost FROM fact_sewa_kos WHERE accepted_for_analysis = 1"
            ).fetchall()
        raw_names = {name for _, name in raw_rows if name and len(str(name).strip()) >= 4}

        with mock.patch.object(server, "ALLOW_PUBLIC_ROW_DATA", True):
            status_data, data_payload = self._get_json("/api/data")
            status_i44, i44_payload = self._get_json("/api/issue44/data")
            status_wh, wh_payload = self._get_json("/api/warehouse?table=fact_sewa_kos")
        self.assertEqual((status_data, status_i44, status_wh), (200, 200, 200))
        self.assertEqual(data_payload["privacy_mode"], "public_redacted")
        self.assertFalse(data_payload["row_access_restricted"])

        data_ids = {r["id_kost"] for r in data_payload["records"]}
        i44_ids = {r["id_kost"] for r in i44_payload["records"]}
        wh_ids = {r["id_kost"] for r in wh_payload["rows"]}
        star_ids = {
            r["id_kost"]
            for r in data_payload["star_schema"]["fact_sewa_kos"]["rows"]
        }
        self.assertTrue(data_ids.isdisjoint(holdout_ids))
        self.assertTrue(i44_ids.isdisjoint(holdout_ids))
        self.assertTrue(wh_ids.isdisjoint(holdout_ids))
        self.assertTrue(star_ids.isdisjoint(holdout_ids))
        self.assertEqual(len(data_ids), 557)
        self.assertEqual(data_ids, i44_ids)

        forbidden_linking = (
            "pred_gb",
            "pred_ols",
            "pred_ridge",
            "selisih_rp",
            "abs_error",
            "source_url",
            "latitude",
            "longitude",
            "id_lokasi",
            "id_spesifikasi",
            "id_aturan",
            "id_kontrak",
            "harga_sewa",
            "biaya_tambahan_rp",
            "nama_tempat_krusial",
            "tujuan_utama",
            "model_ready",
            "price_anomaly_iqr",
            "duplicate_logis",
            "exact_duplicate",
        )
        for record in data_payload["records"]:
            self.assertNotIn(record["nama_kost"], raw_names)
            self.assertTrue(set(record).issubset(server._PUBLIC_ANALYTICS_RECORD_COLUMNS))
            for forbidden_col in forbidden_linking:
                self.assertNotIn(forbidden_col, record)
            self.assertEqual(record["pred_rf"] % 5000, 0)
        for record in i44_payload["records"]:
            self.assertNotIn(record["nama_kost"], raw_names)
            self.assertTrue(set(record).issubset(server._PUBLIC_ISSUE44_RECORD_COLUMNS))
            for forbidden_col in forbidden_linking:
                self.assertNotIn(forbidden_col, record)
        self.assertTrue(
            set(wh_payload["columns"]).isdisjoint(server._PUBLIC_WAREHOUSE_STRIPPED_COLUMNS)
        )
        for row in wh_payload["rows"]:
            self.assertNotIn(row["nama_kost"], raw_names)
            self.assertTrue(set(row).isdisjoint(server._PUBLIC_WAREHOUSE_STRIPPED_COLUMNS))

    def test_individual_holdout_and_unredacted_audit_endpoints_require_admin_permission(self):
        with mock.patch.object(server, "ADMIN_API_KEY", ""):
            status, body = self._get_json("/api/evaluation/holdout")
            self.assertEqual(status, 503)
            self.assertEqual(body["status"], "error")

        with mock.patch.object(server, "ADMIN_API_KEY", "rahasia-audit-111"):
            status, body = self._get_json("/api/evaluation/holdout")
            self.assertEqual(status, 401)
            self.assertEqual(body["status"], "error")

            status, body = self._get_json(
                "/api/evaluation/holdout", headers={"X-API-Key": "salah"}
            )
            self.assertEqual(status, 401)

            admin_headers = {"X-API-Key": "rahasia-audit-111"}
            status, body = self._get_json(
                "/api/evaluation/holdout", headers=admin_headers
            )
            self.assertEqual(status, 200)
            self.assertEqual(body["status"], "ok")
            evaluation = body["evaluation"]
            self.assertEqual(evaluation["privacy_mode"], "individual_authorized")
            self.assertFalse(evaluation["individual_access_restricted"])
            winner_rows = evaluation["by_model"][evaluation["best_algorithm"]]
            self.assertEqual(len(winner_rows), 105)
            self.assertEqual(winner_rows[0]["case"], "TEST_001")
            self.assertNotIn("nama_kost", winner_rows[0])
            self.assertNotIn("id_kost", winner_rows[0])

            status_data, data_admin = self._get_json("/api/data", headers=admin_headers)
            self.assertEqual(status_data, 200)
            self.assertEqual(data_admin["privacy_mode"], "authorized_admin")
            self.assertFalse(data_admin["row_access_restricted"])
            self.assertEqual(len(data_admin["records"]), 557)
            self.assertEqual(data_admin["survey_eda"]["privacy_mode"], "authorized_admin")
            self.assertEqual(len(data_admin["survey_eda"]["area_scatter"]), 557)
            self.assertEqual(len(data_admin["survey_eda"]["outlier"]["prices"]), 557)

            status_wh, wh_admin = self._get_json(
                "/api/warehouse?table=fact_sewa_kos", headers=admin_headers
            )
            self.assertEqual(status_wh, 200)
            self.assertEqual(wh_admin["privacy_mode"], "authorized_admin")
            self.assertTrue(
                any(str(r["id_kost"]).startswith("KOST_") for r in wh_admin["rows"])
            )

    def test_degraded_evaluation_when_holdout_artifact_missing_never_falls_back(self):
        manifest = server.read_model_manifest()
        bad_manifest = dict(
            manifest, holdout_artifact="models/artifacts/missing_holdout.csv"
        )
        evaluation, error = server._build_holdout_evaluation(bad_manifest)
        self.assertIsNone(evaluation)
        self.assertTrue(error)
        self.assertIn("tidak ditemukan", error)

    def test_degraded_evaluation_when_holdout_hash_mismatches(self):
        manifest = server.read_model_manifest()
        tampered = dict(manifest, holdout_sha256="0" * 64)
        evaluation, error = server._build_holdout_evaluation(tampered)
        self.assertIsNone(evaluation)
        self.assertIn("hash mismatch", error.lower())

    def test_degraded_evaluation_when_split_file_missing(self):
        manifest = server.read_model_manifest()
        with tempfile.TemporaryDirectory() as tmp:
            missing_split = str(Path(tmp) / "missing_split.csv")
            with mock.patch.object(server, "GROUPED_SPLIT_PATH", missing_split):
                evaluation, error = server._build_holdout_evaluation(manifest)
        self.assertIsNone(evaluation)
        self.assertIn("tidak ditemukan", error)

    def test_model_evaluation_helper_script_is_served_publicly(self):
        with urlopen(f"{self.base_url}/frontend/js/model_evaluation_helpers.js") as response:
            self.assertEqual(response.status, 200)
            body = response.read().decode("utf-8")
            self.assertIn("evaluationView", body)


if __name__ == "__main__":
    unittest.main()
