import hashlib
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, Ridge

from models.holdout_payload import load_holdout_payload
from models.train_grouped_candidate import checked_split, fit_candidates, metrics


class CandidateTest(unittest.TestCase):
    def setUp(self):
        self.rows = pd.DataFrame(
            {
                "id_kost": [f"K{i}" for i in range(12)],
                "x": np.arange(12.0),
                "harga_bulanan_norm": 100 + np.arange(12.0) * 3,
            }
        )
        self.split = pd.DataFrame(
            {
                "id_kost": self.rows.id_kost,
                "grup_kos": [f"G{i // 2}" for i in range(12)],
                "bagian": ["train"] * 10 + ["test"] * 2,
                "fold_cv": [1, 1, 2, 2, 3, 3, 4, 4, 5, 5, None, None],
            }
        )

    def test_split_and_training(self):
        a, b = checked_split(self.rows, self.split)
        calls = []

        def builder(fit, val):
            calls.append((set(fit.id_kost), set(val.id_kost)))
            return fit[["x"]], val[["x"]]

        w, _, m, _, scores, pred, _ = fit_candidates(
            a,
            b,
            builder,
            {"OLS": (LinearRegression(), {}), "Ridge": (Ridge(), {"alpha": [0.1, 1.0]})},
        )
        self.assertEqual(w, "OLS")
        self.assertEqual(len(scores), 15)
        self.assertEqual(len(pred), 4)
        self.assertTrue(all(not (set(b.id_kost) & (f | v)) for f, v in calls[:-1]))
        self.assertEqual(set(b.id_kost), calls[-1][1])
        self.assertLess(m["OLS"]["MAE"], 1e-8)

    def test_overlap_rejected(self):
        self.split.loc[10, "grup_kos"] = "G0"
        with self.assertRaises(ValueError):
            checked_split(self.rows, self.split)

    def test_bad_residual_metrics(self):
        with self.assertRaises(ValueError):
            metrics([0], [1])

    def test_holdout_payload_validates_hashes_and_anonymizes_cases(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            split_path = tmp_dir / "split.csv"
            pred_path = tmp_dir / "holdout.csv"
            self.split.to_csv(split_path, index=False)

            records = []
            for model_name in ("M1", "M2", "M3", "M4"):
                for ident, actual, predicted in [("K10", 500000.0, 480000.0), ("K11", 600000.0, 620000.0)]:
                    records.append(
                        {
                            "id_kost": ident,
                            "model": model_name,
                            "actual_rp": actual,
                            "predicted_rp": predicted,
                            "residual_rp": actual - predicted,
                        }
                    )
            pd.DataFrame(records).to_csv(pred_path, index=False)

            manifest = {
                "best_algorithm": "M1",
                "test_rows": 2,
                "holdout_sha256": hashlib.sha256(pred_path.read_bytes()).hexdigest(),
                "evaluation_protocol": {
                    "quick_only": False,
                    "selection": "minimum_mean_training_cv_mae",
                    "split_sha256": hashlib.sha256(split_path.read_bytes()).hexdigest(),
                },
            }

            payload = load_holdout_payload(pred_path, split_path, manifest)
            self.assertEqual(payload["scope"], "holdout_only")
            self.assertEqual(payload["n_test"], 2)
            self.assertEqual([row["case"] for row in payload["by_model"]["M1"]], ["TEST_001", "TEST_002"])
            self.assertNotIn("id_kost", payload["by_model"]["M1"][0])

            bad_manifest = dict(manifest, holdout_sha256="0" * 64)
            with self.assertRaisesRegex(ValueError, "hash mismatch"):
                load_holdout_payload(pred_path, split_path, bad_manifest)


if __name__ == "__main__":
    unittest.main()
