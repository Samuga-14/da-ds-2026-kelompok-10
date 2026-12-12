"""#111 helper: build an explicit holdout-only payload. No use of filtered warehouse rows.
Public payload returns privacy-safe aggregates (k-anonymous bins, n >= 5) without
individual row-level predictions to prevent re-identification against named records.
Individual pseudonymous rows require explicit `include_individual=True` authorization.
"""
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

MIN_AGGREGATE_BIN_SIZE = 5
TARGET_BIN_COUNT = 10


def _build_model_aggregate(part, *, min_bin_size=MIN_AGGREGATE_BIN_SIZE):
    ordered = part.sort_values(
        ["predicted_rp", "actual_rp", "id_kost"], kind="mergesort"
    ).reset_index(drop=True)
    n_rows = len(ordered)
    actual = ordered["actual_rp"].to_numpy(float)
    predicted = ordered["predicted_rp"].to_numpy(float)
    residual = ordered["residual_rp"].to_numpy(float)
    abs_err = np.abs(residual)
    rel_pct = np.abs(residual / actual) * 100.0

    n_bins = max(1, min(TARGET_BIN_COUNT, n_rows // min_bin_size))
    chunks = [
        ordered.iloc[indices]
        for indices in np.array_split(np.arange(n_rows), n_bins)
        if len(indices) > 0
    ]
    bins = []
    for idx, chunk in enumerate(chunks, start=1):
        bins.append(
            {
                "bin_index": idx,
                "bin_label": f"Kelompok {idx} (n={len(chunk)})",
                "n": int(len(chunk)),
                "actual_mean_rp": round(float(chunk["actual_rp"].mean()), 2),
                "predicted_mean_rp": round(float(chunk["predicted_rp"].mean()), 2),
                "residual_mean_rp": round(float(chunk["residual_rp"].mean()), 2),
                "residual_median_rp": round(float(chunk["residual_rp"].median()), 2),
                "abs_error_mean_rp": round(float(chunk["residual_rp"].abs().mean()), 2),
            }
        )

    q25, median, q75 = np.percentile(residual, [25, 50, 75])
    abs_median, abs_p90 = np.percentile(abs_err, [50, 90])
    within_6pct = int(np.sum(rel_pct <= 6.0))
    underpredicted = int(np.sum(residual > 0))
    overpredicted = int(np.sum(residual < 0))

    return {
        "n_test": int(n_rows),
        "residual_summary": {
            "mean_rp": round(float(np.mean(residual)), 2),
            "median_rp": round(float(median), 2),
            "std_rp": round(float(np.std(residual, ddof=1)) if n_rows > 1 else 0.0, 2),
            "q25_rp": round(float(q25), 2),
            "q75_rp": round(float(q75), 2),
            "iqr_rp": round(float(q75 - q25), 2),
            "mae_rp": round(float(np.mean(abs_err)), 2),
            "rmse_rp": round(float(np.sqrt(np.mean(residual**2))), 2),
            "mape_pct": round(float(np.mean(rel_pct)), 2),
            "abs_median_rp": round(float(abs_median), 2),
            "abs_p90_rp": round(float(abs_p90), 2),
            "within_6pct_count": within_6pct,
            "within_6pct_pct": round((within_6pct / n_rows) * 100.0, 2),
            "underpredicted_count": underpredicted,
            "overpredicted_count": overpredicted,
        },
        "actual_vs_pred_bins": bins,
    }


def load_holdout_payload(
    prediction_csv,
    split_csv,
    manifest,
    *,
    include_individual=False,
    min_bin_size=MIN_AGGREGATE_BIN_SIZE,
):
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
    if df.model.isna().any() or df.model.nunique() != 4:
        raise ValueError("Expected four models")
    if df.groupby("id_kost").actual_rp.nunique().max() != 1:
        raise ValueError("Actual price differs across models")

    aggregates_by_model = {}
    by_model = {}
    for name, part in df.groupby("model"):
        if set(part.id_kost) != ids or len(part) != manifest["test_rows"]:
            raise ValueError("Not the actual holdout")
        aggregates_by_model[name] = _build_model_aggregate(
            part, min_bin_size=min_bin_size
        )
        if include_individual:
            # Restricted to authorized internal/admin access; never exposed publicly.
            sorted_part = part.sort_values("id_kost").reset_index(drop=True)
            by_model[name] = [
                {"case": f"TEST_{i + 1:03d}", **{c: float(r[c]) for c in cols}}
                for i, r in sorted_part.iterrows()
            ]

    if manifest["best_algorithm"] not in aggregates_by_model:
        raise ValueError("Missing winner")

    payload = {
        "scope": "holdout_only",
        "privacy_mode": "individual_authorized"
        if include_individual
        else "aggregate_public",
        "individual_access_restricted": not include_individual,
        "min_bin_size": int(min_bin_size),
        "n_test": len(ids),
        "split_sha256": protocol["split_sha256"],
        "best_algorithm": manifest["best_algorithm"],
        "aggregates_by_model": aggregates_by_model,
    }
    if include_individual:
        payload["by_model"] = by_model
    return payload
