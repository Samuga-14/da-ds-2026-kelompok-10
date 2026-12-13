"""Unit tests for privacy-safe aggregate holdout residual plotting (#38, #42)."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from models.train_grouped_candidate import OLS, RIDGE
from reports import plot_test_predictions


class PlotTestPredictionsAggregateTests(unittest.TestCase):
    def test_public_aggregate_outputs_enforce_k_anonymity_and_omit_individual_extrema(self):
        split_path = ROOT / "data" / "split_ids_ablation.csv"
        split_df = pd.read_csv(split_path, dtype={"id_kost": str})
        test_ids = split_df.loc[split_df["bagian"].eq("test"), "id_kost"].tolist()
        self.assertEqual(len(test_ids), 105)

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            pred_csv = tmp_path / "preds.csv"
            rows = [
                {
                    "id_kost": kid,
                    "model": RIDGE,
                    "actual_rp": 450000.0 + (idx % 20) * 25000.0,
                    "predicted_rp": 440000.0 + (idx % 20) * 24000.0,
                }
                for idx, kid in enumerate(test_ids)
            ]
            pd.DataFrame(rows).to_csv(pred_csv, index=False)

            out_dir = tmp_path / "public_out"
            result = plot_test_predictions.run(
                pred_csv, RIDGE, out_dir, split_path, prefix="ridge_"
            )

            self.assertTrue(result["scatter_path"].is_file())
            self.assertTrue(result["residual_path"].is_file())
            self.assertGreater(result["scatter_path"].stat().st_size, 0)
            self.assertGreater(result["residual_path"].stat().st_size, 0)

            bins_df = pd.read_csv(result["bins_path"])
            self.assertEqual(int(bins_df["n"].sum()), 105)
            self.assertTrue((bins_df["n"] >= 10).all())
            for col in ("actual_mean_rp", "predicted_mean_rp", "residual_mean_rp", "abs_error_mean_rp"):
                self.assertTrue((bins_df[col] % 5000 == 0).all())

            summary = json.loads(result["summary_path"].read_text(encoding="utf-8"))
            self.assertEqual(summary["privacy_mode"], "aggregate_public")
            self.assertEqual(summary["n_test"], 105)
            for forbidden in ("min_residual_rp", "max_residual_rp", "positive_count", "negative_count"):
                self.assertNotIn(forbidden, summary)

            # Public directory must contain zero individual extreme CSVs or KOST_ IDs
            for file_path in out_dir.iterdir():
                self.assertNotIn("extreme", file_path.name)
                self.assertNotIn("top10", file_path.name)
                if file_path.suffix in {".csv", ".json"}:
                    self.assertNotIn("KOST_", file_path.read_text(encoding="utf-8"))

    def test_rejects_mismatched_split_ids_and_nonpositive_actual(self):
        split_path = ROOT / "data" / "split_ids_ablation.csv"
        with tempfile.TemporaryDirectory() as tmp:
            bad_csv = Path(tmp) / "bad.csv"
            pd.DataFrame(
                [
                    {
                        "id_kost": "KOST_9999",
                        "model": OLS,
                        "actual_rp": 500000,
                        "predicted_rp": 480000,
                    }
                ]
            ).to_csv(bad_csv, index=False)

            with self.assertRaises(ValueError):
                plot_test_predictions.load_verified_holdout_predictions(
                    bad_csv, OLS, split_path
                )

    def test_tracked_issue18_grouped_dir_contains_only_aggregate_artifacts(self):
        grouped_dir = ROOT / "reports" / "figures" / "issue-18" / "grouped"
        if grouped_dir.is_dir():
            for file_path in grouped_dir.iterdir():
                self.assertNotIn("extreme", file_path.name)
                self.assertNotIn("top10", file_path.name)
                if file_path.suffix in {".csv", ".json"}:
                    content = file_path.read_text(encoding="utf-8")
                    self.assertNotIn("KOST_", content)
                    self.assertNotIn("min_residual_rp", content)
                    self.assertNotIn("max_residual_rp", content)


if __name__ == "__main__":
    unittest.main()
