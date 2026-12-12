"""Reviewed production bridge for #112. Install only after API labels/tests are migrated.
Explicit --publish required. Stop local server first. Preserve historical CSV split.
No network, no git operations; manifest published last, individual files atomic.
"""
import argparse
import json
import os
import shutil
import tempfile
from pathlib import Path

import pandas as pd
import sklearn

from models.features import FEATURE_COLS
from models.holdout_payload import load_holdout_payload
from models.train_grouped_candidate import GB, OLS, RF, RIDGE, ROOT, metrics, run, sha256


def validate_candidate(candidate):
    candidate = Path(candidate)
    manifest = json.loads((candidate / "model_manifest.json").read_text(encoding="utf-8"))
    protocol = manifest["evaluation_protocol"]
    split = ROOT / "data/split_ids_ablation.csv"
    if (
        protocol.get("quick_only") is not False
        or protocol.get("cohort") != "historical_iqr_filtered"
        or protocol.get("split_unit") != "property_group"
    ):
        raise ValueError("Require approved full primary grouped run")
    if (
        [manifest[k] for k in ("model_ready_rows", "train_rows", "test_rows")]
        != [523, 418, 105]
        or manifest["features"] != list(FEATURE_COLS)
        or manifest["sklearn_version"] != sklearn.__version__
    ):
        raise ValueError("Manifest not compatible")
    for file_name, key in [
        ("best_rf_model.pkl", "artifact_sha256"),
        ("metrics_summary.json", "metrics_sha256"),
        ("tuning_report.json", "tuning_sha256"),
        ("holdout_predictions.csv", "holdout_sha256"),
    ]:
        if sha256(candidate / file_name) != manifest.get(key):
            raise ValueError(f"Hash mismatch: {file_name}")
    from etl.normalize_survey import RAW_PATH

    if sha256(RAW_PATH) != protocol["raw_sha256"]:
        raise ValueError("Raw snapshot changed")
    m = json.loads((candidate / "metrics_summary.json").read_text(encoding="utf-8"))
    expected = {OLS, RIDGE, RF, GB}
    if set(m) != expected or manifest["best_algorithm"] != min(
        m, key=lambda name: (m[name]["CV_MAE_5Fold"], name)
    ):
        raise ValueError("Invalid selection")
    payload = load_holdout_payload(candidate / "holdout_predictions.csv", split, manifest)
    if set(payload["by_model"]) != expected:
        raise ValueError("Holdout model names differ")
    for name, rows in payload["by_model"].items():
        d = pd.DataFrame(rows)
        actual = metrics(d.actual_rp, d.predicted_rp)
        for key, value in actual.items():
            recorded = m[name][key]
            if (
                value is None
                or recorded is None
                or abs(value - recorded) > max(1e-6, abs(value) * 1e-10)
            ):
                raise ValueError(f"Metric differs: {name}/{key}")
    return manifest


def publish(candidate):
    candidate = Path(candidate)
    validate_candidate(candidate)
    paths = {
        "best_rf_model.pkl": "models/best_rf_model.pkl",
        "metrics_summary.json": "models/metrics_summary.json",
        "tuning_report.json": "models/tuning_report.json",
        "holdout_predictions.csv": "models/artifacts/holdout_predictions.csv",
        "model_manifest.json": "models/registry/model_manifest.json",
    }
    for name, rel in paths.items():
        dest = ROOT / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=dest.parent, delete=False) as f:
            temp = Path(f.name)
        try:
            shutil.copyfile(candidate / name, temp)
            os.replace(temp, dest)
        finally:
            temp.unlink(missing_ok=True)
    print("Published reviewed primary artifacts. Restart backend and run integration tests.")


def train_and_publish():
    """Canonical grouped training + validation + atomic publish entrypoint."""
    with tempfile.TemporaryDirectory(prefix="tobakost-grouped-") as tmp:
        out = Path(tmp) / "candidate"
        run(ROOT / "data/split_ids_ablation.csv", out)
        publish(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--publish", action="store_true")
    args = parser.parse_args()
    if args.publish:
        publish(args.candidate)
    else:
        validate_candidate(args.candidate)
        print("Candidate validated; nothing published")
