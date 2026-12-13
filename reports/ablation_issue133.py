"""Issue #133: fixed RF ablation on TRAIN folds and district holdouts only.
Adapted from the TobaKost V2 candidate with independent split verification.
The test partition is reserved for #112.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from etl.normalize_survey import RAW_PATH
from models.features import FEATURE_COLS, TARGET_COL
from models.grouped_evaluation import (
    WAREHOUSE_PATH,
    build_fold_features,
    build_grouped_split,
    load_evaluation_rows,
)

SPLIT_COLUMNS = ["id_kost", "grup_kos", "bagian", "fold_cv"]
FACILITY = {"km_dalam", "is_ac", "is_wifi", "ada_tv", "ada_meja_belajar",
            "parkir_mobil", "dapur_pribadi", "dapur_bersama", "keamanan_penjaga",
            "keamanan_cctv", "bebas_24jam", "listrik_termasuk", "skor_kelengkapan_fasilitas"}
DISTANCE = {"jarak_ke_kampus_kantor_sekolah_terdekat_km", "jarak_ke_pasar_km",
            "jarak_krusial_km", "jarak_ke_jalan_raya_m", "indeks_aksesibilitas_lokasi"}
PARAMS = dict(n_estimators=150, max_depth=6, min_samples_leaf=2, random_state=42, n_jobs=1)


def verify_split(rows, manifest):
    if not set(SPLIT_COLUMNS).issubset(manifest):
        raise ValueError("Split lacks required columns")
    if rows.id_kost.isna().any() or manifest.id_kost.isna().any():
        raise ValueError("Missing ID")
    if not rows.id_kost.is_unique or not manifest.id_kost.is_unique:
        raise ValueError("Duplicate ID")
    if set(rows.id_kost) != set(manifest.id_kost):
        raise ValueError("ID mismatch: regenerate agreed manifest; do not silently drop rows")
    expected = build_grouped_split(rows).sort_values("id_kost").reset_index(drop=True)
    recorded = manifest[SPLIT_COLUMNS].sort_values("id_kost").reset_index(drop=True)
    recorded["fold_cv"] = recorded["fold_cv"].astype("Int64")
    try:
        pd.testing.assert_frame_equal(recorded, expected, check_dtype=False)
    except AssertionError as error:
        raise ValueError("Split does not match the property groups and folds from #132") from error

    merged = rows.merge(recorded, on="id_kost", validate="one_to_one")
    if merged.grup_kos.isna().any() or not merged.bagian.isin(["train", "test"]).all():
        raise ValueError("Invalid group/partition")
    train = merged[merged.bagian.eq("train")].copy()
    test = merged[merged.bagian.eq("test")]
    if train.empty or test.empty or set(train.grup_kos) & set(test.grup_kos):
        raise ValueError("Property overlap or empty partition")
    if not test.fold_cv.isna().all() or train.fold_cv.isna().any():
        raise ValueError("Invalid fold assignments")
    if set(train.fold_cv) != {1, 2, 3, 4, 5} or train.groupby("grup_kos").fold_cv.nunique().max() != 1:
        raise ValueError("Group crosses CV folds")
    if not np.isfinite(train[TARGET_COL]).all() or not train[TARGET_COL].gt(0).all():
        raise ValueError("Invalid target")
    return train, len(test)


def evaluate(fit, val, builder, columns):
    if set(fit.id_kost) & set(val.id_kost) or set(fit.grup_kos) & set(val.grup_kos):
        raise ValueError("Overlap in evaluation fold")
    a, b = builder(fit, val)
    if list(a.index) != list(fit.index) or list(b.index) != list(val.index):
        raise ValueError("Feature/target index mismatch")
    model = RandomForestRegressor(**PARAMS).fit(a[columns], fit[TARGET_COL])
    return float(mean_absolute_error(val[TARGET_COL], model.predict(b[columns])))


def run(args):
    if args.output.exists():
        raise FileExistsError("Choose a new output directory")
    rows = load_evaluation_rows(include_price_outliers=args.include_price_outliers)
    manifest = pd.read_csv(args.split, dtype={"id_kost": str, "grup_kos": str})
    train, ntest = verify_split(rows, manifest)
    if (FACILITY | DISTANCE) - set(FEATURE_COLS):
        raise ValueError("Feature contract changed; review scenario groups")
    scenarios = {"complete": list(FEATURE_COLS),
                 "without_facilities": [x for x in FEATURE_COLS if x not in FACILITY],
                 "without_accessibility": [x for x in FEATURE_COLS if x not in DISTANCE]}
    results = []
    for fold in range(1, 6):
        fit, val = train[train.fold_cv.ne(fold)], train[train.fold_cv.eq(fold)]
        for name, columns in scenarios.items():
            mae = evaluate(fit, val, build_fold_features, columns)
            results.append(dict(scenario=name, fold=fold, n_train=len(fit), n_validation=len(val), n_features=len(columns), mae_rp=mae))
    folds = pd.DataFrame(results)
    summary = folds.groupby("scenario", sort=False).agg(n_features=("n_features", "first"), mean_mae_rp=("mae_rp", "mean"), sd_mae_rp=("mae_rp", "std")).reset_index()
    reference = summary.loc[summary.scenario.eq("complete"), "mean_mae_rp"].iloc[0]
    summary["delta_vs_complete_rp"] = summary.mean_mae_rp - reference
    districts = []
    if train.kecamatan.isna().any() or train.kecamatan.nunique() < 2:
        raise ValueError("Invalid districts for spatial validation")
    for district in sorted(train.kecamatan.unique()):
        val, fit = train[train.kecamatan.eq(district)], train[train.kecamatan.ne(district)]
        districts.append(dict(kecamatan=district, n_train=len(fit), n_validation=len(val), mae_rp=evaluate(fit, val, build_fold_features, scenarios["complete"])))
    district = pd.DataFrame(districts)
    protocol = {
        "scope": "Training partition only. Holdout reserved for #112.",
        "algorithm": "RandomForestRegressor",
        "parameters": PARAMS,
        "scikit_learn": sklearn.__version__,
        "include_price_outliers": args.include_price_outliers,
        "n_train": len(train),
        "n_test_reserved": ntest,
        "n_training_property_groups": int(train.grup_kos.nunique()),
        "raw_source": RAW_PATH.relative_to(ROOT).as_posix(),
        "raw_sha256": hashlib.sha256(RAW_PATH.read_bytes()).hexdigest(),
        "warehouse_source": WAREHOUSE_PATH.relative_to(ROOT).as_posix(),
        "warehouse_sha256": hashlib.sha256(WAREHOUSE_PATH.read_bytes()).hexdigest(),
        "split_file": args.split.name,
        "split_sha256_lf": hashlib.sha256(args.split.read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
        "feature_scenarios": scenarios,
        "district_weighted_mae_rp": float(np.average(district.mae_rp, weights=district.n_validation)),
        "limitations": (
            "Fixed baseline and a single survey period. District validation uses the training "
            "partition. Property identity is proxied by normalized name and administrative area. "
            "The primary cohort uses the survey-wide historical IQR filter."
        ),
    }
    args.output.mkdir(parents=True, exist_ok=False)
    folds.to_csv(args.output / "ablation_folds.csv", index=False)
    summary.to_csv(args.output / "ablation_summary.csv", index=False)
    district.to_csv(args.output / "district_validation.csv", index=False)
    (args.output / "protocol.json").write_text(json.dumps(protocol, indent=2) + "\n", encoding="utf-8")
    print(summary.to_string(index=False))
    print("District weighted MAE:", protocol["district_weighted_mae_rp"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--include-price-outliers", action="store_true")
    run(parser.parse_args())
