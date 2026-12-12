import json
import tempfile
import threading
import unittest
from http.server import HTTPServer
from pathlib import Path
from unittest import mock
from urllib.request import urlopen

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

    def test_analytics_api_returns_verified_holdout_only_evaluation_without_pii(self):
        with urlopen(f"{self.base_url}/api/data") as response:
            self.assertEqual(response.status, 200)
            payload = json.loads(response.read())

        self.assertEqual(payload["status"], "ok")
        self.assertIsNone(payload["evaluation_error"])
        evaluation = payload["evaluation"]
        self.assertIsNotNone(evaluation)
        self.assertEqual(evaluation["scope"], "holdout_only")
        self.assertEqual(evaluation["n_test"], 105)
        self.assertEqual(evaluation["best_algorithm"], payload["best_algorithm"])
        self.assertEqual(set(evaluation["by_model"]), {OLS, RIDGE, RF, GB})

        winner_rows = evaluation["by_model"][evaluation["best_algorithm"]]
        self.assertEqual(len(winner_rows), 105)
        self.assertEqual(winner_rows[0]["case"], "TEST_001")
        self.assertEqual(winner_rows[-1]["case"], "TEST_105")
        for row in winner_rows:
            self.assertEqual(
                set(row.keys()),
                {"case", "actual_rp", "predicted_rp", "residual_rp"},
            )
            self.assertNotIn("nama_kost", row)
            self.assertNotIn("id_kost", row)

        protocol = payload["evaluation_protocol"]
        self.assertEqual(protocol["n_rows"], 523)
        self.assertEqual(protocol["n_train"], 418)
        self.assertEqual(protocol["n_test"], 105)
        self.assertEqual(protocol["selection"], "minimum_mean_training_cv_mae")

    def test_degraded_evaluation_when_holdout_artifact_missing_never_falls_back(self):
        manifest = server.read_model_manifest()
        bad_manifest = dict(manifest, holdout_artifact="models/artifacts/missing_holdout.csv")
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
