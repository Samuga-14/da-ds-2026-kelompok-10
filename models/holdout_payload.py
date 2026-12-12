"""#111 helper: build an explicit holdout-only payload. No use of filtered warehouse rows.
Call from backend after loading a trusted model manifest; keep CSV private if needed.
"""
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd


def load_holdout_payload(prediction_csv, split_csv, manifest):
    protocol = manifest.get("evaluation_protocol", {})
    if (
        protocol.get("quick_only") is not False
        or protocol.get("selection") != "minimum_mean_training_cv_mae"
    ):
        raise ValueError("Not an approved full grouped run")
    if hashlib.sha256(Path(split_csv).read_bytes()).hexdigest() != protocol.get(
        "split_sha256"
    ):
        raise ValueError("Split hash mismatch")
    if hashlib.sha256(Path(prediction_csv).read_bytes()).hexdigest() != manifest.get(
        "holdout_sha256"
    ):
        raise ValueError("Holdout artifact hash mismatch")
    split = pd.read_csv(split_csv, dtype={"id_kost": str})
    if not split.id_kost.is_unique or not split.bagian.isin(["train", "test"]).all():
        raise ValueError("Invalid split")
    if set(split.loc[split.bagian.eq("train"), "grup_kos"]) & set(
        split.loc[split.bagian.eq("test"), "grup_kos"]
    ):
        raise ValueError("Group overlap")
    ids = set(split.loc[split.bagian.eq("test"), "id_kost"])
    df = pd.read_csv(prediction_csv, dtype={"id_kost": str})
    cols = ["actual_rp", "predicted_rp", "residual_rp"]
    if df.duplicated(["id_kost", "model"]).any() or not np.isfinite(df[cols]).all().all():
        raise ValueError("Invalid holdout predictions")
    if not np.allclose(df.actual_rp - df.predicted_rp, df.residual_rp, rtol=0, atol=0.01):
        raise ValueError("Residual mismatch")
    if (df.actual_rp <= 0).any():
        raise ValueError("Invalid actual prices")
    by_model = {}
    if df.model.isna().any() or df.model.nunique() != 4:
        raise ValueError("Expected four models")
    if df.groupby("id_kost").actual_rp.nunique().max() != 1:
        raise ValueError("Actual price differs across models")
    for name, part in df.groupby("model"):
        if set(part.id_kost) != ids or len(part) != manifest["test_rows"]:
            raise ValueError("Not the actual holdout")
        # Use run-local labels, no property name or direct raw identifier in public payload.
        part = part.sort_values("id_kost").reset_index(drop=True)
        by_model[name] = [
            {"case": f"TEST_{i + 1:03d}", **{c: float(r[c]) for c in cols}}
            for i, r in part.iterrows()
        ]
    if manifest["best_algorithm"] not in by_model:
        raise ValueError("Missing winner")
    return {
        "scope": "holdout_only",
        "n_test": len(ids),
        "split_sha256": protocol["split_sha256"],
        "best_algorithm": manifest["best_algorithm"],
        "by_model": by_model,
    }
