import json
import tempfile
import threading
import unittest
from http.server import HTTPServer
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from unittest import mock

import pandas as pd

from backend.api import http as server


class StaticFileSecurityTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp_dir = tempfile.TemporaryDirectory()
        cls.root = Path(cls.temp_dir.name)
        frontend = cls.root / "frontend"
        (frontend / "css").mkdir(parents=True)
        (frontend / "js" / "services").mkdir(parents=True)
        (frontend / "index.html").write_text("<html>frontend</html>", encoding="utf-8")
        (frontend / "css" / "app.css").write_text("body { color: black; }", encoding="utf-8")
        (frontend / "js" / "services" / "api.js").write_text("const api = true;", encoding="utf-8")
        (frontend / "js" / "app.js").write_text("const app = true;", encoding="utf-8")
        report_figures = cls.root / "reports" / "figures" / "issue-30"
        report_figures.mkdir(parents=True)
        (report_figures / "ringkasan_jarak_meter.json").write_text(
            json.dumps({
                "accepted_n": 557,
                "spearman_correlations": [],
                "tier_statistics": {"jarak": [
                    {"classification": "a", "n": 536, "median": 500_123, "q1": 450_123, "q3": 600_123, "min": 300_123},
                    {"classification": "b", "n": 20, "median": 700_123, "q1": 650_123, "q3": 750_123},
                    {"classification": "c", "n": 1, "median": 711_111, "q1": 711_111, "q3": 711_111},
                ]},
            }),
            encoding="utf-8",
        )
        (report_figures / "unpublished.png").write_bytes(b"not-public")

        sensitive_files = {
            "data/tobakost_warehouse.db": b"sqlite-secret",
            "data/raw/SurveyKosTobaNew.csv": b"survey-secret",
            "models/best_rf_model.pkl": b"model-secret",
            "backend/api/http.py": b"source-secret",
            "services/database.py": b"service-secret",
            "tests/test_prediction_api.py": b"test-secret",
            "etl/run_survey_star_schema.py": b"etl-secret",
            "docs/README.md": b"docs-secret",
            "server_config.py": b"config-secret",
            "requirements.txt": b"requirements-secret",
        }
        for relative_path, content in sensitive_files.items():
            path = cls.root / relative_path
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)

        cls.patches = [
            mock.patch.object(server, "BASE_DIR", str(cls.root)),
            mock.patch.object(server, "FRONTEND_HTML_PATH", str(frontend / "index.html")),
        ]
        for patcher in cls.patches:
            patcher.start()

        cls.httpd = HTTPServer(("127.0.0.1", 0), server.PaketARequestHandler)
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()
        cls.base_url = f"http://127.0.0.1:{cls.httpd.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()
        cls.thread.join()
        for patcher in reversed(cls.patches):
            patcher.stop()
        cls.temp_dir.cleanup()

    def request(self, path, method="GET", payload=None, api_key=None):
        data = None if payload is None else json.dumps(payload).encode("utf-8")
        headers = {} if data is None else {"Content-Type": "application/json"}
        if api_key is not None:
            headers["X-API-Key"] = api_key
        request = Request(
            self.base_url + path,
            data=data,
            headers=headers,
            method=method,
        )
        try:
            with urlopen(request) as response:
                return response.status, response.read(), response.headers
        except HTTPError as error:
            return error.code, error.read(), error.headers

    def test_homepage_and_index_are_served_from_frontend(self):
        for path in ("/", "/index.html"):
            with self.subTest(path=path):
                status, body, headers = self.request(path)
                self.assertEqual(status, 200)
                self.assertIn(b"<html>frontend</html>", body)
                self.assertEqual(headers.get_content_type(), "text/html")

    def test_head_homepage_returns_headers_without_error_or_body(self):
        status, body, headers = self.request("/", method="HEAD")
        self.assertEqual(status, 200)
        self.assertEqual(body, b"")
        self.assertEqual(headers.get_content_type(), "text/html")
        self.assertGreater(int(headers["Content-Length"]), 0)

    def test_required_css_and_javascript_assets_are_served(self):
        expected = {
            "/frontend/css/app.css": (b"body { color: black; }", "text/css"),
            "/frontend/js/services/api.js": (b"const api = true;", "text/javascript"),
            "/frontend/js/app.js": (b"const app = true;", "text/javascript"),
        }
        for path, (content, content_type) in expected.items():
            with self.subTest(path=path):
                status, body, headers = self.request(path)
                self.assertEqual(status, 200)
                self.assertIn(content, body)
                self.assertEqual(headers.get_content_type(), content_type)

    def test_distance_report_summary_is_served_as_json(self):
        path = "/reports/figures/issue-30/ringkasan_jarak_meter.json"
        with mock.patch.object(server, "ADMIN_API_KEY", "test-admin"):
            status, body, headers = self.request(path)
            admin_status, admin_body, _ = self.request(path, api_key="test-admin")
        self.assertEqual(status, 200)
        self.assertEqual(headers.get_content_type(), "application/json")
        self.assertEqual(headers.get("Cache-Control"), "no-store")
        report = json.loads(body)
        self.assertEqual(report["accepted_n"], 557)
        self.assertEqual(report["tier_statistics"]["jarak"], [
            {"classification": "a", "n": 536, "median": 500_000, "q1": 450_000, "q3": 600_000},
        ])
        self.assertEqual(admin_status, 200)
        self.assertEqual(len(json.loads(admin_body)["tier_statistics"]["jarak"]), 3)

    def test_unlisted_report_assets_are_not_served(self):
        status, _, _ = self.request("/reports/figures/issue-30/unpublished.png")
        self.assertEqual(status, 404)

    def test_sensitive_repository_files_are_not_served(self):
        paths = (
            "/data/tobakost_warehouse.db",
            "/data/raw/SurveyKosTobaNew.csv",
            "/models/best_rf_model.pkl",
            "/backend/api/http.py",
            "/services/database.py",
            "/tests/test_prediction_api.py",
            "/etl/run_survey_star_schema.py",
            "/docs/README.md",
            "/server_config.py",
            "/requirements.txt",
        )
        for path in paths:
            with self.subTest(path=path):
                status, body, _ = self.request(path)
                self.assertEqual(status, 404)
                self.assertNotIn(b"-secret", body)

    def test_path_traversal_is_not_served(self):
        paths = (
            "/../server_config.py",
            "/%2e%2e/server_config.py",
            "/frontend/../../server_config.py",
            "/%2e%2e%2fserver_config.py",
            "/%252e%252e%252fserver_config.py",
        )
        for path in paths:
            with self.subTest(path=path):
                status, body, _ = self.request(path)
                self.assertEqual(status, 404)
                self.assertNotIn(b"config-secret", body)

    def test_head_cannot_access_sensitive_files_or_traversal_paths(self):
        paths = (
            "/data/tobakost_warehouse.db",
            "/data/raw/SurveyKosTobaNew.csv",
            "/models/best_rf_model.pkl",
            "/server_config.py",
            "/../server_config.py",
            "/%2e%2e/server_config.py",
            "/frontend/../../server_config.py",
        )
        for path in paths:
            with self.subTest(path=path):
                status, body, _ = self.request(path, method="HEAD")
                self.assertEqual(status, 404)
                self.assertEqual(body, b"")

    def test_health_and_public_api_get_routes_remain_available(self):
        with (
            mock.patch.object(server, "_validate_database", return_value=3),
            mock.patch.object(
                server,
                "load_model_bundle",
                return_value={"sklearn_version": "test", "best_algorithm": "test-model"},
            ),
        ):
            status, body, _ = self.request("/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body)["status"], "ok")

        status, body, _ = self.request("/api/capabilities")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body)["status"], "ok")

        with mock.patch.object(server, "get_full_analytics_payload", return_value={"status": "ok"}):
            status, body, _ = self.request("/api/data")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body), {"status": "ok"})

        with mock.patch.object(server, "_public_price_summary", return_value={"status": "ok"}):
            status, body, _ = self.request("/api/summary")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body), {"status": "ok"})

    def test_health_returns_service_unavailable_when_database_fails(self):
        with (
            mock.patch.object(server, "_validate_database", side_effect=RuntimeError("database unavailable")),
            mock.patch.object(
                server,
                "load_model_bundle",
                return_value={"sklearn_version": "test", "best_algorithm": "test-model"},
            ),
        ):
            status, body, _ = self.request("/api/health")

        payload = json.loads(body)
        self.assertEqual(status, 503)
        self.assertEqual(payload["status"], "degraded")
        self.assertEqual(payload["database"], "error")
        self.assertEqual(payload["model"], "loaded")

    def test_health_returns_service_unavailable_when_model_fails(self):
        with (
            mock.patch.object(server, "_validate_database", return_value=3),
            mock.patch.object(
                server,
                "load_model_bundle",
                side_effect=server.ModelUnavailableError("model unavailable"),
            ),
        ):
            status, body, _ = self.request("/api/health")

        payload = json.loads(body)
        self.assertEqual(status, 503)
        self.assertEqual(payload["status"], "degraded")
        self.assertEqual(payload["database"], "connected")
        self.assertEqual(payload["model"], "error")

    def test_storytelling_and_warehouse_routes_remain_available(self):
        connection = mock.MagicMock()
        connection.__enter__.return_value = connection
        connection.__exit__.return_value = False
        with (
            mock.patch.object(server, "connection", return_value=connection),
            mock.patch.object(server.pd, "read_sql_query", return_value=pd.DataFrame()),
            mock.patch.object(
                server,
                "load_model_bundle",
                side_effect=server.ModelUnavailableError("test model unavailable"),
            ),
            mock.patch.object(server, "public_storytelling", return_value={"status": "ok"}),
        ):
            status, body, _ = self.request("/api/storytelling")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body), {"status": "ok"})

        connection.execute.return_value.fetchone.return_value = (1,)
        with (
            mock.patch.object(server, "connection", return_value=connection),
            mock.patch.object(server.pd, "read_sql_query", return_value=pd.DataFrame({"id": [1]})),
            mock.patch.object(server, "ensure_readable_object", side_effect=lambda name: name),
        ):
            status, body, _ = self.request("/api/warehouse?table=fact_sewa_kos")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body)["status"], "ok")

    def test_prediction_and_simulation_post_routes_remain_available(self):
        expected_prediction = {"status": "ok", "predicted_monthly_rp": 800000}
        with mock.patch.object(server, "predict_single_kos", return_value=expected_prediction):
            status, body, _ = self.request("/api/predict", method="POST", payload={})
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body), expected_prediction)

        expected_simulation = {"status": "ok", "predicted_monthly_rp": 850000}
        with mock.patch.object(server, "simulate_kos_facilities", return_value=expected_simulation):
            status, body, _ = self.request("/api/simulate", method="POST", payload={})
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body), expected_simulation)

    def test_admin_post_routes_remain_recognized_and_protected(self):
        paths = ("/api/kos", "/api/run-etl")
        with mock.patch.object(server, "ADMIN_API_KEY", ""):
            for path in ("/api/kos", "/api/run-etl"):
                with self.subTest(path=path):
                    status, body, _ = self.request(path, method="POST", payload={})
                    self.assertEqual(status, 503)
                    self.assertIn(b"admin", body)

        with mock.patch.object(server, "ADMIN_API_KEY", "test-admin-key"):
            for path in paths:
                for headers in ({}, {"X-API-Key": "wrong-key"}):
                    request = Request(
                        self.base_url + path,
                        data=b"{}",
                        headers={"Content-Type": "application/json", **headers},
                        method="POST",
                    )
                    with self.subTest(path=path, headers=headers):
                        try:
                            with urlopen(request) as response:
                                status, body = response.status, response.read()
                        except HTTPError as error:
                            status, body = error.code, error.read()
                        self.assertEqual(status, 401)
                        self.assertIn(b"API key", body)

            with mock.patch.object(
                server,
                "insert_new_kos_to_dw",
                return_value={"status": "ok", "created": True},
            ):
                request = Request(
                    self.base_url + "/api/kos",
                    data=b"{}",
                    headers={
                        "Content-Type": "application/json",
                        "X-API-Key": "test-admin-key",
                    },
                    method="POST",
                )
                with urlopen(request) as response:
                    self.assertEqual(response.status, 200)
                    self.assertEqual(json.loads(response.read())["status"], "ok")

            with (
                mock.patch.object(server.subprocess, "run") as subprocess_run,
                mock.patch.object(
                    server,
                    "load_model_bundle",
                    return_value={"best_algorithm": "test-model"},
                ),
                mock.patch.object(server, "_validate_database", return_value=3),
                mock.patch.object(server, "MODEL_BUNDLE", None),
            ):
                request = Request(
                    self.base_url + "/api/run-etl",
                    data=b"{}",
                    headers={
                        "Content-Type": "application/json",
                        "X-API-Key": "test-admin-key",
                    },
                    method="POST",
                )
                with urlopen(request) as response:
                    self.assertEqual(response.status, 200)
                    self.assertEqual(json.loads(response.read())["status"], "ok")
                self.assertEqual(subprocess_run.call_args_list, [
                    mock.call([server.sys.executable, server.ETL_SCRIPT_PATH, "--full"], check=True, cwd=server.BASE_DIR),
                    mock.call([server.sys.executable, server.TRAIN_SCRIPT_PATH], check=True, cwd=server.BASE_DIR),
                ])

    def test_unknown_post_route_remains_not_found(self):
        status, body, _ = self.request("/api/not-a-route", method="POST", payload={})
        self.assertEqual(status, 404)
        self.assertIn(b"Endpoint tidak ditemukan", body)

    def test_unknown_get_path_returns_not_found(self):
        status, _, _ = self.request("/not-a-public-asset.js")
        self.assertEqual(status, 404)


if __name__ == "__main__":
    unittest.main()
