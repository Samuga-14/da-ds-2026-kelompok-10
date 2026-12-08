
"""
Generate MLR actual-vs-predicted and residual plots.

Issue #38 - TobaKost
Residual definition:
    e = Y_actual - Y_predicted
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


# Ensure project root is available when script runs directly.
BASE_DIR = Path(__file__).resolve().parents[1]
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from models.mlr_hedonic import STAGING_PATH, fit_mlr_hedonic


DEFAULT_OUTPUT_DIR = (
    BASE_DIR / "reports" / "figures" / "issue-18"
)


def build_residual_frame(
    y_true,
    y_pred,
    identifiers: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """Build a validated table containing actual, predicted, and residual."""

    actual = np.asarray(y_true, dtype=float).reshape(-1)
    predicted = np.asarray(y_pred, dtype=float).reshape(-1)

    if actual.size == 0:
        raise ValueError("Data residual tidak boleh kosong.")

    if actual.size != predicted.size:
        raise ValueError(
            "Jumlah data aktual dan prediksi harus sama."
        )

    if not np.isfinite(actual).all():
        raise ValueError("Data aktual mengandung nilai non-finite.")

    if not np.isfinite(predicted).all():
        raise ValueError("Data prediksi mengandung nilai non-finite.")

    frame = pd.DataFrame({
        "harga_aktual": actual,
        "harga_prediksi": predicted,
        "residual": actual - predicted,
    })

    if identifiers is not None:
        ids = identifiers.reset_index(drop=True).copy()

        if len(ids) != len(frame):
            raise ValueError(
                "Jumlah identifier harus sama dengan jumlah residual."
            )

        frame = pd.concat(
            [ids, frame],
            axis=1,
        )

    return frame


def select_extreme_residuals(
    residual_df: pd.DataFrame,
    top_n: int = 5,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Select:
    - Largest positive residuals: actual price above model estimate.
    - Largest negative residuals: actual price below model estimate.
    """

    if not isinstance(top_n, int) or top_n <= 0:
        raise ValueError("top_n harus berupa bilangan bulat positif.")

    if "residual" not in residual_df.columns:
        raise ValueError("Kolom residual tidak ditemukan.")

    positive = residual_df.loc[
        residual_df["residual"] > 0
    ].nlargest(top_n, "residual").copy()

    negative = residual_df.loc[
        residual_df["residual"] < 0
    ].nsmallest(top_n, "residual").copy()

    return positive, negative


def plot_actual_vs_predicted(
    residual_df: pd.DataFrame,
    output_path: Path,
) -> None:
    """Create actual versus predicted scatter plot with ideal line."""

    actual = residual_df["harga_aktual"].to_numpy()
    predicted = residual_df["harga_prediksi"].to_numpy()

    fig, ax = plt.subplots(figsize=(9, 6))

    ax.scatter(
        actual,
        predicted,
        alpha=0.75,
        edgecolors="black",
        linewidths=0.4,
        label="Data testing",
    )

    lower = min(actual.min(), predicted.min())
    upper = max(actual.max(), predicted.max())

    if lower == upper:
        lower -= 1
        upper += 1

    # Ideal prediction: predicted value equals actual value.
    ax.plot(
        [lower, upper],
        [lower, upper],
        linestyle="--",
        linewidth=2,
        label="Garis prediksi ideal (Y = Y_hat)",
    )

    ax.set_title("MLR: Actual vs Predicted")
    ax.set_xlabel("Harga aktual (Rupiah)")
    ax.set_ylabel("Harga prediksi (Rupiah)")
    ax.legend()
    ax.grid(alpha=0.25)

    fig.tight_layout()
    fig.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(fig)


def plot_residuals(
    residual_df: pd.DataFrame,
    output_path: Path,
) -> None:
    """Create residual plot with horizontal zero-residual reference."""

    predicted = residual_df["harga_prediksi"].to_numpy()
    residual = residual_df["residual"].to_numpy()

    fig, ax = plt.subplots(figsize=(9, 6))

    ax.scatter(
        predicted,
        residual,
        alpha=0.75,
        edgecolors="black",
        linewidths=0.4,
    )

    ax.axhline(
        y=0,
        color="red",
        linestyle="--",
        linewidth=2,
        label="Residual = 0",
    )

    ax.set_title("MLR: Residual Plot")
    ax.set_xlabel("Harga prediksi (Rupiah)")
    ax.set_ylabel("Residual (Rupiah)")
    ax.legend()
    ax.grid(alpha=0.25)

    fig.tight_layout()
    fig.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(fig)


def run_analysis(
    staging_path: Path = STAGING_PATH,
    output_dir: Path = DEFAULT_OUTPUT_DIR,
    top_n: int = 5,
) -> dict:
    """Train MLR, evaluate test residuals, and save plots and extreme cases."""

    staging_path = Path(staging_path)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Reuse the existing MLR implementation.
    result = fit_mlr_hedonic(
        staging_path=staging_path,
        output_json_path=None,
    )

    # Recover the matching model-ready rows and test identifiers.
    raw_df = pd.read_csv(staging_path)

    model_df = raw_df.loc[
        raw_df["model_ready"].eq(1)
    ].copy().reset_index(drop=True)

    test_indices = result["y_test"].index
    test_rows = model_df.loc[test_indices].copy()

    identifier_candidates = [
        "id_kost",
        "kode_unit_kos",
        "nama_kost",
        "nama_kos",
        "kecamatan",
    ]

    identifier_cols = [
        col for col in identifier_candidates
        if col in test_rows.columns
    ]

    identifiers = test_rows[identifier_cols]

    residual_df = build_residual_frame(
        y_true=result["y_test"].to_numpy(),
        y_pred=result["y_pred_test"],
        identifiers=identifiers,
    )

    # Generate requested figures.
    scatter_path = (
        output_dir / "01_scatter_actual_vs_predicted_mlr.png"
    )
    residual_path = (
        output_dir / "02_residual_plot_epsilon.png"
    )

    plot_actual_vs_predicted(residual_df, scatter_path)
    plot_residuals(residual_df, residual_path)

    # Identify extreme residual cases.
    overpriced, worth_it = select_extreme_residuals(
        residual_df,
        top_n=top_n,
    )

    overpriced = overpriced.copy()
    overpriced["kategori_residual"] = "Lebih mahal dari estimasi"

    worth_it = worth_it.copy()
    worth_it["kategori_residual"] = "Lebih murah dari estimasi"

    extreme_cases = pd.concat(
        [overpriced, worth_it],
        ignore_index=True,
    )

    csv_path = output_dir / "03_top10_residual_cases.csv"
    extreme_cases.to_csv(csv_path, index=False)

    return {
        "summary": result["summary"],
        "residual_df": residual_df,
        "overpriced": overpriced,
        "worth_it": worth_it,
        "scatter_path": scatter_path,
        "residual_path": residual_path,
        "csv_path": csv_path,
    }


def main() -> None:
    output = run_analysis()
    summary = output["summary"]
    residuals = output["residual_df"]["residual"]

    print("\n===== MLR RESIDUAL ANALYSIS =====")
    print("Model-ready rows :", summary["model_ready_rows"])
    print("Training rows    :", summary["train_rows"])
    print("Testing rows     :", summary["test_rows"])
    print("Features         :", summary["n_features"])

    print("\n===== RESIDUAL SUMMARY =====")
    print(f"Mean residual: Rp {residuals.mean():,.2f}")
    print(f"Std residual : Rp {residuals.std():,.2f}")
    print(f"Minimum      : Rp {residuals.min():,.2f}")
    print(f"Maximum      : Rp {residuals.max():,.2f}")

    print("\n===== 5 LARGEST POSITIVE RESIDUALS =====")
    print(output["overpriced"].to_string(index=False))

    print("\n===== 5 LARGEST NEGATIVE RESIDUALS =====")
    print(output["worth_it"].to_string(index=False))

    print("\n===== OUTPUT FILES =====")
    print(output["scatter_path"])
    print(output["residual_path"])
    print(output["csv_path"])

    print("\nMLR residual analysis completed successfully.")


if __name__ == "__main__":
    main()
