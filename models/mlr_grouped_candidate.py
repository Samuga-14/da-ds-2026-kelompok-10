"""Grouped hedonic Multiple Linear Regression (OLS & Ridge) experiment (#29/#38).

Preserves Samuel's historical random-split module (`models/mlr_hedonic.py`) and
`models/mlr_coefficients.json` intact. Uses the approved property-grouped split
(`data/split_ids_ablation.csv`, Issue #132) with fold-local distance median
imputation, fold-local tenant status mode imputation, and train-only district
dummy encoding (`Balige` reference baseline when present).

This 40-feature hedonic specification is strictly separated from the 21-feature
production model contract (`models/features.py:FEATURE_COLS`).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from etl.normalize_survey import RAW_PATH, read_evaluation_survey
from models.grouped_evaluation import impute_fold_distances, load_evaluation_rows
from models.mlr_hedonic import (
    DEFAULT_CORE_FEATURES,
    REFERENCE_BASELINES,
    compute_regression_metrics,
)
from models.train_grouped_candidate import (
    OLS,
    RIDGE,
    TARGET,
    checked_split,
    fit_candidates,
    git_head,
    sha256,
    verify_reproduction,
)

EXCLUDED_FEATURES_DOCUMENTATION = {
    "harga_sewa": "Kolom harga mentah sebelum normalisasi bulanan; sumber kebocoran target langsung.",
    "id_kost, kode_unit_kos, nama_kost, desa_kelurahan, source_url": (
        "Kolom identitas/teks/URL yang bukan prediktor hedonik dan dapat memicu overfitting atau risiko privasi."
    ),
    "latitude, longitude": (
        "Koordinat presisi tinggi dikeluarkan untuk mencegah leakage lokasi individual; variasi wilayah diwakili dummy kecamatan."
    ),
    "pred_*, selisih_*, abs_error": "Output prediksi/residual model lain; bukan fitur input.",
    "kategori_referensi_dummy": (
        "Baseline drop_first (kecamatan=Balige, penghuni=Putra, status_penyewa=Pekerja, "
        "keamanan=Tidak Ada, parkir=Tidak Ada, dapur=Tidak Ada Fasilitas Dapur, "
        "aturan_jam_malam=Ada Batas Jam Malam) dikeluarkan untuk menghindari dummy-variable trap."
    ),
}

OBSERVED_DISTANCE_COLUMNS = {
    "jarak_kampus_sekolah_tempatkerja_m",
    "jarak_pasar_minimarket_m",
    "jarak_jalan_raya_m",
}


def hedonic_rows(include_price_outliers: bool = False) -> pd.DataFrame:
    """Load verified evaluation rows and attach canonical staging hedonic flags.

    Observed distances and `status_penyewa_observed` remain raw from
    `load_evaluation_rows` so imputation is strictly fitted inside each
    training fold.
    """
    rows = load_evaluation_rows(include_price_outliers=include_price_outliers)
    canonical, _ = read_evaluation_survey(RAW_PATH)
    accepted = canonical.loc[canonical["accepted_for_analysis"].eq(1)].copy()
    accepted["id_kost"] = [f"KOST_{i:04d}" for i in range(1, len(accepted) + 1)]
    accepted = accepted.set_index("id_kost").loc[rows["id_kost"]].reset_index()

    if (
        not np.allclose(accepted[TARGET], rows[TARGET])
        or accepted["kecamatan"].astype(str).tolist() != rows["kecamatan"].astype(str).tolist()
    ):
        raise ValueError("Hedonic source differs from verified warehouse IDs.")

    out = rows.copy()
    for col in DEFAULT_CORE_FEATURES:
        if col not in OBSERVED_DISTANCE_COLUMNS:
            out[col] = accepted[col].to_numpy()
    return out


def _series_mode(series: pd.Series) -> str:
    modes = series.dropna().mode()
    if modes.empty:
        raise ValueError("No training tenant status available for mode imputation.")
    return str(modes.iloc[0])


def design_pair(fit: pd.DataFrame, val: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Build train/validation hedonic design matrices using fit-only statistics."""
    fit_imp, val_imp = impute_fold_distances(fit, val)

    fit_status = fit_imp["status_penyewa_observed"].replace(r"^\s*$", np.nan, regex=True)
    global_mode = _series_mode(fit_status)
    district_mode = {
        str(k): _series_mode(g)
        for k, g in fit_status.groupby(fit_imp["kecamatan"])
        if g.notna().any()
    }

    districts = sorted(fit_imp["kecamatan"].astype(str).unique())
    baseline = "Balige" if "Balige" in districts else districts[0]

    result = []
    for frame in (fit_imp, val_imp):
        status = (
            frame["status_penyewa_observed"]
            .replace(r"^\s*$", np.nan, regex=True)
            .fillna(frame["kecamatan"].astype(str).map(district_mode))
            .fillna(global_mode)
        )
        design = frame[DEFAULT_CORE_FEATURES].copy()
        for col, label in (
            ("penyewa_mahasiswa", "Mahasiswa"),
            ("penyewa_pelajar", "Pelajar"),
            ("penyewa_keluarga", "Keluarga"),
        ):
            design[col] = status.eq(label).astype(int)
        for district in districts:
            if district != baseline:
                design[f"kec_{district}"] = frame["kecamatan"].astype(str).eq(district).astype(int)
        result.append(design.apply(pd.to_numeric, errors="raise").astype(float))
    return result[0], result[1]


def run(
    split: Path,
    output: Path,
    *,
    include_price_outliers: bool = False,
    save_holdout_predictions: bool = True,
) -> dict:
    """Run grouped hedonic OLS & Ridge experiment and persist verified outputs."""
    if output.exists():
        raise FileExistsError(f"Output directory must be new: {output}")

    rows = hedonic_rows(include_price_outliers=include_price_outliers)
    manifest = pd.read_csv(split, dtype={"id_kost": str, "grup_kos": str})
    verify_reproduction(rows, manifest)
    expected_n = 544 if include_price_outliers else 523
    train, test = checked_split(rows, manifest, expected_n)

    specs = {
        OLS: (LinearRegression(), {}),
        RIDGE: (
            make_pipeline(StandardScaler(), Ridge()),
            {"ridge__alpha": [0.5, 1.0, 2.0, 5.0, 10.0, 20.0, 50.0]},
        ),
    }
    winner, trained, test_metrics, tuning, cv_df, pred_df, features = fit_candidates(
        train, test, design_pair, specs
    )

    ols = trained[OLS]
    pipe = trained[RIDGE]
    scaler = pipe.named_steps["standardscaler"]
    ridge = pipe.named_steps["ridge"]

    # Convert standardized Ridge coefficients back to original Rupiah-per-unit scale.
    ridge_slopes = ridge.coef_ / scaler.scale_
    ridge_intercept = float(ridge.intercept_ - np.dot(ridge_slopes, scaler.mean_))

    x_train, x_test = design_pair(train, test)
    y_train = train[TARGET].to_numpy(dtype=float)
    y_test = test[TARGET].to_numpy(dtype=float)

    ols_train_pred = ols.predict(x_train)
    ols_test_pred = ols.predict(x_test)
    ridge_train_pred = pipe.predict(x_train)
    ridge_test_pred = pipe.predict(x_test)

    ols_residuals_train = y_train - ols_train_pred
    ols_residuals_test = y_test - ols_test_pred
    ridge_residuals_test = y_test - ridge_test_pred

    design_with_intercept = np.column_stack([np.ones(len(x_train)), x_train.to_numpy()])
    rank = int(np.linalg.matrix_rank(design_with_intercept))
    cond_number = float(np.linalg.cond(design_with_intercept))

    # Count imputed tenant status rows inside training and holdout for transparency.
    train_missing_status = int(
        train["status_penyewa_observed"].replace(r"^\s*$", np.nan, regex=True).isna().sum()
    )
    test_missing_status = int(
        test["status_penyewa_observed"].replace(r"^\s*$", np.nan, regex=True).isna().sum()
    )

    reference_kecamatan = (
        "Balige" if "Balige" in set(train["kecamatan"].astype(str)) else sorted(train["kecamatan"].astype(str).unique())[0]
    )
    reference_baselines = dict(REFERENCE_BASELINES, kecamatan=reference_kecamatan)

    ols_test_eval = compute_regression_metrics(y_test, ols_test_pred, len(features))
    ols_test_eval["CV_MAE_5Fold"] = round(float(tuning[OLS]["cv_mae_5fold"]), 2)
    ols_test_eval["CV_MAE_SD"] = round(float(tuning[OLS]["cv_mae_sd"]), 2)

    ridge_test_eval = compute_regression_metrics(y_test, ridge_test_pred, len(features))
    ridge_test_eval["CV_MAE_5Fold"] = round(float(tuning[RIDGE]["cv_mae_5fold"]), 2)
    ridge_test_eval["CV_MAE_SD"] = round(float(tuning[RIDGE]["cv_mae_sd"]), 2)

    coefficients = [
        {
            "feature": feature,
            "slope_ols_rp": round(float(c_ols), 2),
            "slope_ridge_rp": round(float(c_ridge), 2),
        }
        for feature, c_ols, c_ridge in zip(features, ols.coef_, ridge_slopes)
    ]

    payload = {
        "formula": "Y = B0 + B1*X1 + B2*X2 + ... + Bk*Xk + e",
        "target": TARGET,
        "experiment_scope": "hedonic_mlr_grouped_40_features_separate_from_21_feature_production",
        "evaluation_protocol": {
            "split_unit": "property_group",
            "split_file": split.relative_to(ROOT).as_posix() if split.is_relative_to(ROOT) else str(split),
            "split_sha256": sha256(split),
            "raw_sha256": sha256(RAW_PATH),
            "source_commit": git_head(),
            "cv_folds": 5,
            "imputation": (
                "fold-local district median then global median for distances; "
                "fold-local district mode then global mode for status_penyewa_observed"
            ),
            "encoding": f"train-only district one-hot encoding (reference={reference_kecamatan})",
            "selection": "minimum_mean_training_cv_mae",
            "include_price_outliers": include_price_outliers,
            "train_missing_status_imputed": train_missing_status,
            "test_missing_status_imputed": test_missing_status,
        },
        "model_ready_rows": int(len(rows)),
        "train_rows": int(len(train)),
        "test_rows": int(len(test)),
        "train_groups": int(train["grup_kos"].nunique()),
        "test_groups": int(test["grup_kos"].nunique()),
        "n_features": int(len(features)),
        "reference_kecamatan": reference_kecamatan,
        "reference_baselines": reference_baselines,
        "excluded_features": EXCLUDED_FEATURES_DOCUMENTATION,
        "unseen_test_districts": sorted(set(test["kecamatan"].astype(str)) - set(train["kecamatan"].astype(str))),
        "design_rank_with_intercept": rank,
        "expected_full_rank": int(len(features) + 1),
        "rank_deficient": bool(rank < len(features) + 1),
        "design_condition_number": round(cond_number, 2),
        "intercept_ols_rp": round(float(ols.intercept_), 2),
        "intercept_ridge_rp": round(ridge_intercept, 2),
        "best_linear_cv": winner,
        "ridge_best_params": tuning[RIDGE]["best_params"],
        "ols_train_metrics": compute_regression_metrics(y_train, ols_train_pred, len(features)),
        "ridge_train_metrics": compute_regression_metrics(y_train, ridge_train_pred, len(features)),
        "ols_test_metrics": ols_test_eval,
        "ridge_test_metrics": ridge_test_eval,
        "residual_train_ols_mean_rp": round(float(np.mean(ols_residuals_train)), 6),
        "residual_test_ols_summary": {
            "n_test": int(len(ols_residuals_test)),
            "mean_residual_rp": round(float(np.mean(ols_residuals_test)), 2),
            "std_residual_rp": round(float(np.std(ols_residuals_test, ddof=0)), 2),
            "min_residual_rp": round(float(np.min(ols_residuals_test)), 2),
            "max_residual_rp": round(float(np.max(ols_residuals_test)), 2),
            "positive_count": int(np.sum(ols_residuals_test > 0)),
            "negative_count": int(np.sum(ols_residuals_test < 0)),
        },
        "residual_test_ridge_summary": {
            "n_test": int(len(ridge_residuals_test)),
            "mean_residual_rp": round(float(np.mean(ridge_residuals_test)), 2),
            "std_residual_rp": round(float(np.std(ridge_residuals_test, ddof=0)), 2),
            "min_residual_rp": round(float(np.min(ridge_residuals_test)), 2),
            "max_residual_rp": round(float(np.max(ridge_residuals_test)), 2),
            "positive_count": int(np.sum(ridge_residuals_test > 0)),
            "negative_count": int(np.sum(ridge_residuals_test < 0)),
        },
        "coefficients": coefficients,
        "limitations": (
            "Conditional associations only (ceteris paribus), not causal effects; "
            "jumlah_fasilitas overlaps with individual facility binary flags (multicollinearity). "
            "Unseen districts map to the reference dummy vector. Strictly separated from the "
            "21-feature production pipeline."
        ),
    }

    output.mkdir(parents=True, exist_ok=False)
    (output / "mlr_coefficients_grouped.json").write_text(
        json.dumps(payload, indent=2, allow_nan=False), encoding="utf-8"
    )
    cv_df.to_csv(output / "cv_scores.csv", index=False)
    if save_holdout_predictions:
        pred_df.to_csv(output / "holdout_predictions.csv", index=False)

    print(
        f"Grouped hedonic results saved to {output} | "
        f"n={len(rows)} ({len(train)}/{len(test)}) | features={len(features)} | "
        f"rank={rank}/{len(features) + 1} | CV winner={winner}"
    )
    return {
        "summary": payload,
        "cv_scores": cv_df,
        "holdout_predictions": pred_df,
        "train": train,
        "test": test,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--split",
        type=Path,
        default=ROOT / "data" / "split_ids_ablation.csv",
        help="Path to verified grouped split manifest CSV.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        required=True,
        help="New output directory for grouped hedonic MLR results.",
    )
    parser.add_argument(
        "--include-price-outliers",
        action="store_true",
        help="Run sensitivity cohort (544 rows) without global price IQR filter.",
    )
    parser.add_argument(
        "--no-holdout-csv",
        action="store_true",
        help="Omit per-ID holdout_predictions.csv (recommended for tracked public folders).",
    )
    args = parser.parse_args()
    run(
        args.split,
        args.output,
        include_price_outliers=args.include_price_outliers,
        save_holdout_predictions=not args.no_holdout_csv,
    )


if __name__ == "__main__":
    main()
