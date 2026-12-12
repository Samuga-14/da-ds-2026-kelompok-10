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
        self.assertIsNotNone(pub.get("snapshot_sha256"))
        self.assertEqual(pub["snapshot_sha256"], ev["snapshot_sha256"])
        self.assertGreaterEqual(len(pub["recommendations"]["untuk_penyewa"]), 2)
        self.assertGreaterEqual(len(pub["recommendations"]["untuk_pemilik_kos"]), 2)
        pub_text = json.dumps(pub)
        for forbidden in ("923", "ROI", "KOST_", "Lantai 3", "Lantai 4", ">24-36", "n = 166,", "n = 19,"):
            self.assertNotIn(forbidden, pub_text)
        # Complement-protected merged groups must appear instead of leaking <10 complements
        self.assertIn("Lantai >= 2 (n = 168", pub_text)
        self.assertIn(">16 m\\u00b2 (n = 25", pub_text)

        admin_story = get_storytelling_insights(df)
        self.assertEqual(admin_story["overview_statistics"]["total_analyzed_units"], 557)
        self.assertEqual(admin_story["snapshot_sha256"], pub["snapshot_sha256"])
        self.assertEqual(len(admin_story["key_findings"]), 5)
        self.assertIn("evidence", admin_story)
        self.assertNotIn("923", json.dumps(admin_story))
        self.assertNotIn("ROI", json.dumps(admin_story))

    def test_narrative_recomputes_dynamically_for_different_snapshot(self):
        synth = pd.DataFrame(
            {
                "harga_bulanan_norm": [400000] * 15 + [900000] * 15,
                "kecamatan": ["Balige"] * 15 + ["Laguboti"] * 15,
                "luas_kamar_m2": [7.5] * 15 + [18.0] * 15,
                "jumlah_lantai": [1] * 15 + [2] * 15,
                "is_ac": [0] * 15 + [1] * 15,
                "km_dalam": [0] * 15 + [1] * 15,
                "is_wifi": [0] * 15 + [1] * 15,
                "jumlah_fasilitas": [2] * 15 + [9] * 15,
                "keamanan_kos": ["Tidak Ada"] * 15 + ["CCTV"] * 15,
                "lahan_parkir": ["Motor Saja"] * 15 + ["Mobil & Motor"] * 15,
                "aturan_jam_malam_masuk": ["Ada Batas Jam Malam"] * 15 + ["Bebas 24 Jam"] * 15,
                "jarak_jalan_raya_m": [500] * 15 + [100] * 15,
            }
        )
        pub_synth = public_storytelling(synth)
        text_synth = json.dumps(pub_synth)
        self.assertEqual(pub_synth["overview_statistics"]["total_analyzed_units"], 30)
        self.assertIsNotNone(pub_synth["snapshot_sha256"])
        self.assertIn("Rp900.000", text_synth)
        self.assertIn("Rp400.000", text_synth)
        findings_synth_text = json.dumps(pub_synth["key_findings"])
        self.assertNotIn("557", findings_synth_text)
        self.assertNotIn("Rp1.205.000", findings_synth_text)

    def test_evidence_rejects_min_group_below_policy_threshold(self):
        df = pd.DataFrame({"harga_bulanan_norm": [500000, 600000]})
        with self.assertRaises(ValueError):
            evidence(df, min_group=5)


if __name__ == "__main__":
    unittest.main()
