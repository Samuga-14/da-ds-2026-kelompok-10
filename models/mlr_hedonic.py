"""
Core Hedonic Multiple Linear Regression (OLS & Ridge) module for TobaKost (Issue #29).

Implements the econometric Multiple Linear Regression specification:
    Y = B0 + B1*X1 + B2*X2 + ... + Bk*Xk + e

Where:
    - Y  : `harga_bulanan_norm` (monthly equivalent kos rent in Rupiah)
    - B0 : Intercept (baseline monthly rent when numeric predictors = 0 and all
           one-hot categorical groups are at their reference baseline)
    - Bi : Slope for predictor Xi (exact Rupiah change in monthly rent per 1-unit
           increase in Xi, holding other predictors constant — ceteris paribus)
    - e  : Residual (`Y_actual - Y_predicted`), minimized in squared sum by OLS

Designed as a clean, reusable foundation (`#29` Samuel's slice) to be imported
and explored further in `notebooks/04_multiple_linear_regression.ipynb` (`@esthefanysipahutar`).
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split


BASE_DIR = Path(__file__).resolve().parents[1]
STAGING_PATH = BASE_DIR / "data" / "staging" / "survey_clean_v1.csv"
COEFFICIENTS_OUTPUT_PATH = BASE_DIR / "models" / "mlr_coefficients.json"

TARGET_COL = "harga_bulanan_norm"

# Reference (drop_first) baselines documented explicitly to avoid dummy-variable trap:
REFERENCE_BASELINES = {
    "kategori_penghuni": "Putra",
    "status_penyewa": "Pekerja",
    "keamanan_kos": "Tidak Ada",
    "lahan_parkir": "Tidak Ada",
    "fasilitas_dapur": "Tidak Ada Fasilitas Dapur",
    "aturan_jam_malam": "Ada Batas Jam Malam",
    "kecamatan": "Balige",
}

DEFAULT_CORE_FEATURES = [
    # Ukuran, lantai, & kelengkapan fasilitas
    "luas_kamar_m2",
    "jumlah_lantai",
    "jumlah_fasilitas",
    # Fasilitas utama kamar & utilitas
    "ac",
    "km_dalam",
    "is_wifi",
    "listrik_termasuk",
    "termasuk_air",
    # Keamanan, parkir, dapur, & aturan (baseline: Tidak Ada / Ada Batas Jam Malam)
    "ada_penjaga",
    "ada_cctv",
    "parkir_mobil",
    "parkir_motor",
    "dapur_pribadi",
    "dapur_bersama",
    "ada_kulkas",
    "bebas_24_jam",
    # Kategori penghuni (baseline drop_first: Putra)
    "penghuni_putri",
    "penghuni_campur",
    # Status penyewa (baseline drop_first: Pekerja)
    "penyewa_mahasiswa",
    "penyewa_pelajar",
    "penyewa_keluarga",
    # Aksesibilitas jarak meter & kontrol periode kontrak
    "jarak_kampus_sekolah_tempatkerja_m",
    "jarak_pasar_minimarket_m",
    "jarak_jalan_raya_m",
    "sewa_tahunan",
]


def build_mlr_design_matrix(
    df: pd.DataFrame,
    feature_cols: list[str] | None = None,
    include_kecamatan_dummies: bool = True,
    reference_kecamatan: str = "Balige",
) -> pd.DataFrame:
    """Build numeric + binary design matrix X with explicit drop_first baseline."""
    chosen = list(feature_cols) if feature_cols is not None else list(DEFAULT_CORE_FEATURES)
    missing = [col for col in chosen if col not in df.columns]
    if missing:
        raise ValueError(f"Kolom fitur MLR tidak ditemukan pada dataset: {missing}")

    X = df[chosen].apply(pd.to_numeric, errors="raise").astype(float)

    if include_kecamatan_dummies and "kecamatan" in df.columns:
        kec_dummies = pd.get_dummies(df["kecamatan"].astype(str), prefix="kec", dtype=float)
        ref_col = f"kec_{reference_kecamatan}"
        if ref_col in kec_dummies.columns:
            kec_dummies = kec_dummies.drop(columns=[ref_col])
        elif len(kec_dummies.columns) > 0:
            kec_dummies = kec_dummies.iloc[:, 1:]
        X = pd.concat([X, kec_dummies], axis=1)

    return X


def compute_regression_metrics(y_true: np.ndarray, y_pred: np.ndarray, n_features: int) -> dict:
    """Calculate MAE, RMSE, MAPE, R2, and Adjusted R2."""
    n = len(y_true)
    mae = float(mean_absolute_error(y_true, y_pred))
    rmse = float(np.sqrt(mean_squared_error(y_true, y_pred)))
    mape = float(np.mean(np.abs((y_true - y_pred) / y_true)) * 100.0)
    r2 = float(r2_score(y_true, y_pred))
    adj_r2 = (
        float(1.0 - (1.0 - r2) * (n - 1) / (n - n_features - 1))
        if n > n_features + 1
        else r2
    )
    return {
        "MAE": round(mae, 2),
        "RMSE": round(rmse, 2),
        "MAPE": round(mape, 2),
        "R2": round(r2, 4),
        "Adjusted_R2": round(adj_r2, 4),
    }


def fit_mlr_hedonic(
    staging_path: Path = STAGING_PATH,
    feature_cols: list[str] | None = None,
    include_kecamatan_dummies: bool = True,
    ridge_alpha: float = 1.0,
    output_json_path: Path | None = COEFFICIENTS_OUTPUT_PATH,
) -> dict:
    """
    Train OLS Multiple Linear Regression and Ridge benchmark on `model_ready == 1`,
    compute intercept, Rupiah slopes, and residuals, and export summary JSON.

    This historical baseline uses the random row split and canonical staging.
    Grouped evaluation and fold-local preprocessing are handled separately.
    """
    raw_df = pd.read_csv(staging_path, sep=None, engine="python")
    df = raw_df.loc[raw_df["model_ready"].eq(1)].copy().reset_index(drop=True)
    if df.empty:
        raise ValueError("Dataset tidak memiliki baris dengan model_ready == 1.")

    X = build_mlr_design_matrix(
        df,
        feature_cols=feature_cols,
        include_kecamatan_dummies=include_kecamatan_dummies,
    )
    y = df[TARGET_COL].astype(float)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, shuffle=True
    )

    ols = LinearRegression()
    ols.fit(X_train, y_train)

    ridge = Ridge(alpha=ridge_alpha)
    ridge.fit(X_train, y_train)

    y_pred_train = ols.predict(X_train)
    y_pred_test = ols.predict(X_test)
    y_pred_ridge_test = ridge.predict(X_test)

    residuals_test = y_test.to_numpy() - y_pred_test

    slopes = [
        {
            "feature": col,
            "slope_ols_rp": round(float(coef_ols), 2),
            "slope_ridge_rp": round(float(coef_ridge), 2),
        }
        for col, coef_ols, coef_ridge in zip(X.columns, ols.coef_, ridge.coef_)
    ]
    slopes_sorted = sorted(slopes, key=lambda item: abs(item["slope_ols_rp"]), reverse=True)

    payload = {
        "formula": "Y = B0 + B1*X1 + B2*X2 + ... + Bk*Xk + e",
        "target": TARGET_COL,
        "dataset_path": staging_path.relative_to(BASE_DIR).as_posix()
        if staging_path.is_relative_to(BASE_DIR)
        else str(staging_path),
        "evaluation_protocol": {
            "split_unit": "row",
            "test_size": 0.20,
            "random_state": 42,
            "imputation": "preprocessed_staging",
        },
        "model_ready_rows": int(len(df)),
        "train_rows": int(len(X_train)),
        "test_rows": int(len(X_test)),
        "n_features": int(X.shape[1]),
        "reference_baselines": REFERENCE_BASELINES,
        "intercept_ols_rp": round(float(ols.intercept_), 2),
        "intercept_ridge_rp": round(float(ridge.intercept_), 2),
        "ols_train_metrics": compute_regression_metrics(
            y_train.to_numpy(), y_pred_train, X.shape[1]
        ),
        "ols_test_metrics": compute_regression_metrics(
            y_test.to_numpy(), y_pred_test, X.shape[1]
        ),
        "ridge_test_metrics": compute_regression_metrics(
            y_test.to_numpy(), y_pred_ridge_test, X.shape[1]
        ),
        "residual_test_summary": {
            "mean_residual_rp": round(float(np.mean(residuals_test)), 2),
            "std_residual_rp": round(float(np.std(residuals_test)), 2),
            "min_residual_rp": round(float(np.min(residuals_test)), 2),
            "max_residual_rp": round(float(np.max(residuals_test)), 2),
        },
        "coefficients": slopes_sorted,
    }

    if output_json_path is not None:
        output_json_path.parent.mkdir(parents=True, exist_ok=True)
        output_json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    return {
        "summary": payload,
        "ols_model": ols,
        "ridge_model": ridge,
        "X_train": X_train,
        "X_test": X_test,
        "y_train": y_train,
        "y_test": y_test,
        "y_pred_test": y_pred_test,
        "residuals_test": residuals_test,
    }


if __name__ == "__main__":
    out = fit_mlr_hedonic()
    info = out["summary"]
    print(
        f"MLR Hedonic trained on {info['model_ready_rows']} rows "
        f"({info['train_rows']} train / {info['test_rows']} test, {info['n_features']} features)"
    )
    print(f"Intercept B0 (OLS) : Rp {info['intercept_ols_rp']:,.2f}")
    print(f"OLS Test Metrics   : {info['ols_test_metrics']}")
    print(f"Ridge Test Metrics : {info['ridge_test_metrics']}")
