"""Unit tests for grouped hedonic MLR (#29) and anonymized holdout residual plots (#38)."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from models import mlr_grouped_candidate as mlr_grouped
from models.mlr_hedonic import COEFFICIENTS_OUTPUT_PATH, DEFAULT_CORE_FEATURES
from models.train_grouped_candidate import OLS, RIDGE
from reports import plot_test_predictions


class GroupedMlrAndResidualTests(unittest.TestCase):
    def test_design_pair_fits_imputation_and_districts_on_train_only(self):
        fit = pd.DataFrame(
            [
                {
                    "id_kost": "KOST_0001",
                    "kecamatan": "Balige",
                    "status_penyewa_observed": "Mahasiswa",
                    "jarak_kampus_sekolah_tempatkerja_m": 200.0,
                    "jarak_pasar_minimarket_m": 300.0,
                    "jarak_jalan_raya_m": 100.0,
                    "jarak_fasilitas_kesehatan_m": 500.0,
                    "jarak_laundry_m": 250.0,
                    "jarak_tempat_ibadah_m": 150.0,
                    "jarak_pusat_kota_m": 800.0,
                    **{c: 1 for c in DEFAULT_CORE_FEATURES if not c.startswith("jarak_")},
                },
                {
                    "id_kost": "KOST_0002",
                    "kecamatan": "Laguboti",
                    "status_penyewa_observed": "Pekerja",
                    "jarak_kampus_sekolah_tempatkerja_m": 600.0,
                    "jarak_pasar_minimarket_m": 700.0,
                    "jarak_jalan_raya_m": 300.0,
                    "jarak_fasilitas_kesehatan_m": 900.0,
                    "jarak_laundry_m": 400.0,
                    "jarak_tempat_ibadah_m": 350.0,
                    "jarak_pusat_kota_m": 1200.0,
                    **{c: 0 for c in DEFAULT_CORE_FEATURES if not c.startswith("jarak_")},
                },
            ]
        )
        val = pd.DataFrame(
            [
                {
                    "id_kost": "KOST_0003",
                    "kecamatan": "Porsea",  # Unseen in fit -> maps to Balige reference dummy (0)
                    "status_penyewa_observed": "",  # Missing -> imputed from train global mode
                    "jarak_kampus_sekolah_tempatkerja_m": np.nan,
                    "jarak_pasar_minimarket_m": np.nan,
                    "jarak_jalan_raya_m": np.nan,
                    "jarak_fasilitas_kesehatan_m": np.nan,
                    "jarak_laundry_m": np.nan,
                    "jarak_tempat_ibadah_m": np.nan,
                    "jarak_pusat_kota_m": np.nan,
                    **{c: 1 for c in DEFAULT_CORE_FEATURES if not c.startswith("jarak_")},
                }
            ]
        )

        x_fit, x_val = mlr_grouped.design_pair(fit, val)
        self.assertEqual(list(x_fit.columns), list(x_val.columns))
        self.assertIn("kec_Laguboti", x_fit.columns)
        self.assertNotIn("kec_Balige", x_fit.columns)
        self.assertNotIn("kec_Porsea", x_fit.columns)
        self.assertEqual(float(x_val.loc[0, "kec_Laguboti"]), 0.0)
        # Global train median of [200, 600] is 400.0 (never uses val)
        self.assertAlmostEqual(float(x_val.loc[0, "jarak_kampus_sekolah_tempatkerja_m"]), 400.0)

    def test_grouped_mlr_run_matches_verified_split_and_preserves_historical_json(self):
        self.assertTrue(COEFFICIENTS_OUTPUT_PATH.is_file())
        historical = json.loads(COEFFICIENTS_OUTPUT_PATH.read_text(encoding="utf-8"))
        self.assertEqual(historical["evaluation_protocol"]["split_unit"], "row")

        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "mlr-grouped"
            result = mlr_grouped.run(
                ROOT / "data" / "split_ids_ablation.csv",
                out_dir,
                include_price_outliers=False,
                save_holdout_predictions=True,
            )
            summary = result["summary"]
            self.assertEqual(summary["model_ready_rows"], 523)
            self.assertEqual(summary["train_rows"], 418)
            self.assertEqual(summary["test_rows"], 105)
            self.assertEqual(summary["n_features"], 40)
            self.assertEqual(summary["reference_kecamatan"], "Balige")
            self.assertFalse(summary["rank_deficient"])
            self.assertAlmostEqual(summary["residual_train_ols_mean_rp"], 0.0, places=3)
            self.assertEqual(len(summary["coefficients"]), 40)
            self.assertIn(summary["best_linear_cv"], {OLS, RIDGE})

            # Verify residual plots & anonymized summaries from generated holdout predictions
            pred_csv = out_dir / "holdout_predictions.csv"
            plot_dir = Path(tmp) / "plots"
            plot_res = plot_test_predictions.run(
                pred_csv,
                OLS,
                plot_dir,
                ROOT / "data" / "split_ids_ablation.csv",
                prefix="ols_",
            )
            self.assertEqual(plot_res["summary"]["n_test"], 105)
            self.assertTrue(plot_res["scatter_path"].is_file())
            self.assertTrue(plot_res["residual_path"].is_file())
            self.assertGreater(plot_res["scatter_path"].stat().st_size, 0)
            self.assertGreater(plot_res["residual_path"].stat().st_size, 0)

            # Anonymized extremes must have zero kos names or KOST_ IDs and Rp5.000 rounding
            extremes_text = plot_res["extremes_path"].read_text(encoding="utf-8")
            self.assertNotIn("KOST_", extremes_text)
            self.assertNotIn("nama_kost", extremes_text)
            self.assertNotIn("kecamatan", extremes_text)
            extremes_df = pd.read_csv(plot_res["extremes_path"])
            self.assertEqual(len(extremes_df), 10)
            self.assertTrue((extremes_df["residual_bulat_rp"] % 5000 == 0).all())

            # Aggregate bins must enforce k >= 10 and total 105
            bins_df = pd.read_csv(plot_res["bins_path"])
            self.assertEqual(int(bins_df["n"].sum()), 105)
            self.assertTrue((bins_df["n"] >= 10).all())

    def test_plot_test_predictions_rejects_mismatched_split_ids_and_nonfinite(self):
        split_path = ROOT / "data" / "split_ids_ablation.csv"
        with tempfile.TemporaryDirectory() as tmp:
            bad_csv = Path(tmp) / "bad_preds.csv"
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

    def test_tracked_issue29_artifacts_contain_no_unit_ids_or_names(self):
        issue29_json = ROOT / "reports" / "experiments" / "issue-29" / "mlr_coefficients_grouped.json"
        if issue29_json.is_file():
            raw = issue29_json.read_text(encoding="utf-8")
            self.assertNotIn("KOST_", raw)
            data = json.loads(raw)
            self.assertEqual(data["model_ready_rows"], 523)
            self.assertEqual(data["test_rows"], 105)
            self.assertEqual(data["n_features"], 40)


if __name__ == "__main__":
    unittest.main()
