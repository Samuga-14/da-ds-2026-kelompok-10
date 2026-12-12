"""Unit tests for Issue #45 privacy-safe storytelling evidence contract."""

from __future__ import annotations

import json
import sqlite3
import unittest
from pathlib import Path

import pandas as pd

from services.analytics_service import get_storytelling_insights
from services.public_disclosure import public_storytelling
from services.storytelling_evidence import evidence

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "tobakost_survey_warehouse.db"


class StorytellingEvidenceContractTests(unittest.TestCase):
    def test_evidence_on_active_557_cohort_enforces_k_anonymity_and_rounding(self):
        with sqlite3.connect(DB_PATH) as conn:
            df = pd.read_sql_query(
                "SELECT * FROM vw_mart_kos_lengkap WHERE accepted_for_analysis = 1",
                conn,
            )
        self.assertEqual(len(df), 557)

        ev = evidence(df)
        self.assertEqual(ev["n_observations"], 557)
        self.assertEqual(ev["privacy_mode"], "aggregate_public")
        self.assertEqual(ev["median_rp"] % 5000, 0)
        self.assertEqual(ev["mean_rp"] % 5000, 0)

        self.assertGreater(len(ev["districts"]), 0)
        for item in ev["districts"]:
            self.assertGreaterEqual(item["n"], 10)
            self.assertEqual(item["median_rp"] % 5000, 0)

        for item in ev["facility_comparisons"]:
            self.assertGreaterEqual(item["n_without"], 10)
            self.assertGreaterEqual(item["n_with"], 10)
            self.assertEqual(item["median_without_rp"] % 5000, 0)
            self.assertEqual(item["median_with_rp"] % 5000, 0)

        for item in ev["distance_comparisons"]:
            self.assertGreaterEqual(item["n"], 10)
            self.assertEqual(item["median_rp"] % 5000, 0)

        diag = ev["diagnostics"]
        self.assertEqual(diag["facility_diagnostics"]["n_accepted"], 557)
        self.assertEqual(diag["distance_diagnostics"]["n_accepted"], 557)
        for fac in diag["facility_diagnostics"]["top_facilities"]:
            self.assertGreaterEqual(fac["n_present"], 10)
            self.assertGreaterEqual(fac["n_absent"], 10)
            self.assertEqual(fac["median_present_rp"] % 5000, 0)
            self.assertEqual(fac["median_absent_rp"] % 5000, 0)

    def test_get_storytelling_insights_removes_legacy_923_and_roi_claims(self):
        with sqlite3.connect(DB_PATH) as conn:
            df = pd.read_sql_query(
                "SELECT * FROM vw_mart_kos_lengkap WHERE accepted_for_analysis = 1",
                conn,
            )
        payload = get_storytelling_insights(df)
        raw_text = json.dumps(payload)
        self.assertEqual(payload["overview_statistics"]["total_analyzed_units"], 557)
        self.assertNotIn("923", raw_text)
        self.assertNotIn("ROI", raw_text)
        self.assertIn("evidence", payload)

        # Public disclosure wrapper remains strictly #42-compliant
        pub = public_storytelling(df)
        self.assertEqual(pub["privacy_mode"], "aggregate_public")
        self.assertEqual(pub["overview_statistics"]["total_analyzed_units"], 557)
        self.assertTrue(all(d["count"] >= 10 for d in pub["district_summary"]))

    def test_evidence_rejects_min_group_below_policy_threshold(self):
        df = pd.DataFrame({"harga_bulanan_norm": [500000, 600000]})
        with self.assertRaises(ValueError):
            evidence(df, min_group=5)


if __name__ == "__main__":
    unittest.main()
