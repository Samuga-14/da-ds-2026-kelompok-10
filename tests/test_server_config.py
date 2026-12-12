import os
import runpy
import unittest
from pathlib import Path
from unittest import mock


CONFIG_PATH = Path(__file__).resolve().parents[1] / "server_config.py"


class ServerConfigTest(unittest.TestCase):
    def load_config(self):
        return runpy.run_path(str(CONFIG_PATH))

    def test_platform_port_overrides_local_port_setting(self):
        with mock.patch.dict(
            os.environ,
            {"PORT": "10001", "TOBAKOST_PORT": "8001"},
            clear=True,
        ):
            config = self.load_config()

        self.assertEqual(config["PORT"], 10001)

    def test_platform_host_can_override_local_bind_address(self):
        with mock.patch.dict(os.environ, {"TOBAKOST_HOST": "0.0.0.0"}, clear=True):
            config = self.load_config()

        self.assertEqual(config["HOST"], "0.0.0.0")

    def test_local_port_setting_is_used_without_platform_port(self):
        with mock.patch.dict(os.environ, {"TOBAKOST_PORT": "8001"}, clear=True):
            config = self.load_config()

        self.assertEqual(config["PORT"], 8001)

    def test_local_defaults_remain_unchanged(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            config = self.load_config()

        self.assertEqual(config["HOST"], "127.0.0.1")
        self.assertEqual(config["PORT"], 8000)

    def test_canonical_database_is_not_replaced_by_legacy_fallback(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            config = self.load_config()

        self.assertEqual(
            config["DB_PATH"],
            str(CONFIG_PATH.parent / "data" / "tobakost_survey_warehouse.db"),
        )


if __name__ == "__main__":
    unittest.main()
