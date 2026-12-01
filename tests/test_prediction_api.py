import json
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from unittest import mock

from backend.api import http as server


class PredictionApiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.httpd = server.HTTPServer(
            ("127.0.0.1", 0),
            server.PaketARequestHandler,
        )
        cls.thread = threading.Thread(
            target=cls.httpd.serve_forever,
            daemon=True,
        )
        cls.thread.start()
        cls.url = f"http://127.0.0.1:{cls.httpd.server_port}/api/predict"

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()
        cls.thread.join()

    def post_json(self, payload):
        request = Request(
            self.url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urlopen(request) as response:
                return response.status, json.loads(response.read())
        except HTTPError as error:
            return error.code, json.loads(error.read())

    def test_prediction_endpoint_returns_result(self):
        expected = {"status": "ok", "predicted_monthly_rp": 800000}
        with mock.patch.object(server, "predict_single_kos", return_value=expected):
            status, body = self.post_json({})
        self.assertEqual(status, 200)
        self.assertEqual(body, expected)

    def test_invalid_input_returns_400(self):
        bundle = {
            "all_models": {},
            "metrics": {},
            "best_algorithm": "",
        }
        with mock.patch.object(server, "load_model_bundle", return_value=bundle):
            status, body = self.post_json({"luas_kamar_m2": -1})

        self.assertEqual(status, 400)
        self.assertEqual(body["status"], "error")
        self.assertIn("tidak boleh negatif", body["message"])


class NumericValidationTest(unittest.TestCase):
    def test_negative_value_rejected(self):
        with self.assertRaises(server.RequestValidationError):
            server._read_numeric({"luas_kamar_m2": -1}, "luas_kamar_m2", 12)

    def test_non_numeric_value_rejected(self):
        with self.assertRaises(server.RequestValidationError):
            server._read_numeric({"luas_kamar_m2": "abc"}, "luas_kamar_m2", 12)

    def test_binary_value_other_than_zero_or_one_rejected(self):
        with self.assertRaises(server.RequestValidationError):
            server._read_numeric({"is_ac": 2}, "is_ac", 0, binary=True)

    def test_fractional_floor_count_rejected(self):
        with self.assertRaises(server.RequestValidationError):
            server._read_numeric({"jumlah_lantai": 1.5}, "jumlah_lantai", 1, integer=True)

    def test_zero_room_area_rejected(self):
        with self.assertRaises(server.RequestValidationError):
            server._read_numeric({"luas_kamar_m2": 0}, "luas_kamar_m2", 12)


if __name__ == "__main__":
    unittest.main()
