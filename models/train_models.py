"""
Modul Pelatihan, Tuning (5-Fold Cross-Validation), & Evaluasi 4 Algoritma Regresi Machine Learning
Membaca data langsung dari Data Warehouse Survei SQLite (`tobakost_survey_warehouse.db` / `tobakost_warehouse.db`)
dan melatih pada subset konservatif `model_ready = 1` (509 baris: 407 train / 102 test).
"""
import os
import json
import pickle
import sqlite3
import tempfile
import pandas as pd
import numpy as np
import sklearn

from sklearn.model_selection import GridSearchCV, KFold, cross_val_score, train_test_split
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

if __package__:
    from .features import FEATURE_COLS, add_model_features, build_feature_frame
else:
    from features import FEATURE_COLS, add_model_features, build_feature_frame

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SURVEY_DB_PATH = os.path.join(BASE_DIR, "data", "tobakost_survey_warehouse.db")
LEGACY_DB_PATH = os.path.join(BASE_DIR, "data", "tobakost_warehouse.db")
DB_PATH = SURVEY_DB_PATH if os.path.exists(SURVEY_DB_PATH) else LEGACY_DB_PATH
SPLIT_IDS_PATH = os.path.join(BASE_DIR, "data", "split_ids.csv")
MODEL_DIR = os.path.join(BASE_DIR, "models")
REGISTRY_DIR = os.path.join(MODEL_DIR, "registry")


def load_data_from_dw():
    with sqlite3.connect(DB_PATH) as conn:
        df = pd.read_sql_query("SELECT * FROM vw_mart_kos_lengkap", conn)
    if "model_ready" in df.columns:
        ready = df.loc[df["model_ready"].eq(1)].copy()
        if not ready.empty:
            df = ready
    return add_model_features(df)


def evaluate_predictions(y_true, y_pred):
    mae = mean_absolute_error(y_true, y_pred)
    rmse = np.sqrt(mean_squared_error(y_true, y_pred))
    mape = np.mean(np.abs((y_true - y_pred) / y_true)) * 100.0
    r2 = r2_score(y_true, y_pred)
    return {
        "MAE": round(float(mae), 0),
        "RMSE": round(float(rmse), 0),
        "MAPE": round(float(mape), 2),
        "R2": round(float(r2), 4),
    }


def train_and_save():
    if not os.path.exists(DB_PATH):
        raise FileNotFoundError(f"SQLite Data Warehouse tidak ditemukan: {DB_PATH}")
    df = load_data_from_dw().reset_index(drop=True)
    X = build_feature_frame(df)
    y = df["harga_bulanan_norm"].astype(float)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, shuffle=True
    )

    if "id_kost" in df.columns:
        split_rows = (
            [(df.loc[idx, "id_kost"], "train") for idx in X_train.index]
            + [(df.loc[idx, "id_kost"], "test") for idx in X_test.index]
        )
        pd.DataFrame(split_rows, columns=["id_kost", "bagian"]).sort_values("id_kost").to_csv(
            SPLIT_IDS_PATH, index=False
        )

    cv = KFold(n_splits=5, shuffle=True, random_state=42)

    # 1. Baseline models (Linear & Ridge L2)
    linear_model = LinearRegression()
    ridge_grid = GridSearchCV(
        Ridge(),
        param_grid={"alpha": [0.5, 1.0, 2.0, 5.0, 10.0]},
        cv=cv,
        scoring="neg_mean_absolute_error",
    )

    # 2. Issue #36 (#18-B): 5-Fold Cross-Validation Tuning for Random Forest & Gradient Boosting
    rf_grid = GridSearchCV(
        RandomForestRegressor(random_state=42),
        param_grid={
            "n_estimators": [150, 250],
            "max_depth": [6, 10, None],
            "min_samples_split": [4, 8],
            "min_samples_leaf": [1, 2],
        },
        cv=cv,
        scoring="neg_mean_absolute_error",
        n_jobs=1,
    )
    gb_grid = GridSearchCV(
        GradientBoostingRegressor(random_state=42),
        param_grid={
            "n_estimators": [100, 150],
            "learning_rate": [0.05, 0.08],
            "max_depth": [3, 4],
            "subsample": [0.8, 1.0],
        },
        cv=cv,
        scoring="neg_mean_absolute_error",
        n_jobs=1,
    )

    candidates = [
        ("Linear Regression (Baseline)", linear_model, False),
        ("Ridge Regression (L2 Tuned)", ridge_grid, True),
        ("Random Forest Regressor (Tuned)", rf_grid, True),
        ("Gradient Boosting / XGBoost (Tuned)", gb_grid, True),
    ]

    results = {}
    trained_objects = {}
    tuning_details = {}

    for name, estimator, is_grid in candidates:
        estimator.fit(X_train, y_train)
        if is_grid:
            best_est = estimator.best_estimator_
            cv_mae = round(float(-estimator.best_score_), 0)
            best_params = estimator.best_params_
        else:
            best_est = estimator
            cv_scores = cross_val_score(
                best_est, X_train, y_train, cv=cv, scoring="neg_mean_absolute_error"
            )
            cv_mae = round(float(-cv_scores.mean()), 0)
            best_params = {}

        preds_test = best_est.predict(X_test)
        metrics = evaluate_predictions(y_test, preds_test)
        metrics["CV_MAE_5Fold"] = cv_mae
        results[name] = metrics
        trained_objects[name] = best_est
        tuning_details[name] = {
            "best_params": best_params,
            "cv_mae_5fold": cv_mae,
            "test_metrics": metrics,
        }
        print(
            f"{name:38s} -> CV MAE: Rp {cv_mae:,.0f} | Test R2: {metrics['R2']:.4f} | Test MAE: Rp {metrics['MAE']:,.0f}"
        )

    best_algorithm = min(results, key=lambda name: results[name]["MAE"])
    best_rf = trained_objects["Random Forest Regressor (Tuned)"]
    feature_importances = sorted(
        [
            {"feature": feat, "importance": round(float(imp), 4)}
            for feat, imp in zip(FEATURE_COLS, best_rf.feature_importances_)
        ],
        key=lambda item: item["importance"],
        reverse=True,
    )

    bundle = {
        "format_version": 2,
        "sklearn_version": sklearn.__version__,
        "best_algorithm": best_algorithm,
        "model": trained_objects[best_algorithm],
        "all_models": trained_objects,
        "features": FEATURE_COLS,
        "metrics": results,
    }

    os.makedirs(MODEL_DIR, exist_ok=True)
    tuning_payload = {
        "dataset_source": os.path.relpath(DB_PATH, BASE_DIR),
        "model_ready_rows": int(len(df)),
        "train_rows": int(len(X_train)),
        "test_rows": int(len(X_test)),
        "cv_folds": 5,
        "best_algorithm": best_algorithm,
        "models": tuning_details,
        "top_feature_importances_rf": feature_importances[:10],
    }

    outputs = [
        (os.path.join(MODEL_DIR, "best_rf_model.pkl"), "wb", lambda stream: pickle.dump(bundle, stream)),
        (os.path.join(MODEL_DIR, "metrics_summary.json"), "w", lambda stream: json.dump(results, stream, indent=2)),
        (os.path.join(MODEL_DIR, "tuning_report.json"), "w", lambda stream: json.dump(tuning_payload, stream, indent=2)),
    ]
    manifest = {
        "format_version": bundle["format_version"],
        "model_artifact": "models/best_rf_model.pkl",
        "metrics_artifact": "models/metrics_summary.json",
        "dataset_source": os.path.relpath(DB_PATH, BASE_DIR),
        "model_ready_rows": int(len(df)),
        "train_rows": int(len(X_train)),
        "test_rows": int(len(X_test)),
        "features": FEATURE_COLS,
        "best_algorithm": best_algorithm,
        "sklearn_version": sklearn.__version__,
    }
    os.makedirs(REGISTRY_DIR, exist_ok=True)
    outputs.append(
        (
            os.path.join(REGISTRY_DIR, "model_manifest.json"),
            "w",
            lambda stream: json.dump(manifest, stream, indent=2),
        )
    )
    for path, mode, writer in outputs:
        fd, temp_path = tempfile.mkstemp(prefix=".model-", suffix=".tmp", dir=MODEL_DIR)
        try:
            stream_context = os.fdopen(fd, mode) if "b" in mode else os.fdopen(fd, mode, encoding="utf-8")
            with stream_context as stream:
                writer(stream)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temp_path, path)
        except Exception:
            if os.path.exists(temp_path):
                os.remove(temp_path)
            raise

    print(f"Model terbaik berdasarkan MAE test set: {best_algorithm}")
    print(f"Bundle model berhasil disimpan dengan scikit-learn {sklearn.__version__} (n={len(df)} model_ready rows).")


if __name__ == "__main__":
    train_and_save()
