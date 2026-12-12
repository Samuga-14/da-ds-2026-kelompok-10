"""Run the #29 grouped hedonic experiment independently of production training."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
import sklearn
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from etl.normalize_survey import RAW_PATH, read_evaluation_survey
from models.grouped_evaluation import DISTANCE_UNITS, impute_fold_distances, load_evaluation_rows
from models.mlr_hedonic import DEFAULT_CORE_FEATURES, REFERENCE_BASELINES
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

ROOT = Path(__file__).resolve().parents[1]
SPLIT_PATH = ROOT / "data" / "split_ids_ablation.csv"
DEFAULT_OUTPUT = ROOT / "models" / "artifacts" / "issue-29-grouped"
TENANT_DUMMIES = {
    "penyewa_mahasiswa": "Mahasiswa",
    "penyewa_pelajar": "Pelajar",
    "penyewa_keluarga": "Keluarga",
}
TENANT_BASELINE = REFERENCE_BASELINES["status_penyewa"]
TENANT_LEVELS = {*TENANT_DUMMIES.values(), TENANT_BASELINE}
RIDGE_ALPHAS = [0.5, 1.0, 2.0, 5.0, 10.0]


def hedonic_rows():
    """Recover the canonical staging flags and keep distances and tenant status observed."""
    rows = load_evaluation_rows()
    canonical, _ = read_evaluation_survey(RAW_PATH)
    accepted = canonical.loc[canonical.accepted_for_analysis.eq(1)].copy()
    accepted["id_kost"] = [f"KOST_{i:04d}" for i in range(1, len(accepted) + 1)]
    matched = accepted.set_index("id_kost").loc[rows.id_kost].reset_index()
    pd.testing.assert_frame_equal(
        rows[["id_kost", "kecamatan", "desa_kelurahan", TARGET]],
        matched[["id_kost", "kecamatan", "desa_kelurahan", TARGET]],
        check_dtype=False,
    )

    staging_flags = [
        feature for feature in DEFAULT_CORE_FEATURES
        if feature not in DISTANCE_UNITS and feature not in TENANT_DUMMIES
    ]
    rows[staging_flags] = matched[staging_flags].to_numpy()
    return rows


def tenant_status(frame):
    status = frame.status_penyewa_observed.astype("string").str.strip()
    return status.where(status.isin(TENANT_LEVELS))


def training_mode(status):
    choices = status.mode()
    if choices.empty:
        raise ValueError("Tidak ada status penyewa teramati pada bagian latih.")
    return choices.iloc[0]


def district_levels(training):
    districts = sorted(training.kecamatan.astype(str).unique())
    baseline = REFERENCE_BASELINES["kecamatan"]
    return districts, baseline if baseline in districts else districts[0]


def design_pair(training, evaluation):
    """Build aligned matrices with transformations learned only from training rows."""
    fit, scored = impute_fold_distances(training, evaluation)
    observed = tenant_status(fit)
    global_mode = training_mode(observed)
    district_mode = observed.dropna().groupby(fit.kecamatan).agg(training_mode)
    districts, reference = district_levels(fit)

    designs = []
    for frame in (fit, scored):
        filled_status = (
            tenant_status(frame).fillna(frame.kecamatan.map(district_mode)).fillna(global_mode)
        )
        # Tenant dummy values are overwritten with fold-local status below.
        design = frame.reindex(columns=DEFAULT_CORE_FEATURES).copy()
        for column, category in TENANT_DUMMIES.items():
            design[column] = filled_status.eq(category).astype(int)
        for district in districts:
            if district != reference:
                design[f"kec_{district}"] = frame.kecamatan.eq(district).astype(int)
        designs.append(design.apply(pd.to_numeric, errors="raise").astype(float))
    return tuple(designs)


def run(output):
    output = Path(output).resolve()
    if output.exists():
        raise FileExistsError(f"Direktori keluaran sudah ada: {output}")

    rows = hedonic_rows()
    manifest = pd.read_csv(SPLIT_PATH, dtype={"id_kost": str, "grup_kos": str})
    verify_reproduction(rows, manifest)
    train, holdout = checked_split(rows, manifest, expected_total=523)
    specs = {
        OLS: (LinearRegression(), {}),
        RIDGE: (make_pipeline(StandardScaler(), Ridge()), {"ridge__alpha": RIDGE_ALPHAS}),
    }
    winner, models, metrics, tuning, cv, predictions, features = fit_candidates(
        train, holdout, design_pair, specs
    )

    ols = models[OLS]
    scaler = models[RIDGE].named_steps["standardscaler"]
    ridge = models[RIDGE].named_steps["ridge"]
    ridge_slopes = ridge.coef_ / scaler.scale_
    ridge_intercept = float(ridge.intercept_ - np.dot(ridge_slopes, scaler.mean_))
    x_train, x_holdout = design_pair(train, holdout)
    np.testing.assert_allclose(
        ridge_intercept + x_holdout.to_numpy() @ ridge_slopes,
        models[RIDGE].predict(x_holdout),
        rtol=1e-10,
        atol=1e-6,
    )
    _, reference_district = district_levels(train)
    rank = int(np.linalg.matrix_rank(np.column_stack([np.ones(len(x_train)), x_train])))
    result = {
        "experiment": "grouped_hedonic_mlr_issue_29",
        "target": TARGET,
        "evaluation_protocol": {
            "split_unit": "property_group",
            "split_sha256": sha256(SPLIT_PATH),
            "raw_sha256": sha256(RAW_PATH),
            "source_commit": git_head(),
            "cv_folds": 5,
            "imputation": "train-only district/global medians for distances and modes for tenant status",
            "selection": "minimum_mean_training_cv_mae",
            "versions": {
                "scikit_learn": sklearn.__version__,
                "numpy": np.__version__,
                "pandas": pd.__version__,
            },
        },
        "model_ready_rows": len(rows),
        "train_rows": len(train),
        "test_rows": len(holdout),
        "n_features": len(features),
        "design_rank_with_intercept": rank,
        "rank_deficient": rank < len(features) + 1,
        "reference_baselines": {**REFERENCE_BASELINES, "kecamatan": reference_district},
        "unseen_holdout_district_count": len(set(holdout.kecamatan) - set(train.kecamatan)),
        "intercept_ols_rp": float(ols.intercept_),
        "intercept_ridge_rp": ridge_intercept,
        "ols_test_metrics": metrics[OLS],
        "ridge_test_metrics": metrics[RIDGE],
        "best_linear_cv": winner,
        "ridge_best_params": tuning[RIDGE]["best_params"],
        "coefficients": [
            {"feature": f, "slope_ols_rp": float(c), "slope_ridge_rp": float(r)}
            for f, c, r in zip(features, ols.coef_, ridge_slopes)
        ],
    }

    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as temp:
        prepared = Path(temp) / "result"
        prepared.mkdir()
        (prepared / "mlr_coefficients_grouped.json").write_text(
            json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8"
        )
        cv.to_csv(prepared / "cv_scores.csv", index=False)
        predictions.to_csv(prepared / "holdout_predictions.csv", index=False)
        prepared.rename(output)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT,
                        help="Direktori baru untuk keluaran eksperimen internal.")
    args = parser.parse_args()
    result = run(args.output)
    print(f"Hedonik grouped: {result['n_features']} fitur; hasil tersedia di {args.output}")


if __name__ == "__main__":
    main()
