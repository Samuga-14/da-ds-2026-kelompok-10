"""Candidate training for #112. Use from repository root: python -m models.train_grouped_candidate.
Never changes current model files. Production integration is a separate reviewed step.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pickle
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn
from sklearn.base import clone
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import ParameterGrid
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
TARGET = "harga_bulanan_norm"
SPLIT_COLUMNS = ["id_kost", "grup_kos", "bagian", "fold_cv"]

# Exact production model names used across API, services, UI, and tests.
OLS = "Linear Regression (Baseline)"
RIDGE = "Ridge Regression (L2 Tuned)"
RF = "Random Forest Regressor (Tuned)"
GB = "Gradient Boosting (Tuned)"


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def checked_split(rows, manifest, expected_total=None):
    if not set(SPLIT_COLUMNS).issubset(manifest.columns):
        raise ValueError("Manifest lacks grouped split columns")
    for frame in (rows, manifest):
        if frame.id_kost.isna().any() or not frame.id_kost.is_unique:
            raise ValueError("IDs must be complete and unique")
    if set(rows.id_kost) != set(manifest.id_kost):
        raise ValueError("Source cohort and manifest differ: do not silently drop rows")
    merged = rows.merge(
        manifest[SPLIT_COLUMNS], on="id_kost", validate="one_to_one"
    ).sort_values("id_kost")
    if expected_total is not None and len(merged) != expected_total:
        raise ValueError(f"Unexpected cohort {len(merged)} != {expected_total}")
    if merged.grup_kos.isna().any() or not merged.bagian.isin(["train", "test"]).all():
        raise ValueError("Invalid groups or partitions")
    train = merged.loc[merged.bagian.eq("train")].copy()
    test = merged.loc[merged.bagian.eq("test")].copy()
    if train.empty or test.empty or set(train.grup_kos) & set(test.grup_kos):
        raise ValueError("Group overlap or empty partition")
    if set(train.fold_cv) != set(range(1, 6)) or not test.fold_cv.isna().all():
        raise ValueError("Invalid folds")
    if train.groupby("grup_kos").fold_cv.nunique().max() != 1:
        raise ValueError("Group crosses validation folds")
    if not np.isfinite(merged[TARGET]).all() or not merged[TARGET].gt(0).all():
        raise ValueError("Target must be finite positive monthly rent")
    return train, test


def verify_reproduction(rows, manifest):
    from models.grouped_evaluation import build_grouped_split

    def normalized(df):
        z = df[SPLIT_COLUMNS].sort_values("id_kost").reset_index(drop=True).copy()
        z["fold_cv"] = z["fold_cv"].astype("Int64")
        return z

    pd.testing.assert_frame_equal(
        normalized(manifest),
        normalized(build_grouped_split(rows)),
        check_dtype=False,
    )


def metrics(y, prediction):
    y = np.asarray(y, float)
    prediction = np.asarray(prediction, float)
    if not np.isfinite(prediction).all() or not np.isfinite(y).all() or np.any(y <= 0):
        raise ValueError("Invalid metrics inputs")
    return {
        "MAE": float(mean_absolute_error(y, prediction)),
        "RMSE": float(np.sqrt(mean_squared_error(y, prediction))),
        "MAPE": float(np.mean(np.abs((y - prediction) / y)) * 100),
        "R2": float(r2_score(y, prediction)) if len(y) > 1 and np.ptp(y) > 0 else None,
    }


def candidates(quick=False):
    # Same search budget as historical models except Ridge scaling is fitted within each fold.
    rf = dict(
        n_estimators=[150, 250],
        max_depth=[6, 10, None],
        min_samples_split=[4, 8],
        min_samples_leaf=[1, 2],
    )
    gb = dict(
        n_estimators=[100, 150],
        learning_rate=[0.05, 0.08],
        max_depth=[3, 4],
        subsample=[0.8, 1.0],
    )
    if quick:  # Only plumbing QA; never final release.
        rf = dict(n_estimators=[5], max_depth=[3], min_samples_split=[4], min_samples_leaf=[2])
        gb = dict(n_estimators=[5], learning_rate=[0.05], max_depth=[2], subsample=[1.0])
    return {
        OLS: (LinearRegression(), {}),
        RIDGE: (make_pipeline(StandardScaler(), Ridge()), {"ridge__alpha": [0.5, 1.0, 2.0, 5.0, 10.0]}),
        RF: (RandomForestRegressor(random_state=42, n_jobs=1), rf),
        GB: (GradientBoostingRegressor(random_state=42), gb),
    }


def prepared(fit, val, builder):
    if set(fit.grup_kos) & set(val.grup_kos) or set(fit.id_kost) & set(val.id_kost):
        raise ValueError("Leakage between fit and score")
    a, b = builder(fit, val)
    if not a.index.equals(fit.index) or not b.index.equals(val.index):
        raise ValueError("Feature/label index mismatch")
    if (
        list(a.columns) != list(b.columns)
        or not np.isfinite(a.to_numpy(float)).all()
        or not np.isfinite(b.to_numpy(float)).all()
    ):
        raise ValueError("Invalid feature matrix")
    return a, b


def fit_candidates(train, test, builder, model_specs):
    # Cache independently transformed folds; held-out test is not touched until all CV choices are locked.
    folds = []
    for k in range(1, 6):
        fit = train.loc[train.fold_cv.ne(k)]
        val = train.loc[train.fold_cv.eq(k)]
        a, b = prepared(fit, val, builder)
        folds.append((k, a, b, fit[TARGET], val[TARGET]))
    scores = []
    chosen = {}
    for name, (estimator, grid) in model_specs.items():
        best = None
        for params in ParameterGrid(grid):
            losses = []
            for k, a, b, y, z in folds:
                pred = clone(estimator).set_params(**params).fit(a, y).predict(b)
                loss = float(mean_absolute_error(z, pred))
                losses.append(loss)
                scores.append(
                    {
                        "algorithm": name,
                        "params": json.dumps(params, sort_keys=True),
                        "fold": k,
                        "n_fit": len(a),
                        "n_validation": len(b),
                        "mae_rp": loss,
                    }
                )
            mean = float(np.mean(losses))
            if best is None or mean < best[0]:
                best = (mean, params, float(np.std(losses, ddof=1)))
        chosen[name] = best
    # Winner fixed by full-precision training CV; deterministic tie break by algorithm label.
    winner = min(chosen, key=lambda name: (chosen[name][0], name))
    a, b = prepared(train, test, builder)
    trained = {}
    results = {}
    tuning = {}
    predictions = []
    for name, (estimator, _) in model_specs.items():
        cv, params, sd = chosen[name]
        model = clone(estimator).set_params(**params).fit(a, train[TARGET])
        pred = model.predict(b)
        m = metrics(test[TARGET], pred)
        m["CV_MAE_5Fold"] = cv
        trained[name] = model
        results[name] = m
        tuning[name] = {
            "best_params": params,
            "cv_mae_5fold": cv,
            "cv_mae_sd": sd,
            "test_metrics": m,
        }
        for ident, actual, yhat in zip(test.id_kost, test[TARGET], pred):
            predictions.append(
                {
                    "id_kost": ident,
                    "model": name,
                    "actual_rp": float(actual),
                    "predicted_rp": float(yhat),
                    "residual_rp": float(actual - yhat),
                }
            )
    return (
        winner,
        trained,
        results,
        tuning,
        pd.DataFrame(scores),
        pd.DataFrame(predictions),
        list(a.columns),
    )


def git_head():
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def run(split_path, output, include_price_outliers=False, quick=False):
    from etl.normalize_survey import RAW_PATH
    from models.features import FEATURE_COLS
    from models.grouped_evaluation import build_fold_features, load_evaluation_rows

    split_path = Path(split_path)
    output = Path(output)
    if output.exists():
        raise FileExistsError("Choose a new output directory; no overwrite")
    rows = load_evaluation_rows(include_price_outliers=include_price_outliers)
    manifest = pd.read_csv(split_path, dtype={"id_kost": str, "grup_kos": str})
    verify_reproduction(rows, manifest)
    expected = (544, 435, 109) if include_price_outliers else (523, 418, 105)
    train, test = checked_split(rows, manifest, expected[0])
    if (len(train), len(test)) != expected[1:]:
        raise ValueError("Unexpected partition sizes")
    winner, trained, results, tuning, scores, preds, features = fit_candidates(
        train, test, build_fold_features, candidates(quick)
    )
    if features != list(FEATURE_COLS):
        raise ValueError("API feature contract mismatch")
    protocol = {
        "split_unit": "property_group",
        "split_sha256": sha256(split_path),
        "raw_sha256": sha256(RAW_PATH),
        "source_commit": git_head(),
        "cohort": "active_without_global_price_iqr"
        if include_price_outliers
        else "historical_iqr_filtered",
        "selection": "minimum_mean_training_cv_mae",
        "imputation": "train-fold district median then train-fold global fallback",
        "n_rows": len(rows),
        "n_train": len(train),
        "n_test": len(test),
        "cv_folds": 5,
        "quick_only": quick,
        "limitations": (
            "Historical 523 selected with survey-wide IQR; sensitivity 544 separate. "
            "Same survey period. Group identity proxy."
        ),
        "versions": {
            "sklearn": sklearn.__version__,
            "numpy": np.__version__,
            "pandas": pd.__version__,
        },
    }
    rf_importance = sorted(
        [
            {"feature": f, "importance": float(v)}
            for f, v in zip(features, trained[RF].feature_importances_)
        ],
        key=lambda r: -r["importance"],
    )
    bundle = {
        "format_version": 2,
        "sklearn_version": sklearn.__version__,
        "best_algorithm": winner,
        "model": trained[winner],
        "all_models": trained,
        "features": features,
        "metrics": results,
        "evaluation_protocol": protocol,
    }
    report = {
        "dataset_source": "data/tobakost_survey_warehouse.db",
        "model_ready_rows": len(rows),
        "train_rows": len(train),
        "test_rows": len(test),
        "cv_folds": 5,
        "best_algorithm": winner,
        "models": tuning,
        "top_feature_importances_rf": rf_importance[:10],
        "evaluation_protocol": protocol,
    }
    model_manifest = {
        "format_version": 2,
        "model_artifact": "models/best_rf_model.pkl",
        "metrics_artifact": "models/metrics_summary.json",
        "features": features,
        "best_algorithm": winner,
        "sklearn_version": sklearn.__version__,
        "model_ready_rows": len(rows),
        "train_rows": len(train),
        "test_rows": len(test),
        "dataset_source": report["dataset_source"],
        "evaluation_protocol": protocol,
        "holdout_artifact": "models/artifacts/holdout_predictions.csv",
    }
    output.mkdir(parents=True, exist_ok=False)
    for name, data in [
        ("metrics_summary.json", results),
        ("tuning_report.json", report),
        ("protocol.json", protocol),
    ]:
        (output / name).write_text(
            json.dumps(data, indent=2, allow_nan=False), encoding="utf-8"
        )
    with (output / "best_rf_model.pkl").open("wb") as f:
        pickle.dump(bundle, f)
    scores.to_csv(output / "cv_scores.csv", index=False)
    preds.to_csv(output / "holdout_predictions.csv", index=False)
    pd.DataFrame([{"model": k, **v} for k, v in results.items()]).to_csv(
        output / "metrics.csv", index=False
    )
    model_manifest["artifact_sha256"] = sha256(output / "best_rf_model.pkl")
    model_manifest["holdout_sha256"] = sha256(output / "holdout_predictions.csv")
    model_manifest["metrics_sha256"] = sha256(output / "metrics_summary.json")
    model_manifest["tuning_sha256"] = sha256(output / "tuning_report.json")
    (output / "model_manifest.json").write_text(
        json.dumps(model_manifest, indent=2, allow_nan=False), encoding="utf-8"
    )
    print("CV winner:", winner, "; candidate output:", output)
    print("Never publish quick-only or sensitivity artifacts as production automatically.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--split", type=Path, default=ROOT / "data/split_ids_ablation.csv"
    )
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--include-price-outliers", action="store_true")
    parser.add_argument("--quick", action="store_true")
    args = parser.parse_args()
    run(args.split, args.output, args.include_price_outliers, args.quick)
