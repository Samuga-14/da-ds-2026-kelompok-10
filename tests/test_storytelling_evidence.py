"""Unit tests for finalized Issue #45 storytelling evidence and #42 compliance."""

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


class StorytellingEvidenceFinalizedTests(unittest.TestCase):
    def test_evidence_and_public_storytelling_on_557_cohort_enforce_policy_42(self):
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

        pub = public_storytelling(df)
        self.assertEqual(pub["privacy_mode"], "aggregate_public")
        self.assertEqual(pub["overview_statistics"]["total_analyzed_units"], 557)
        self.assertTrue(all(d["count"] >= 10 for d in pub["district_summary"]))
        self.assertEqual(len(pub["key_findings"]), 5)
        self.assertGreaterEqual(len(pub["recommendations"]["untuk_penyewa"]), 2)
        self.assertGreaterEqual(len(pub["recommendations"]["untuk_pemilik_kos"]), 2)
        pub_text = json.dumps(pub)
        for forbidden in ("923", "ROI", "KOST_", "Lantai 3", "Lantai 4", ">24-36"):
            self.assertNotIn(forbidden, pub_text)

        admin_story = get_storytelling_insights(df)
        self.assertEqual(admin_story["overview_statistics"]["total_analyzed_units"], 557)
        self.assertEqual(len(admin_story["key_findings"]), 5)
        self.assertIn("evidence", admin_story)
        self.assertNotIn("923", json.dumps(admin_story))
        self.assertNotIn("ROI", json.dumps(admin_story))

    def test_evidence_rejects_min_group_below_policy_threshold(self):
        df = pd.DataFrame({"harga_bulanan_norm": [500000, 600000]})
        with self.assertRaises(ValueError):
            evidence(df, min_group=5)


if __name__ == "__main__":
    unittest.main()
