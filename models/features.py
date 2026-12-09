"""Shared feature engineering for training and model inference."""

import numpy as np
import pandas as pd


FEATURE_COLS = [
    "luas_kamar_m2", "jumlah_lantai", "km_dalam", "is_ac", "is_wifi",
    "ada_tv", "ada_meja_belajar", "parkir_mobil", "dapur_pribadi", "dapur_bersama",
    "keamanan_penjaga", "keamanan_cctv", "bebas_24jam", "listrik_termasuk",
    "jarak_ke_kampus_kantor_sekolah_terdekat_km", "jarak_ke_pasar_km",
    "jarak_krusial_km", "jarak_ke_jalan_raya_m", "is_tahunan",
    "skor_kelengkapan_fasilitas", "indeks_aksesibilitas_lokasi"
]


def add_model_features(df):
    """Apply the same binary and derived features used by the ETL pipeline (supports both survey and legacy column names)."""
    df = df.copy()
    df["km_dalam"] = (df["tipe_kamar_mandi"].astype(str).str.lower() == "dalam").astype(int)
    if "ac" in df.columns:
        df["is_ac"] = pd.to_numeric(df["ac"], errors="coerce").fillna(0).astype(int)
    else:
        df["is_ac"] = (df["ac_non_ac"].astype(str).str.lower() == "ac").astype(int)

    if "wifi_non_wifi" in df.columns:
        df["is_wifi"] = (df["wifi_non_wifi"].astype(str).str.lower() == "wifi").astype(int)
    else:
        df["is_wifi"] = (df.get("wifi", pd.Series(dtype=str)).astype(str).str.lower() == "ada").astype(int)

    df["parkir_mobil"] = df["lahan_parkir"].astype(str).str.lower().str.contains("mobil", na=False).astype(int)

    if "dapur" in df.columns:
        df["dapur_pribadi"] = (df["dapur"].astype(str).str.lower() == "pribadi").astype(int)
        df["dapur_bersama"] = (df["dapur"].astype(str).str.lower() == "bersama").astype(int)
    else:
        dapur_col = df.get("fasilitas_dapur", pd.Series(dtype=str)).astype(str).str.lower()
        df["dapur_pribadi"] = dapur_col.str.contains("pribadi", na=False).astype(int)
        df["dapur_bersama"] = dapur_col.str.contains("bersama", na=False).astype(int)

    sec_col = df["keamanan_kos"].astype(str).str.lower()
    df["keamanan_penjaga"] = sec_col.str.contains("penjaga|satpam", na=False).astype(int)
    df["keamanan_cctv"] = sec_col.str.contains("cctv", na=False).astype(int)

    night_col = df.get("aturan_jam_malam_masuk", df.get("aturan_jam_malam", pd.Series(dtype=str))).astype(str).str.lower()
    df["bebas_24jam"] = night_col.str.contains("bebas", na=False).astype(int)

    if "listrik_termasuk" in df.columns:
        df["listrik_termasuk"] = pd.to_numeric(df["listrik_termasuk"], errors="coerce").fillna(0).astype(int)
    else:
        df["listrik_termasuk"] = (df["skema_biaya_listrik"].astype(str).str.lower() == "termasuk sewa").astype(int)

    if "is_tahunan" in df.columns:
        df["is_tahunan"] = pd.to_numeric(df["is_tahunan"], errors="coerce").fillna(0).astype(int)
    elif "sewa_tahunan" in df.columns:
        df["is_tahunan"] = pd.to_numeric(df["sewa_tahunan"], errors="coerce").fillna(0).astype(int)
    else:
        df["is_tahunan"] = (df["sewa_tahunan_bulanan"].astype(str).str.lower() == "tahunan").astype(int)

    if "jarak_ke_kampus_kantor_sekolah_terdekat_km" not in df.columns and "jarak_kampus_sekolah_tempatkerja_m" in df.columns:
        df["jarak_ke_kampus_kantor_sekolah_terdekat_km"] = (df["jarak_kampus_sekolah_tempatkerja_m"] / 1000.0).round(3)
    if "jarak_ke_pasar_km" not in df.columns and "jarak_pasar_minimarket_m" in df.columns:
        df["jarak_ke_pasar_km"] = (df["jarak_pasar_minimarket_m"] / 1000.0).round(3)
    if "jarak_krusial_km" not in df.columns and "jarak_fasilitas_kesehatan_m" in df.columns:
        df["jarak_krusial_km"] = (df["jarak_fasilitas_kesehatan_m"] / 1000.0).round(3)
    if "jarak_ke_jalan_raya_m" not in df.columns and "jarak_jalan_raya_m" in df.columns:
        df["jarak_ke_jalan_raya_m"] = df["jarak_jalan_raya_m"].round(0)

    return add_derived_features(df)


def add_derived_features(df):
    """Calculate the shared facility score and location-accessibility index."""
    df = df.copy()
    df["skor_kelengkapan_fasilitas"] = (
        df["km_dalam"] * 2.5 +
        df["is_ac"] * 3.5 +
        df["is_wifi"] * 1.5 +
        df["ada_tv"] * 0.5 +
        df["ada_meja_belajar"] * 0.5 +
        df["parkir_mobil"] * 0.5 +
        df["dapur_pribadi"] * 0.5 +
        df["keamanan_penjaga"] * 0.5
    ).round(1)

    df["indeks_aksesibilitas_lokasi"] = (
        (1.0 / (1.0 + df["jarak_ke_kampus_kantor_sekolah_terdekat_km"])) * 35 +
        (1.0 / (1.0 + df["jarak_ke_pasar_km"])) * 25 +
        (1.0 / (1.0 + df["jarak_krusial_km"])) * 20 +
        (1.0 / (1.0 + df["jarak_ke_jalan_raya_m"] / 100.0)) * 20
    ).round(1)
    return df


def build_feature_frame(df):
    """Return model input in the canonical training and inference column order."""
    missing = [column for column in FEATURE_COLS if column not in df.columns]
    if missing:
        raise ValueError(f"Fitur model tidak tersedia: {', '.join(missing)}")
    return df.loc[:, FEATURE_COLS]

# ============================================================
# MODEL READINESS VALIDATION
# Validasi data sebelum digunakan untuk training
# ============================================================

TARGET_COL = "harga_bulanan_norm"

MODEL_READY_SOURCE_COLS = [
    "tipe_kamar_mandi",
    "ac_non_ac",
    "wifi_non_wifi",
    "lahan_parkir",
    "dapur",
    "keamanan_kos",
    "aturan_jam_malam_masuk",
    "skema_biaya_listrik",
    "sewa_tahunan_bulanan",
]

MODEL_READY_ALLOWED_CATEGORIES = {
    "tipe_kamar_mandi": {"dalam", "luar"},
    "ac_non_ac": {"ac", "non-ac"},
    "wifi_non_wifi": {"wifi", "non-wifi"},
    "lahan_parkir": {"mobil & motor", "motor", "tidak ada"},
    "dapur": {"pribadi", "bersama", "tidak ada"},
    "keamanan_kos": {"penjaga & cctv", "cctv saja", "tidak ada"},
    "aturan_jam_malam_masuk": {
        "bebas 24 jam",
        "ada batas jam malam",
    },
    "skema_biaya_listrik": {"termasuk sewa", "token sendiri"},
    "sewa_tahunan_bulanan": {"tahunan", "bulanan"},
}

BINARY_FEATURE_COLS = [
    "km_dalam", "is_ac", "is_wifi", "ada_tv",
    "ada_meja_belajar", "parkir_mobil",
    "dapur_pribadi", "dapur_bersama",
    "keamanan_penjaga", "keamanan_cctv",
    "bebas_24jam", "listrik_termasuk", "is_tahunan",
]

NON_NEGATIVE_FEATURE_COLS = [
    "jarak_ke_kampus_kantor_sekolah_terdekat_km",
    "jarak_ke_pasar_km",
    "jarak_krusial_km",
    "jarak_ke_jalan_raya_m",
]


def _model_ready_flag(series: pd.Series) -> pd.Series:
    """Membaca berbagai format status model_ready."""

    if pd.api.types.is_bool_dtype(series):
        return series.fillna(False).astype(bool)

    numeric = pd.to_numeric(series, errors="coerce").eq(1)

    text = (
        series.astype("string")
        .str.strip()
        .str.lower()
    )

    accepted_true = {
        "true", "1", "yes", "y",
        "ready", "model_ready", "siap",
    }

    return (numeric | text.isin(accepted_true)).fillna(False)


def build_model_ready_mask(
    df: pd.DataFrame,
    target_col: str = TARGET_COL,
) -> pd.Series:
    """Memeriksa kelayakan baris data sebelum training."""

    required = list(FEATURE_COLS) + [target_col]
    missing = [col for col in required if col not in df.columns]

    if missing:
        raise ValueError(
            "Kolom wajib model_ready tidak tersedia: "
            + ", ".join(missing)
        )

    numeric = df[required].apply(pd.to_numeric, errors="coerce")
    values = numeric.to_numpy(dtype=float)

    ready = pd.Series(
        np.isfinite(values).all(axis=1),
        index=df.index,
        dtype=bool,
    )

    source_cols = [
        col for col in MODEL_READY_SOURCE_COLS
        if col in df.columns
    ]

    source_valid = pd.Series(True, index=df.index)

    for col in source_cols:
        normalized = (
            df[col].astype("string")
            .str.strip()
            .str.lower()
        )

        source_valid &= normalized.isin(
            MODEL_READY_ALLOWED_CATEGORIES[col]
        )

    ready &= source_valid

    if "model_ready" in df.columns:
        ready &= _model_ready_flag(df["model_ready"])

    ready &= numeric[target_col].gt(0)
    ready &= numeric["luas_kamar_m2"].gt(0)

    floors = numeric["jumlah_lantai"]
    ready &= floors.ge(1)

    ready &= np.isclose(
        floors.to_numpy(dtype=float),
        np.round(floors.to_numpy(dtype=float)),
    )

    for col in BINARY_FEATURE_COLS:
        ready &= numeric[col].isin([0, 1])

    for col in NON_NEGATIVE_FEATURE_COLS:
        ready &= numeric[col].ge(0)

    ready &= numeric["skor_kelengkapan_fasilitas"].between(0, 10)
    ready &= numeric["indeks_aksesibilitas_lokasi"].between(0, 100)

    return ready.fillna(False).rename("model_ready")
