import json
import tempfile
import threading
import unittest
from http.server import HTTPServer
from pathlib import Path
from unittest import mock
from urllib.error import HTTPError
from urllib.request import Request, urlopen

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

    def test_public_analytics_api_returns_aggregate_only_holdout_without_individual_rows(self):
        status, payload = self._get_json("/api/data")
        self.assertEqual(status, 200)
        self.assertEqual(payload["status"], "ok")
        self.assertIsNone(payload["evaluation_error"])

        evaluation = payload["evaluation"]
        self.assertIsNotNone(evaluation)
        self.assertEqual(evaluation["scope"], "holdout_only")
        self.assertEqual(evaluation["privacy_mode"], "aggregate_public")
        self.assertTrue(evaluation["individual_access_restricted"])
        self.assertEqual(evaluation["n_test"], 105)
        self.assertEqual(evaluation["best_algorithm"], payload["best_algorithm"])
        self.assertNotIn("by_model", evaluation)

        serialized = json.dumps(evaluation)
        self.assertNotIn("TEST_001", serialized)
        self.assertNotIn("nama_kost", serialized)
        self.assertNotIn("id_kost", serialized)

        aggregates = evaluation["aggregates_by_model"]
        self.assertEqual(set(aggregates), {OLS, RIDGE, RF, GB})
        winner_agg = aggregates[evaluation["best_algorithm"]]
        self.assertEqual(winner_agg["n_test"], 105)

        bins = winner_agg["actual_vs_pred_bins"]
        self.assertGreaterEqual(len(bins), 5)
        self.assertEqual(sum(b["n"] for b in bins), 105)
        for item in bins:
            self.assertGreaterEqual(item["n"], evaluation["min_bin_size"])
            self.assertGreaterEqual(item["n"], 5)
            self.assertIn("actual_mean_rp", item)
            self.assertIn("predicted_mean_rp", item)
            self.assertIn("residual_mean_rp", item)
            self.assertIn("abs_error_mean_rp", item)

        summary = winner_agg["residual_summary"]
        self.assertNotIn("min_rp", summary)
        self.assertNotIn("max_rp", summary)
        self.assertIn("median_rp", summary)
        self.assertIn("iqr_rp", summary)
        self.assertIn("mae_rp", summary)

        protocol = payload["evaluation_protocol"]
        self.assertEqual(protocol["n_rows"], 523)
        self.assertEqual(protocol["n_train"], 418)
        self.assertEqual(protocol["n_test"], 105)
        self.assertEqual(protocol["selection"], "minimum_mean_training_cv_mae")

    def test_individual_holdout_endpoint_requires_admin_permission(self):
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

            status, body = self._get_json(
                "/api/evaluation/holdout",
                headers={"X-API-Key": "rahasia-audit-111"},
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
