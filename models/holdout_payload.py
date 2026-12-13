"""#111 helper: build an explicit holdout-only payload. No use of filtered warehouse rows.
Public payload returns coarsened, privacy-safe aggregates (k-anonymous bins, n >= 10,
rounded to Rp 5.000 without single-row medians/quantiles) to prevent re-identification.
Individual pseudonymous rows require explicit `include_individual=True` authorization.
"""
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

MIN_AGGREGATE_BIN_SIZE = 10
TARGET_BIN_COUNT = 10
COARSEN_RP_STEP = 5000
COARSEN_PCT_STEP = 0.5


def _coarsen_rp(value, step=COARSEN_RP_STEP):
    return float(round(float(value) / step) * step)


def _coarsen_pct(value, step=COARSEN_PCT_STEP):
    return round(round(float(value) / step) * step, 1)


def _build_model_aggregate(part, *, min_bin_size=MIN_AGGREGATE_BIN_SIZE):
    ordered = part.sort_values(
        ["predicted_rp", "actual_rp", "id_kost"], kind="mergesort"
    ).reset_index(drop=True)
    n_rows = len(ordered)
    actual = ordered["actual_rp"].to_numpy(float)
    residual = ordered["residual_rp"].to_numpy(float)
    abs_err = np.abs(residual)
    rel_pct = np.abs(residual / actual) * 100.0

    effective_min = min(min_bin_size, n_rows)
    n_bins = max(1, min(TARGET_BIN_COUNT, n_rows // effective_min))
    chunks = [
        ordered.iloc[indices]
        for indices in np.array_split(np.arange(n_rows), n_bins)
        if len(indices) > 0
    ]
    bins = []
    for idx, chunk in enumerate(chunks, start=1):
        actual_mean = _coarsen_rp(chunk["actual_rp"].mean())
        predicted_mean = _coarsen_rp(chunk["predicted_rp"].mean())
        residual_mean = round(actual_mean - predicted_mean, 2)
        bins.append(
            {
                "bin_index": idx,
                "bin_label": f"Kelompok {idx} (n={len(chunk)})",
                "n": int(len(chunk)),
                "actual_mean_rp": actual_mean,
                "predicted_mean_rp": predicted_mean,
                "residual_mean_rp": residual_mean,
                "abs_error_mean_rp": _coarsen_rp(chunk["residual_rp"].abs().mean()),
            }
        )

    within_6pct_pct = (float(np.sum(rel_pct <= 6.0)) / n_rows) * 100.0
    underpredicted_pct = (float(np.sum(residual > 0)) / n_rows) * 100.0
    overpredicted_pct = (float(np.sum(residual < 0)) / n_rows) * 100.0

    # Omit single-row order statistics (median, quartiles, p90, min/max) and exact counts
    # so individual holdout rows cannot be uniquely re-identified from public summaries.
    return {
        "n_test": int(n_rows),
        "residual_summary": {
            "mean_rp": _coarsen_rp(np.mean(residual)),
            "mae_rp": _coarsen_rp(np.mean(abs_err)),
            "rmse_rp": _coarsen_rp(np.sqrt(np.mean(residual**2))),
            "mape_pct": _coarsen_pct(np.mean(rel_pct)),
            "within_6pct_pct": _coarsen_pct(within_6pct_pct),
            "underpredicted_pct": _coarsen_pct(underpredicted_pct),
            "overpredicted_pct": _coarsen_pct(overpredicted_pct),
            "coarsen_rp_step": COARSEN_RP_STEP,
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
        "min_bin_size": int(min(min_bin_size, len(ids))),
        "coarsen_rp_step": COARSEN_RP_STEP,
        "n_test": len(ids),
        "split_sha256": protocol["split_sha256"],
        "best_algorithm": manifest["best_algorithm"],
        "aggregates_by_model": aggregates_by_model,
    }
    if include_individual:
        payload["by_model"] = by_model
    return payload
