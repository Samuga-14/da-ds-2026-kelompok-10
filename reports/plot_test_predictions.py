"""Generate privacy-safe aggregate holdout actual-vs-predicted and residual diagnostics (#38).

Reads saved holdout predictions from a verified experiment run without refitting
any model or fabricating rows. Enforces exact test-ID coverage against the
grouped split manifest (`data/split_ids_ablation.csv`) and validates residual
sign (`e = actual_rp - predicted_rp`).

Public outputs follow data access policy #42:
- Only k-anonymous aggregate bin plots and tables (min_bin_size >= 10, Rupiah
  coarsened to Rp5.000).
- Zero individual scatter plots, zero individual extreme-case tables, and zero
  single-observation min/max extrema.
- Detailed per-observation diagnostics can only be written when `--internal-output`
  is explicitly specified for private/gitignored storage.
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


def build_aggregate_residual_bins(
    df: pd.DataFrame,
    *,
    min_bin_size: int = MIN_BIN_SIZE,
    coarsen_step: int = COARSEN_RP_STEP,
) -> pd.DataFrame:
    """Group holdout predictions into k-anonymous predicted-price bins."""
    if len(df) < min_bin_size:
        raise ValueError(
            f"At least {min_bin_size} holdout observations are required for aggregate bins."
        )
    ordered = df.sort_values("predicted_rp", kind="mergesort").reset_index(drop=True)
    n_rows = len(ordered)
    n_bins = max(1, min(10, n_rows // min_bin_size))
    chunks = np.array_split(np.arange(n_rows), n_bins)

    records = []
    for bin_idx, indices in enumerate(chunks, start=1):
        sub = ordered.iloc[indices]
        if len(sub) < min_bin_size:
            raise ValueError("Aggregate bin size fell below min_bin_size.")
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


def _plot_aggregate_actual_vs_predicted(
    bins_df: pd.DataFrame,
    model: str,
    n_test: int,
    output_path: Path,
) -> None:
    fig, ax = plt.subplots(figsize=(8, 5.5))
    ax.scatter(
        bins_df["actual_mean_rp"],
        bins_df["predicted_mean_rp"],
        s=bins_df["n"] * 10,
        alpha=0.85,
        color="#2563eb",
        edgecolors="black",
        linewidths=0.6,
        label=f"Rata-rata {len(bins_df)} kelompok agregat (n={n_test}, min n>=10)",
    )
    for _, row in bins_df.iterrows():
        ax.annotate(
            f"K{int(row['bin_index'])}",
            (row["actual_mean_rp"], row["predicted_mean_rp"]),
            textcoords="offset points",
            xytext=(5, 4),
            fontsize=8,
        )
    lo = min(float(bins_df["actual_mean_rp"].min()), float(bins_df["predicted_mean_rp"].min()))
    hi = max(float(bins_df["actual_mean_rp"].max()), float(bins_df["predicted_mean_rp"].max()))
    ax.plot([lo, hi], [lo, hi], "--", color="#dc2626", linewidth=1.8, label="Garis ideal: Y = Y_hat")
    ax.set(
        xlabel="Rata-rata Harga Aktual Kelompok (Rp/bulan, bulat Rp5.000)",
        ylabel="Rata-rata Harga Prediksi Kelompok (Rp/bulan, bulat Rp5.000)",
        title=f"Actual vs Predicted Agregat (Holdout) — {model} | {len(bins_df)} kelompok (n={n_test})",
    )
    ax.grid(alpha=0.25)
    ax.legend()
    fig.tight_layout()
    fig.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(fig)


def _plot_aggregate_residuals(
    bins_df: pd.DataFrame,
    model: str,
    n_test: int,
    output_path: Path,
) -> None:
    fig, ax = plt.subplots(figsize=(8, 4.8))
    colors = ["#059669" if val >= 0 else "#d97706" for val in bins_df["residual_mean_rp"]]
    ax.scatter(
        bins_df["predicted_mean_rp"],
        bins_df["residual_mean_rp"],
        s=bins_df["n"] * 10,
        c=colors,
        alpha=0.85,
        edgecolors="black",
        linewidths=0.6,
        label=f"Rata-rata residual kelompok e = Y - Y_hat ({len(bins_df)} kelompok, n={n_test})",
    )
    for _, row in bins_df.iterrows():
        ax.annotate(
            f"K{int(row['bin_index'])}",
            (row["predicted_mean_rp"], row["residual_mean_rp"]),
            textcoords="offset points",
            xytext=(5, 4),
            fontsize=8,
        )
    ax.axhline(0, linestyle="--", color="#dc2626", linewidth=1.8, label="Residual = 0")
    ax.set(
        xlabel="Rata-rata Harga Prediksi Kelompok (Rp/bulan, bulat Rp5.000)",
        ylabel="Rata-rata Residual Kelompok: Aktual - Prediksi (Rp)",
        title=f"Residual Plot Agregat (Holdout) — {model} | {len(bins_df)} kelompok (n={n_test})",
    )
    ax.grid(alpha=0.25)
    ax.legend()
    fig.tight_layout()
    fig.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(fig)


def _write_internal_diagnostics(
    df: pd.DataFrame,
    model: str,
    internal_output: Path,
    prefix: str,
    overwrite: bool,
) -> None:
    if internal_output.exists() and not overwrite:
        raise FileExistsError(f"Internal output directory already exists: {internal_output}")
    internal_output.mkdir(parents=True, exist_ok=True)
    cols = ["id_kost", "actual_rp", "predicted_rp", "residual_rp", "abs_error_rp"]
    df.nlargest(10, "abs_error_rp")[cols].to_csv(
        internal_output / f"{prefix}top10_abs_error_internal.csv", index=False
    )
    extremes = pd.concat(
        [
            df.loc[df["residual_rp"] > 0].nlargest(5, "residual_rp"),
            df.loc[df["residual_rp"] < 0].nsmallest(5, "residual_rp"),
        ]
    )
    extremes[cols].to_csv(
        internal_output / f"{prefix}extreme_signed_residuals_internal.csv", index=False
    )


def run(
    source: Path,
    model: str,
    output: Path,
    manifest: Path,
    *,
    prefix: str = "",
    overwrite: bool = False,
    internal_output: Path | None = None,
) -> dict:
    """Validate holdout predictions and render privacy-safe aggregate diagnostics."""
    df = load_verified_holdout_predictions(source, model, manifest)

    if output.exists() and not overwrite:
        raise FileExistsError(f"Output directory already exists: {output}")
    output.mkdir(parents=True, exist_ok=True)

    bins_df = build_aggregate_residual_bins(df)
    scatter_path = output / f"{prefix}actual_vs_predicted_aggregate.png"
    residual_path = output / f"{prefix}residual_aggregate.png"
    bins_path = output / f"{prefix}residual_bins_aggregate.csv"
    summary_path = output / f"{prefix}residual_summary_aggregate.json"

    _plot_aggregate_actual_vs_predicted(bins_df, model, len(df), scatter_path)
    _plot_aggregate_residuals(bins_df, model, len(df), residual_path)
    bins_df.to_csv(bins_path, index=False)

    highest_pos = bins_df.loc[bins_df["residual_mean_rp"].idxmax()].to_dict()
    lowest_neg = bins_df.loc[bins_df["residual_mean_rp"].idxmin()].to_dict()

    summary = {
        "model": model,
        "privacy_mode": "aggregate_public",
        "n_test": int(len(df)),
        "bin_count": int(len(bins_df)),
        "min_bin_size": MIN_BIN_SIZE,
        "coarsen_rp_step": COARSEN_RP_STEP,
        "mae_rp": round(float(df["abs_error_rp"].mean()), 2),
        "rmse_rp": round(float(np.sqrt(np.mean(np.square(df["residual_rp"])))), 2),
        "mean_residual_rp": _coarsen_rp(df["residual_rp"].mean()),
        "std_residual_rp": _coarsen_rp(df["residual_rp"].std(ddof=0)),
        "positive_bin_count": int((bins_df["residual_mean_rp"] > 0).sum()),
        "negative_bin_count": int((bins_df["residual_mean_rp"] < 0).sum()),
        "highest_positive_bin": {
            "bin_label": str(highest_pos["bin_label"]),
            "residual_mean_rp": float(highest_pos["residual_mean_rp"]),
            "abs_error_mean_rp": float(highest_pos["abs_error_mean_rp"]),
        },
        "lowest_negative_bin": {
            "bin_label": str(lowest_neg["bin_label"]),
            "residual_mean_rp": float(lowest_neg["residual_mean_rp"]),
            "abs_error_mean_rp": float(lowest_neg["abs_error_mean_rp"]),
        },
        "privacy_note": (
            "Public output contains only k-anonymous aggregate bins (n >= 10, rounded "
            "to Rp5.000). No individual scatter points, individual extreme rows, or "
            "single-observation min/max extrema are published (Policy #42)."
        ),
    }
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    if internal_output is not None:
        _write_internal_diagnostics(df, model, internal_output, prefix, overwrite)

    print(
        f"model={model} | n={len(df)} | bins={len(bins_df)} | "
        f"MAE=Rp{summary['mae_rp']:,.2f} | mean_residual_bulat=Rp{summary['mean_residual_rp']:,.0f}"
    )
    return {
        "summary": summary,
        "scatter_path": scatter_path,
        "residual_path": residual_path,
        "bins_path": bins_path,
        "summary_path": summary_path,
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
    parser.add_argument(
        "--internal-output",
        type=Path,
        default=None,
        help="Optional gitignored directory for private per-case diagnostics (Policy #42).",
    )
    args = parser.parse_args()
    run(
        args.predictions,
        args.model,
        args.output,
        args.split,
        prefix=args.prefix,
        overwrite=args.overwrite,
        internal_output=args.internal_output,
    )


if __name__ == "__main__":
    main()
