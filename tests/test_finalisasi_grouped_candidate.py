import hashlib
import json
import pickle
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np
import pandas as pd
import sklearn
from sklearn.linear_model import LinearRegression, Ridge

from backend.api import http as server
from models import grouped_release
from models.features import FEATURE_COLS
from models.holdout_payload import load_holdout_payload
from models.train_grouped_candidate import (
    GB,
    OLS,
    RF,
    RIDGE,
    checked_split,
    fit_candidates,
    metrics,
)


def _write_synthetic_candidate(candidate_dir: Path, best_algorithm: str, seed: int) -> dict:
    candidate_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    X = rng.random((20, len(FEATURE_COLS)))
    y = rng.random(20) * 500000 + 300000
    model = LinearRegression().fit(X, y)
    names = [OLS, RIDGE, RF, GB]
    bundle = {
        "format_version": 2,
        "sklearn_version": sklearn.__version__,
        "best_algorithm": best_algorithm,
        "model": model,
        "all_models": {name: model for name in names},
        "features": list(FEATURE_COLS),
        "metrics": {
            name: {
                "MAE": 75000.0 + idx * 1000.0,
                "RMSE": 95000.0 + idx * 1000.0,
                "MAPE": 11.0 + idx,
                "R2": 0.65,
                "CV_MAE_5Fold": 80000.0 + idx * 1000.0,
            }
            for idx, name in enumerate(names)
        },
    }
    with (candidate_dir / "best_rf_model.pkl").open("wb") as handle:
        pickle.dump(bundle, handle)
    (candidate_dir / "metrics_summary.json").write_text(
        json.dumps(bundle["metrics"], indent=2), encoding="utf-8"
    )
    (candidate_dir / "tuning_report.json").write_text(
        json.dumps({"best_algorithm": best_algorithm, "seed": seed}, indent=2),
        encoding="utf-8",
    )
    (candidate_dir / "holdout_predictions.csv").write_text(
        "id_kost,model,actual_rp,predicted_rp,residual_rp\n"
        f"KOST_0001,{best_algorithm},500000,480000,20000\n",
        encoding="utf-8",
    )
    manifest = {
        "format_version": 2,
        "model_artifact": "models/best_rf_model.pkl",
        "metrics_artifact": "models/metrics_summary.json",
        "holdout_artifact": "models/artifacts/holdout_predictions.csv",
        "features": list(FEATURE_COLS),
        "best_algorithm": best_algorithm,
        "sklearn_version": sklearn.__version__,
        "model_ready_rows": 523,
        "train_rows": 418,
        "test_rows": 105,
        "artifact_sha256": hashlib.sha256(
            (candidate_dir / "best_rf_model.pkl").read_bytes()
        ).hexdigest(),
        "metrics_sha256": hashlib.sha256(
            (candidate_dir / "metrics_summary.json").read_bytes()
        ).hexdigest(),
        "tuning_sha256": hashlib.sha256(
            (candidate_dir / "tuning_report.json").read_bytes()
        ).hexdigest(),
        "holdout_sha256": hashlib.sha256(
            (candidate_dir / "holdout_predictions.csv").read_bytes()
        ).hexdigest(),
    }
    (candidate_dir / "model_manifest.json").write_text(
        json.dumps(manifest, indent=2), encoding="utf-8"
    )
    return manifest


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
                for ident, actual, predicted in [
                    ("K10", 500000.0, 480000.0),
                    ("K11", 600000.0, 620000.0),
                ]:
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

            public_payload = load_holdout_payload(pred_path, split_path, manifest)
            self.assertEqual(public_payload["scope"], "holdout_only")
            self.assertEqual(public_payload["privacy_mode"], "aggregate_public")
            self.assertTrue(public_payload["individual_access_restricted"])
            self.assertNotIn("by_model", public_payload)
            self.assertEqual(public_payload["n_test"], 2)

            payload = load_holdout_payload(
                pred_path, split_path, manifest, include_individual=True
            )
            self.assertEqual(payload["scope"], "holdout_only")
            self.assertEqual(payload["privacy_mode"], "individual_authorized")
            self.assertEqual(payload["n_test"], 2)
            self.assertEqual(
                [row["case"] for row in payload["by_model"]["M1"]],
                ["TEST_001", "TEST_002"],
            )
            self.assertNotIn("id_kost", payload["by_model"]["M1"][0])

            bad_manifest = dict(manifest, holdout_sha256="0" * 64)
            with self.assertRaisesRegex(ValueError, "hash mismatch"):
                load_holdout_payload(pred_path, split_path, bad_manifest)


class VersionedReleasePublishSafetyTest(unittest.TestCase):
    def test_failed_publish_preserves_previous_active_model_and_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cand_v1 = root / "candidates" / "v1"
            cand_v2 = root / "candidates" / "v2"
            m1 = _write_synthetic_candidate(cand_v1, best_algorithm=RF, seed=1)
            m2 = _write_synthetic_candidate(cand_v2, best_algorithm=GB, seed=2)

            with mock.patch.object(
                grouped_release, "validate_candidate", side_effect=[m1, m2]
            ):
                active_v1 = grouped_release.publish(cand_v1, root=root)
                self.assertTrue(
                    active_v1["model_artifact"].startswith("models/artifacts/releases/")
                )
                v1_release_dir = root / Path(active_v1["model_artifact"]).parent
                self.assertTrue(v1_release_dir.is_dir())

                # Simulate disk failure mid-way through copying v2 artifacts
                real_copy = grouped_release._copy_release_artifact
                call_count = {"n": 0}

                def flaky_copy(src, dest, expected_hash):
                    call_count["n"] += 1
                    if call_count["n"] == 3:
                        raise OSError("Simulated disk full during release copy")
                    return real_copy(src, dest, expected_hash)

                with mock.patch.object(
                    grouped_release, "_copy_release_artifact", side_effect=flaky_copy
                ):
                    with self.assertRaisesRegex(OSError, "Simulated disk full"):
                        grouped_release.publish(cand_v2, root=root)

            # Previous manifest and versioned release must remain intact and loadable.
            manifest_path = root / "models" / "registry" / "model_manifest.json"
            current_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            self.assertEqual(current_manifest["release_id"], active_v1["release_id"])
            self.assertEqual(current_manifest["best_algorithm"], RF)
            self.assertEqual(current_manifest["artifact_sha256"], m1["artifact_sha256"])

            releases_root = root / "models" / "artifacts" / "releases"
            remaining = [p.name for p in releases_root.iterdir()]
            self.assertEqual(remaining, [active_v1["release_id"]])

            with (
                mock.patch.object(server, "BASE_DIR", str(root)),
                mock.patch.object(server, "MODEL_DIR", str(root / "models")),
                mock.patch.object(server, "REGISTRY_MANIFEST_PATH", str(manifest_path)),
                mock.patch.object(server, "ensure_database", lambda: None),
                mock.patch.object(server, "MODEL_BUNDLE", None),
            ):
                loaded = server.load_model_bundle()
                self.assertEqual(loaded["best_algorithm"], RF)

    def test_failed_manifest_switch_cleans_up_new_release_and_keeps_old_active(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cand_v1 = root / "candidates" / "v1"
            cand_v2 = root / "candidates" / "v2"
            m1 = _write_synthetic_candidate(cand_v1, best_algorithm=RF, seed=11)
            m2 = _write_synthetic_candidate(cand_v2, best_algorithm=GB, seed=22)

            with mock.patch.object(
                grouped_release, "validate_candidate", side_effect=[m1, m2]
            ):
                active_v1 = grouped_release.publish(cand_v1, root=root)

                with mock.patch.object(
                    grouped_release,
                    "_write_json_atomic",
                    side_effect=OSError("Simulated manifest switch failure"),
                ):
                    with self.assertRaisesRegex(OSError, "Simulated manifest switch"):
                        grouped_release.publish(cand_v2, root=root)

            manifest_path = root / "models" / "registry" / "model_manifest.json"
            current_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            self.assertEqual(current_manifest["release_id"], active_v1["release_id"])
            releases_root = root / "models" / "artifacts" / "releases"
            self.assertEqual(
                [p.name for p in releases_root.iterdir()],
                [active_v1["release_id"]],
            )

    def test_mirror_failure_warns_without_failing_activated_release(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cand_v1 = root / "candidates" / "v1"
            cand_v2 = root / "candidates" / "v2"
            m1 = _write_synthetic_candidate(cand_v1, best_algorithm=RF, seed=31)
            m2 = _write_synthetic_candidate(cand_v2, best_algorithm=GB, seed=32)

            with mock.patch.object(
                grouped_release, "validate_candidate", side_effect=[m1, m2]
            ):
                active_v1 = grouped_release.publish(cand_v1, root=root)
                old_mirror_text = (root / "models" / "tuning_report.json").read_text(
                    encoding="utf-8"
                )

                with mock.patch.object(
                    grouped_release,
                    "_copy_file_atomic",
                    side_effect=OSError("Simulated read-only mirror file"),
                ):
                    with self.assertWarnsRegex(RuntimeWarning, "sudah aktif"):
                        active_v2 = grouped_release.publish(cand_v2, root=root)

            # New release is active in manifest and loadable even though mirror failed.
            manifest_path = root / "models" / "registry" / "model_manifest.json"
            current_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            self.assertEqual(current_manifest["release_id"], active_v2["release_id"])
            self.assertNotEqual(active_v2["release_id"], active_v1["release_id"])
            self.assertEqual(current_manifest["best_algorithm"], GB)
            self.assertEqual(
                (root / "models" / "tuning_report.json").read_text(encoding="utf-8"),
                old_mirror_text,
            )

            with (
                mock.patch.object(server, "BASE_DIR", str(root)),
                mock.patch.object(server, "MODEL_DIR", str(root / "models")),
                mock.patch.object(server, "REGISTRY_MANIFEST_PATH", str(manifest_path)),
                mock.patch.object(server, "ensure_database", lambda: None),
                mock.patch.object(server, "MODEL_BUNDLE", None),
            ):
                loaded = server.load_model_bundle()
                self.assertEqual(loaded["best_algorithm"], GB)


if __name__ == "__main__":
    unittest.main()
