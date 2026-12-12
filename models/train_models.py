"""Canonical model training entrypoint (#112).

Delegates production training to the property-grouped 5-fold cross-validation
pipeline (`models.grouped_release.train_and_publish`), preserving historical
`data/split_ids.csv` and publishing validated artifacts atomically.
"""
import os
import sqlite3
import sys

import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if __package__ in (None, "") and BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from models.features import add_model_features
from models.grouped_release import train_and_publish

SURVEY_DB_PATH = os.path.join(BASE_DIR, "data", "tobakost_survey_warehouse.db")
DB_PATH = SURVEY_DB_PATH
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
        "MAE": float(mae),
        "RMSE": float(rmse),
        "MAPE": float(mape),
        "R2": float(r2),
    }


def train_and_save():
    if not os.path.exists(DB_PATH):
        raise FileNotFoundError(f"SQLite Data Warehouse tidak ditemukan: {DB_PATH}")
    train_and_publish()


if __name__ == "__main__":
    train_and_save()
