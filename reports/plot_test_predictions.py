"""Plot verified holdout actual-vs-predicted and residual diagnostics (#38).

Reads saved holdout predictions from a verified experiment run without refitting
any model or fabricating rows. Enforces exact test-ID coverage against the
grouped split manifest (`data/split_ids_ablation.csv`), validates residual sign
(`e = actual_rp - predicted_rp`), and exports privacy-safe anonymized extreme
residual summaries and aggregate residual bins for public documentation.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

COARSEN_RP_STEP = 5000
MIN_BIN_SIZE = 10


def _coarsen_rp(value: float, step: int = COARSEN_RP_STEP) -> float:
    return float(round(float(value) / step) * step)


def load_verified_holdout_predictions(
    source: Path,
    model: str,
    manifest: Path,
) -> pd.DataFrame:
    """Load and validate holdout predictions for one model against split IDs."""
    df = pd.read_csv(source, dtype={"id_kost": str})
    df = df.loc[df["model"].eq(model)].copy()

    expected_df = pd.read_csv(manifest, dtype={"id_kost": str})
    expected_ids = expected_df.loc[expected_df["bagian"].eq("test"), "id_kost"]

    if (
        df.empty
        or not df["id_kost"].is_unique
        or set(df["id_kost"]) != set(expected_ids)
        or len(df) != len(expected_ids)
    ):
        raise ValueError(
            "Predictions do not cover exactly the manifest test IDs."
        )

    for col in ("actual_rp", "predicted_rp"):
        df[col] = pd.to_numeric(df[col], errors="raise")
        if not np.isfinite(df[col]).all():
            raise ValueError(f"Nonfinite values found in '{col}'.")

    if not df["actual_rp"].gt(0).all():
        raise ValueError("Nonpositive target values found in 'actual_rp'.")

    df["residual_rp"] = df["actual_rp"] - df["predicted_rp"]
    df["abs_error_rp"] = df["residual_rp"].abs()
    return df.reset_index(drop=True)


def build_anonymized_extreme_residuals(
    df: pd.DataFrame,
    *,
    top_n: int = 5,
    coarsen_step: int = COARSEN_RP_STEP,
) -> pd.DataFrame:
    """Create privacy-safe anonymized extreme positive/negative residual table.

    Strips all kos names, raw IDs, and district identifiers, replacing them with
    sequential pseudonymous rank labels and Rupiah values rounded to `coarsen_step`.
    """
    if not isinstance(top_n, int) or top_n <= 0:
        raise ValueError("top_n must be a positive integer.")

    pos = df.loc[df["residual_rp"] > 0].nlargest(top_n, "residual_rp").copy()
    neg = df.loc[df["residual_rp"] < 0].nsmallest(top_n, "residual_rp").copy()

    rows = []
    for idx, (_, row) in enumerate(pos.iterrows(), start=1):
        rows.append(
            {
                "kasus_anonim": f"HOLD_POS_{idx:02d}",
                "arah_residual": "Positif (aktual > prediksi)",
                "harga_aktual_bulat_rp": _coarsen_rp(row["actual_rp"], coarsen_step),
                "harga_prediksi_bulat_rp": _coarsen_rp(row["predicted_rp"], coarsen_step),
                "residual_bulat_rp": _coarsen_rp(row["residual_rp"], coarsen_step),
                "abs_error_bulat_rp": _coarsen_rp(row["abs_error_rp"], coarsen_step),
            }
        )
    for idx, (_, row) in enumerate(neg.iterrows(), start=1):
        rows.append(
            {
                "kasus_anonim": f"HOLD_NEG_{idx:02d}",
                "arah_residual": "Negatif (aktual < prediksi)",
                "harga_aktual_bulat_rp": _coarsen_rp(row["actual_rp"], coarsen_step),
                "harga_prediksi_bulat_rp": _coarsen_rp(row["predicted_rp"], coarsen_step),
                "residual_bulat_rp": _coarsen_rp(row["residual_rp"], coarsen_step),
                "abs_error_bulat_rp": _coarsen_rp(row["abs_error_rp"], coarsen_step),
            }
        )
    return pd.DataFrame(rows)


def build_aggregate_residual_bins(
    df: pd.DataFrame,
    *,
    min_bin_size: int = MIN_BIN_SIZE,
    coarsen_step: int = COARSEN_RP_STEP,
) -> pd.DataFrame:
    """Group holdout predictions into k-anonymous predicted-price bins."""
    ordered = df.sort_values("predicted_rp", kind="mergesort").reset_index(drop=True)
    n_rows = len(ordered)
    n_bins = max(1, min(10, n_rows // min_bin_size))
    chunks = np.array_split(np.arange(n_rows), n_bins)

    records = []
    for bin_idx, indices in enumerate(chunks, start=1):
        sub = ordered.iloc[indices]
        records.append(
            {
                "bin_index": bin_idx,
                "bin_label": f"Kelompok {bin_idx} (n={len(sub)})",
                "n": int(len(sub)),
                "actual_mean_rp": _coarsen_rp(sub["actual_rp"].mean(), coarsen_step),
                "predicted_mean_rp": _coarsen_rp(sub["predicted_rp"].mean(), coarsen_step),
                "residual_mean_rp": _coarsen_rp(sub["residual_rp"].mean(), coarsen_step),
                "abs_error_mean_rp": _coarsen_rp(sub["abs_error_rp"].mean(), coarsen_step),
            }
        )
    return pd.DataFrame(records)


def run(
    source: Path,
    model: str,
    output: Path,
    manifest: Path,
    *,
    prefix: str = "",
    overwrite: bool = False,
    top_n: int = 5,
) -> dict:
    """Validate holdout predictions and render scatter, residual, and anonymized summaries."""
    df = load_verified_holdout_predictions(source, model, manifest)

    if output.exists() and not overwrite:
        raise FileExistsError(f"Output directory already exists: {output}")
    output.mkdir(parents=True, exist_ok=True)

    scatter_name = f"{prefix}actual_vs_predicted.png"
    residual_name = f"{prefix}residual.png"
    extremes_name = f"{prefix}extreme_residuals_anonymized.csv"
    bins_name = f"{prefix}residual_bins_aggregate.csv"
    summary_name = f"{prefix}residual_summary.json"

    scatter_path = output / scatter_name
    residual_path = output / residual_name
    extremes_path = output / extremes_name
    bins_path = output / bins_name
    summary_path = output / summary_name

    # Plot 1: Actual vs Predicted with ideal line y = x
    fig, ax = plt.subplots(figsize=(8, 5.5))
    ax.scatter(
        df["actual_rp"],
        df["predicted_rp"],
        alpha=0.7,
        edgecolors="black",
        linewidths=0.4,
        label=f"Holdout grouped (n={len(df)})",
    )
    lo = min(float(df["actual_rp"].min()), float(df["predicted_rp"].min()))
    hi = max(float(df["actual_rp"].max()), float(df["predicted_rp"].max()))
    ax.plot([lo, hi], [lo, hi], "--", color="#dc2626", linewidth=1.8, label="Garis ideal: Y = Y_hat")
    ax.set(
        xlabel="Harga Aktual (Rp/bulan)",
        ylabel="Harga Prediksi (Rp/bulan)",
        title=f"Actual vs Predicted (Grouped Holdout) — {model} | n={len(df)}",
    )
    ax.grid(alpha=0.25)
    ax.legend()
    fig.tight_layout()
    fig.savefig(scatter_path, dpi=300, bbox_inches="tight")
    plt.close(fig)

    # Plot 2: Residual (actual - predicted) vs Predicted with reference e = 0
    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.scatter(
        df["predicted_rp"],
        df["residual_rp"],
        alpha=0.7,
        edgecolors="black",
        linewidths=0.4,
        label=f"Residual e = Y - Y_hat (n={len(df)})",
    )
    ax.axhline(0, linestyle="--", color="#dc2626", linewidth=1.8, label="Residual = 0")
    ax.set(
        xlabel="Harga Prediksi (Rp/bulan)",
        ylabel="Residual: Aktual - Prediksi (Rp)",
        title=f"Residual Plot (Grouped Holdout) — {model} | n={len(df)}",
    )
    ax.grid(alpha=0.25)
    ax.legend()
    fig.tight_layout()
    fig.savefig(residual_path, dpi=300, bbox_inches="tight")
    plt.close(fig)

    extremes_df = build_anonymized_extreme_residuals(df, top_n=top_n)
    bins_df = build_aggregate_residual_bins(df)
    extremes_df.to_csv(extremes_path, index=False)
    bins_df.to_csv(bins_path, index=False)

    summary = {
        "model": model,
        "n_test": int(len(df)),
        "mae_rp": round(float(df["abs_error_rp"].mean()), 2),
        "rmse_rp": round(float(np.sqrt(np.mean(np.square(df["residual_rp"])))), 2),
        "mean_residual_rp": round(float(df["residual_rp"].mean()), 2),
        "std_residual_rp": round(float(df["residual_rp"].std(ddof=0)), 2),
        "min_residual_rp": round(float(df["residual_rp"].min()), 2),
        "max_residual_rp": round(float(df["residual_rp"].max()), 2),
        "positive_count": int((df["residual_rp"] > 0).sum()),
        "negative_count": int((df["residual_rp"] < 0).sum()),
        "privacy_note": (
            "Extreme cases and bin aggregates are anonymized (no kos names, raw IDs, "
            "or district columns) and rounded to Rp5.000."
        ),
    }
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print(
        f"model={model} | n={len(df)} | MAE=Rp{summary['mae_rp']:,.2f} | "
        f"mean_residual=Rp{summary['mean_residual_rp']:,.2f}"
    )
    return {
        "summary": summary,
        "scatter_path": scatter_path,
        "residual_path": residual_path,
        "extremes_path": extremes_path,
        "bins_path": bins_path,
        "summary_path": summary_path,
        "extremes_df": extremes_df,
        "bins_df": bins_df,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--predictions", type=Path, required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--split", type=Path, required=True)
    parser.add_argument("--prefix", default="")
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--top-n", type=int, default=5)
    args = parser.parse_args()
    run(
        args.predictions,
        args.model,
        args.output,
        args.split,
        prefix=args.prefix,
        overwrite=args.overwrite,
        top_n=args.top_n,
    )


if __name__ == "__main__":
    main()
