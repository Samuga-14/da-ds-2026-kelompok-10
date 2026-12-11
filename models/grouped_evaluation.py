"""Prepare property-grouped evaluations from observed survey inputs (#132)."""

import argparse
import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd
from sklearn.model_selection import GroupKFold

from etl.normalize_survey import RAW_PATH, read_evaluation_survey
from models.features import add_model_features, build_feature_frame

WAREHOUSE_PATH = Path(__file__).resolve().parents[1] / "data" / "tobakost_survey_warehouse.db"
GROUP_COLUMNS = ["nama_kost", "kecamatan", "desa_kelurahan"]
DISTANCE_UNITS = {
    "jarak_kampus_sekolah_tempatkerja_m": ("jarak_ke_kampus_kantor_sekolah_terdekat_km", 1000),
    "jarak_pasar_minimarket_m": ("jarak_ke_pasar_km", 1000),
    "jarak_fasilitas_kesehatan_m": ("jarak_krusial_km", 1000),
    "jarak_jalan_raya_m": ("jarak_ke_jalan_raya_m", 1),
}


def load_evaluation_rows(
    raw_path: Path = RAW_PATH,
    warehouse_path: Path = WAREHOUSE_PATH,
    *,
    include_price_outliers: bool = False,
) -> pd.DataFrame:
    """Read warehouse features and restore observed distances before global imputation.

    The default is the historical model-ready cohort. Allowing price outliers uses
    fixed validity rules and removes the survey-wide IQR selection.
    """
    canonical, observed = read_evaluation_survey(raw_path)
    target = "harga_bulanan_norm"
    accepted = canonical.loc[canonical["accepted_for_analysis"].eq(1)].copy()
    ids = pd.Series(
        [f"KOST_{number:04d}" for number in range(1, len(accepted) + 1)],
        index=accepted.index,
    )
    with closing(sqlite3.connect(f"{Path(warehouse_path).resolve().as_uri()}?mode=ro", uri=True)) as conn:
        warehouse = pd.read_sql_query("SELECT * FROM vw_mart_kos_lengkap ORDER BY id_kost", conn)
    comparable_cols = GROUP_COLUMNS + [target, "model_ready"]
    expected = accepted[comparable_cols].reset_index(drop=True)
    actual = warehouse[comparable_cols].reset_index(drop=True)
    if warehouse["id_kost"].tolist() != ids.tolist() or not actual.equals(
        expected.astype(actual.dtypes.to_dict())
    ):
        raise ValueError("Warehouse berbeda dari hasil normalisasi survei. Sinkronkan sumber data terlebih dahulu.")

    keep = accepted["model_ready"].eq(1)
    if include_price_outliers:
        keep = accepted["harga_masih_berlaku"].eq(1) & accepted["duplicate_logis"].eq(0)
    selected = ids.loc[keep]
    rows = warehouse.set_index("id_kost").loc[selected.to_list()].reset_index()
    derived_distances = [name for name, _ in DISTANCE_UNITS.values()]
    rows = rows.drop(columns=[*derived_distances, "indeks_aksesibilitas_lokasi"])
    for name in DISTANCE_UNITS:
        rows[name] = observed.loc[selected.index, name].to_numpy()
    rows["status_penyewa_observed"] = observed.loc[selected.index, "status_penyewa"].to_numpy()
    return rows


def build_grouped_split(rows: pd.DataFrame) -> pd.DataFrame:
    """Reserve the first 5-fold property split as test, then build five CV folds."""
    split = rows[["id_kost", *GROUP_COLUMNS]].sort_values("id_kost").reset_index(drop=True)
    if split["id_kost"].isna().any() or not split["id_kost"].is_unique:
        raise ValueError("ID observasi untuk split harus terisi dan unik.")

    keys = split[GROUP_COLUMNS].astype("string").apply(
        lambda column: column.str.normalize("NFKC").str.casefold().str.replace(r"\s+", " ", regex=True).str.strip()
    )
    if keys.isna().any().any() or keys.eq("").any().any():
        raise ValueError("Nama kos, kecamatan, dan desa diperlukan untuk membentuk grup properti.")
    combinations = list(keys.itertuples(index=False, name=None))
    codes = {key: f"GRP_{number:04d}" for number, key in enumerate(sorted(set(combinations)), start=1)}
    split["grup_kos"] = [codes[key] for key in combinations]
    train_indices, test_indices = next(GroupKFold(n_splits=5).split(split, groups=split["grup_kos"]))
    split["bagian"] = "train"
    split.loc[test_indices, "bagian"] = "test"
    split["fold_cv"] = pd.Series(pd.NA, index=split.index, dtype="Int64")

    training = split.iloc[train_indices]
    cv = GroupKFold(n_splits=5).split(training, groups=training["grup_kos"])
    for fold, (_, validation) in enumerate(cv, start=1):
        split.loc[training.index[validation], "fold_cv"] = fold
    return split[["id_kost", "grup_kos", "bagian", "fold_cv"]]


def impute_fold_distances(
    training: pd.DataFrame, evaluation: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Fit district and global fallback medians from the training fold only."""
    distances = list(DISTANCE_UNITS)
    by_district = training.groupby("kecamatan")[distances].median()
    global_medians = training[distances].median()
    if global_medians.isna().any():
        missing = global_medians.index[global_medians.isna()].tolist()
        raise ValueError(f"Fold latih tidak memiliki observasi untuk jarak: {', '.join(missing)}")

    filled = []
    for frame in (training, evaluation):
        output = frame.copy()
        district_medians = frame[["kecamatan"]].join(by_district, on="kecamatan")
        for meters, (feature, divisor) in DISTANCE_UNITS.items():
            value = frame[meters].fillna(district_medians[meters]).fillna(global_medians[meters]).round(0)
            output[meters] = value
            output[feature] = (value / divisor).round(3)
        filled.append(output)
    return filled[0], filled[1]


def build_fold_features(
    training: pd.DataFrame, evaluation: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Build the same 21 production features after fold-local imputation."""
    fit, scored = impute_fold_distances(training, evaluation)
    return build_feature_frame(add_model_features(fit)), build_feature_frame(add_model_features(scored))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="CSV destination for the grouped split.")
    parser.add_argument(
        "--include-price-outliers",
        action="store_true",
        help="Use fixed validity rules without filtering on the survey-wide price IQR.",
    )
    args = parser.parse_args()
    rows = load_evaluation_rows(include_price_outliers=args.include_price_outliers)
    split = build_grouped_split(rows)
    split.to_csv(args.output, index=False, lineterminator="\n")
    print(f"Split tersimpan di {args.output}")
    print(split.groupby("bagian")["id_kost"].count().to_string())


if __name__ == "__main__":
    main()
