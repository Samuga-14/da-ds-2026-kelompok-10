import csv
import sqlite3
import statistics
import unittest
from collections import defaultdict
from pathlib import Path

from server_config import DB_PATH


ROOT = Path(__file__).resolve().parents[1]
STAGING_PATH = ROOT / "data" / "staging" / "survey_clean_v1.csv"


class Issue19DashboardAnalyticsTests(unittest.TestCase):
    def test_accepted_warehouse_groups_match_issue89_staging_aggregates(self):
        grouping_fields = (
            ("status_penyewa", "kecamatan"),
            ("kategori_penghuni", "kecamatan"),
        )
        staging_groups = {fields: defaultdict(list) for fields in grouping_fields}
        accepted_count = 0

        with STAGING_PATH.open(encoding="utf-8-sig", newline="") as source:
            for row in csv.DictReader(source):
                if row["accepted_for_analysis"] != "1":
                    continue
                accepted_count += 1
                price = float(row["harga_bulanan_norm"])
                for fields in grouping_fields:
                    staging_groups[fields][tuple(row[field] for field in fields)].append(price)

        warehouse_groups = {fields: defaultdict(list) for fields in grouping_fields}
        with sqlite3.connect(DB_PATH) as connection:
            rows = connection.execute(
                """
                SELECT status_penyewa, kategori_penghuni, kecamatan, harga_bulanan_norm
                FROM vw_mart_kos_lengkap
                WHERE accepted_for_analysis = 1
                """
            )
            for status, category, kecamatan, price in rows:
                warehouse_groups[grouping_fields[0]][(status, kecamatan)].append(price)
                warehouse_groups[grouping_fields[1]][(category, kecamatan)].append(price)

        self.assertEqual(sum(map(len, warehouse_groups[grouping_fields[0]].values())), accepted_count)
        for fields in grouping_fields:
            expected = staging_groups[fields]
            actual = warehouse_groups[fields]
            self.assertEqual(set(actual), set(expected), fields)
            for key, prices in expected.items():
                with self.subTest(fields=fields, group=key):
                    warehouse_prices = actual[key]
                    self.assertEqual(len(warehouse_prices), len(prices))
                    self.assertAlmostEqual(statistics.median(warehouse_prices), statistics.median(prices))
                    self.assertAlmostEqual(statistics.mean(warehouse_prices), statistics.mean(prices))
                    self.assertEqual(len(prices) < 5, len(warehouse_prices) < 5)


if __name__ == "__main__":
    unittest.main()
