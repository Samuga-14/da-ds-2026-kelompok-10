"""Unit tests for finalized Issue #45 storytelling evidence, snapshot binding, and #42 compliance."""

from __future__ import annotations

import json
import re
import sqlite3
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from services.analytics_service import get_storytelling_insights
from services.public_disclosure import public_storytelling
from services.storytelling_evidence import (
    build_public_storytelling_narrative,
    cohort_snapshot_sha256,
    diagnostic_artifacts_summary,
    evidence,
)

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "tobakost_survey_warehouse.db"

CAUSAL_TITLE_TOKENS = (
    "memengaruhi",
    "mempengaruhi",
    "menyebabkan",
    "menentukan",
    "berdampak",
    "memicu",
    "meningkatkan",
    "menurunkan",
    "membedakan",
    "pengaruh",
)


def _load_active_557() -> pd.DataFrame:
    with sqlite3.connect(DB_PATH) as conn:
        return pd.read_sql_query(
            "SELECT * FROM vw_mart_kos_lengkap WHERE accepted_for_analysis = 1",
            conn,
        )


def _make_synthetic_cohort(n_half: int = 15) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "harga_bulanan_norm": [400000] * n_half + [900000] * n_half,
            "kecamatan": ["Balige"] * n_half + ["Laguboti"] * n_half,
            "luas_kamar_m2": [7.5] * n_half + [18.0] * n_half,
            "jumlah_lantai": [1] * n_half + [2] * n_half,
            "is_ac": [0] * n_half + [1] * n_half,
            "km_dalam": [0] * n_half + [1] * n_half,
            "is_wifi": [0] * n_half + [1] * n_half,
            "parkir_mobil": [0] * n_half + [1] * n_half,
            "keamanan_penjaga": [0] * n_half + [1] * n_half,
            "keamanan_cctv": [0] * n_half + [1] * n_half,
            "jumlah_fasilitas": [2] * n_half + [9] * n_half,
            "keamanan_kos": ["Tidak Ada"] * n_half + ["CCTV"] * n_half,
            "lahan_parkir": ["Motor Saja"] * n_half + ["Mobil & Motor"] * n_half,
            "aturan_jam_malam_masuk": ["Ada Batas Jam Malam"] * n_half + ["Bebas 24 Jam"] * n_half,
            "jarak_jalan_raya_m": [500] * n_half + [100] * n_half,
            "jarak_ke_kampus_kantor_sekolah_terdekat_km": [0.3] * n_half + [2.0] * n_half,
        }
    )


class StorytellingEvidenceFinalizedTests(unittest.TestCase):
    def test_evidence_and_public_storytelling_on_557_cohort_enforce_policy_42(self):
        df = _load_active_557()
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
        self.assertEqual(diag["historical_artifacts"], [])
        self.assertEqual(diag["facility_diagnostics"]["snapshot_status"], "verified_active_cohort")
        self.assertFalse(diag["facility_diagnostics"]["is_historical"])
        self.assertEqual(diag["facility_diagnostics"]["n_accepted"], 557)
        self.assertEqual(diag["distance_diagnostics"]["snapshot_status"], "verified_active_cohort")
        self.assertFalse(diag["distance_diagnostics"]["is_historical"])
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

        # Narrative titles must remain strictly descriptive without causal wording
        for finding in pub["key_findings"]:
            title_lower = finding["title"].lower()
            for causal in CAUSAL_TITLE_TOKENS:
                self.assertNotIn(causal, title_lower)

        pub_text = json.dumps(pub)
        for forbidden in ("923", "ROI", "KOST_", "Lantai 3", "Lantai 4", ">24-36", "n = 166,", "n = 19,"):
            self.assertNotIn(forbidden, pub_text)
        self.assertIn("Lantai >= 2 (n = 168", pub_text)
        self.assertIn(">16 m\\u00b2 (n = 25", pub_text)

        admin_story = get_storytelling_insights(df)
        self.assertEqual(admin_story["overview_statistics"]["total_analyzed_units"], 557)
        self.assertEqual(admin_story["snapshot_sha256"], pub["snapshot_sha256"])
        self.assertEqual(len(admin_story["key_findings"]), 5)
        self.assertIn("evidence", admin_story)
        self.assertNotIn("923", json.dumps(admin_story))
        self.assertNotIn("ROI", json.dumps(admin_story))

    def test_snapshot_sha256_is_deterministic_and_sensitive_to_single_variable_change(self):
        base = _make_synthetic_cohort(15)
        base_hash = cohort_snapshot_sha256(base)
        self.assertIsNotNone(base_hash)

        # Row permutation must produce identical hash
        shuffled = base.sample(frac=1.0, random_state=42).reset_index(drop=True)
        self.assertEqual(cohort_snapshot_sha256(shuffled), base_hash)

        # Changing ONE single facility or distance value while keeping n=30 fixed MUST change hash
        for col, new_val in (
            ("is_ac", 1),
            ("parkir_mobil", 1),
            ("jarak_jalan_raya_m", 450),
            ("jarak_ke_kampus_kantor_sekolah_terdekat_km", 0.9),
            ("jumlah_fasilitas", 3),
        ):
            mutated = base.copy()
            mutated.loc[0, col] = new_val
            self.assertEqual(len(mutated), len(base))
            self.assertNotEqual(
                cohort_snapshot_sha256(mutated),
                base_hash,
                f"Hash failed to change when mutating single column '{col}' with fixed n",
            )

    def test_diagnostic_artifacts_summary_excludes_mismatched_historical_snapshots(self):
        # 1. Synthetic cohort with different n
        synth = _make_synthetic_cohort(15)
        diag_synth = diagnostic_artifacts_summary(synth)
        self.assertIsNone(diag_synth["facility_diagnostics"])
        self.assertIsNone(diag_synth["distance_diagnostics"])
        self.assertEqual(len(diag_synth["historical_artifacts"]), 2)
        for item in diag_synth["historical_artifacts"]:
            self.assertEqual(item["snapshot_status"], "historical_mismatch_excluded")
            self.assertTrue(item["is_historical"])

        # 2. Same n=557 cohort, but facility & distance values mutated so stats no longer match JSON artifacts
        perturbed = _load_active_557().copy()
        perturbed["jumlah_fasilitas"] = perturbed["jumlah_fasilitas"].iloc[::-1].to_numpy()
        perturbed["jarak_jalan_raya_m"] = perturbed["jarak_jalan_raya_m"].iloc[::-1].to_numpy()
        diag_perturbed = diagnostic_artifacts_summary(perturbed)
        self.assertIsNone(diag_perturbed["facility_diagnostics"])
        self.assertIsNone(diag_perturbed["distance_diagnostics"])
        self.assertEqual(len(diag_perturbed["historical_artifacts"]), 2)

    def test_complement_protection_against_public_total_with_missing_values(self):
        df = _load_active_557().copy()
        total = len(df)  # 557

        # Inject 2 missing values (< 10) into area, floor, facilities, and distances
        df.loc[df.index[:2], "luas_kamar_m2"] = np.nan
        df.loc[df.index[:2], "jumlah_lantai"] = np.nan
        df.loc[df.index[:2], "ac"] = np.nan
        df.loc[df.index[:2], "is_ac"] = np.nan
        df.loc[df.index[:2], "km_dalam"] = np.nan
        df.loc[df.index[:2], "jarak_jalan_raya_m"] = np.nan
        df.loc[df.index[:2], "jarak_ke_jalan_raya_m"] = np.nan
        df.loc[df.index[:2], "jarak_ke_kampus_kantor_sekolah_terdekat_km"] = np.nan

        ev = evidence(df)
        # Binary facilities with 2 missing values MUST be suppressed (complement 2 < 10)
        fac_features = {item["feature"] for item in ev["facility_comparisons"]}
        self.assertNotIn("km_dalam", fac_features)
        self.assertNotIn("is_ac", fac_features)

        # Published distance tiers sum must NEVER leave a 1..9 complement against total=557
        dist_sum = sum(item["n"] for item in ev["distance_comparisons"])
        dist_hidden = total - dist_sum
        self.assertTrue(dist_hidden == 0 or dist_hidden >= 10, f"Distance hidden complement leaked: {dist_hidden}")

        # Narrative must NOT expose n=555 (557-2) or area/floor/facility counts leaving 1..9 complement
        nar = build_public_storytelling_narrative(df)
        nar_text = json.dumps(nar)
        self.assertNotIn("n = 555", nar_text)
        self.assertNotIn("Lantai 1", nar_text)
        self.assertNotIn("kamar mandi dalam", nar_text)

        # Check area bins published in Finding 2 do not leave 1..9 complement against total=557
        finding2 = next((f["evidence"] for f in nar["key_findings"] if "(#43)" in f["title"] and "Luas" in f["title"]), "")
        area_counts = [int(m) for m in re.findall(r"m² \(n = (\d+),", finding2)]
        if area_counts:
            area_hidden = total - sum(area_counts)
            self.assertTrue(area_hidden == 0 or area_hidden >= 10, f"Area hidden complement leaked: {area_hidden}")

    def test_narrative_recomputes_dynamically_for_different_snapshot(self):
        synth = _make_synthetic_cohort(15)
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
