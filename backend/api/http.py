"""
TobaKost Analytics & ML — Backend Server (Arsitektur Paket A)
Stack: Python built-in HTTP REST API + SQLite Star Schema Data Warehouse + Pre-trained ML Models (.pkl)
Frontend: HTML5 + Tailwind CSS + Chart.js + Leaflet.js (frontend/index.html)

Cara Menjalankan:
1. Klik tombol Run Python File di VS Code, ATAU
2. Ketik di terminal: python server.py
Server akan otomatis berjalan di http://localhost:8000 dan membuka browser.
"""
import hashlib
import hmac
import os
import secrets
import sys
import json
import logging
import math
import pickle
import sqlite3
import subprocess
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs

import numpy as np
import pandas as pd
import sklearn

from models.features import FEATURE_COLS, add_derived_features, add_model_features, build_feature_frame
from models.holdout_payload import load_holdout_payload
from services.analytics_service import (
    FACILITY_FILTERS,
    SIMULATABLE_FACILITIES,
    classify_fair_price,
    enrich_price_analysis,
    feature_importance,
    get_price_summary,
    get_storytelling_insights,
    simulate_facility_upgrades,
)
from services.database import connect, connection, ensure_readable_object, validate
from services.public_listings import read_public_listings, summarize_public_listings
from services.public_disclosure import (
    MIN_PUBLIC_GROUP,
    merge_histogram_bins,
    public_area_finder_profiles,
    public_dashboard_crosstabs,
    public_dashboard_distance_correlations,
    public_dashboard_price_groups,
    public_descriptive_stats,
    public_distance_report,
    public_storytelling,
    rounded_price,
    visible_group_keys,
)
from server_config import (
    BASE_DIR,
    DB_PATH,
    ETL_SCRIPT_PATH,
    FRONTEND_HTML_PATH,
    HOST,
    ADMIN_API_KEY,
    PUBLIC_LISTINGS_PATH,
    ALLOW_PUBLIC_ROW_DATA,
    MODEL_PKL_PATH,
    PORT,
    SURVEY_QUALITY_PATH,
    SURVEY_STAGING_PATH,
    TRAIN_SCRIPT_PATH,
)
LOGGER = logging.getLogger("tobakost")
MODEL_BUNDLE = None
MODEL_DIR = os.path.join(BASE_DIR, "models")
REGISTRY_MANIFEST_PATH = os.path.join(MODEL_DIR, "registry", "model_manifest.json")
GROUPED_SPLIT_PATH = os.path.join(BASE_DIR, "data", "split_ids_ablation.csv")
MANIFEST_REQUIRED_KEYS = ("model_artifact", "features", "best_algorithm", "sklearn_version")
DISTANCE_REPORT_URL = "/reports/figures/issue-30/ringkasan_jarak_meter.json"
_PUBLIC_ID_SALT = secrets.token_hex(16)
_PUBLIC_ANALYTICS_RECORD_COLUMNS = frozenset({
    "ac",
    "ac_non_ac",
    "accepted_for_analysis",
    "ada_cermin",
    "ada_dipan",
    "ada_kasur",
    "ada_kulkas_pribadi",
    "ada_lemari",
    "ada_meja_belajar",
    "ada_shower",
    "ada_tv",
    "ada_water_heater",
    "air_gunung",
    "air_pdam",
    "air_sumur_bor",
    "air_sumur_gali",
    "aturan_jam_malam_masuk",
    "bebas_24jam",
    "dapur",
    "dapur_bersama",
    "dapur_pribadi",
    "desa_kelurahan",
    "fasilitas",
    "fasilitas_cuci_jemur",
    "fasilitas_dapur_kulkas",
    "fasilitas_kamar_detail",
    "harga_bulanan_norm",
    "id_kost",
    "indeks_aksesibilitas_lokasi",
    "is_ac",
    "is_tahunan",
    "is_wifi",
    "jarak_fasilitas_kesehatan_m",
    "jarak_ibadah_m",
    "jarak_jalan_raya_m",
    "jarak_kampus_sekolah_tempatkerja_m",
    "jarak_ke_jalan_raya_m",
    "jarak_ke_kampus_kantor_sekolah_terdekat_km",
    "jarak_ke_pasar_km",
    "jarak_krusial_km",
    "jarak_laundry_m",
    "jarak_pasar_minimarket_m",
    "jarak_pusat_kota_m",
    "jarak_tempat_ibadah_m",
    "jenis_kos",
    "jumlah_lantai",
    "kategori_lantai",
    "kategori_penghuni",
    "keamanan_cctv",
    "keamanan_kos",
    "keamanan_penjaga",
    "kecamatan",
    "kelengkapan_kamar_mandi",
    "klasifikasi_jarak_fasilitas_kesehatan",
    "klasifikasi_jarak_jalan_raya",
    "klasifikasi_jarak_kampus_sekolah_tempatkerja",
    "klasifikasi_jarak_laundry",
    "klasifikasi_jarak_pasar_minimarket",
    "klasifikasi_jarak_pusat_kota",
    "klasifikasi_jarak_tempat_ibadah",
    "kloset_duduk",
    "kloset_jongkok",
    "km_dalam",
    "kode_unit_kos",
    "lahan_parkir",
    "listrik_termasuk",
    "luas_kamar_m2",
    "nama_kost",
    "parkir_mobil",
    "parkir_motor",
    "periode_sewa",
    "pred_rf",
    "selisih_persen",
    "sewa_tahunan_bulanan",
    "skema_biaya_listrik",
    "skor_kelengkapan_fasilitas",
    "status_kewajaran",
    "status_penyewa",
    "sumber_air_utama",
    "tahun_mulai_sewa",
    "tipe_kamar_mandi",
    "wifi",
    "wifi_non_wifi",
})
_PUBLIC_ISSUE44_RECORD_COLUMNS = frozenset({
    "accepted_for_analysis",
    "ac_non_ac",
    "aturan_jam_malam_masuk",
    "desa_kelurahan",
    "fasilitas_cuci_jemur",
    "fasilitas_dapur_kulkas",
    "fasilitas_kamar_detail",
    "harga_bulanan_norm",
    "id_kost",
    "jenis_kos",
    "kategori_lantai",
    "kategori_penghuni",
    "keamanan_kos",
    "kecamatan",
    "kelengkapan_kamar_mandi",
    "kode_unit_kos",
    "lahan_parkir",
    "luas_kamar_m2",
    "nama_kost",
    "periode_sewa",
    "sewa_tahunan_bulanan",
    "skema_biaya_listrik",
    "status_penyewa",
    "sumber_air_utama",
    "tahun_mulai_sewa",
    "tipe_kamar_mandi",
    "wifi_non_wifi",
})
_PUBLIC_WAREHOUSE_STRIPPED_COLUMNS = frozenset({
    "biaya_tambahan_rp",
    "duplicate_logis",
    "exact_duplicate",
    "harga_masih_berlaku",
    "harga_sewa",
    "id_aturan",
    "id_kontrak",
    "id_lokasi",
    "id_spesifikasi",
    "is_biaya_tambahan",
    "kos_aktif",
    "latitude",
    "longitude",
    "model_ready",
    "nama_tempat_krusial",
    "price_anomaly_iqr",
    "source_url",
    "status_harga",
    "tujuan_utama",
})


def _is_admin_request(headers):
    return bool(ADMIN_API_KEY) and headers.get("X-API-Key") == ADMIN_API_KEY


def _public_record_id(raw_id):
    digest = hmac.new(
        _PUBLIC_ID_SALT.encode("utf-8"),
        str(raw_id).encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()[:12].upper()
    return f"PUB_{digest}"


def _coarsen_public_rp(value, step=5000):
    if value is None:
        return None
    try:
        numeric = float(value)
    except (TypeError, ValueError):
        return value
    if not math.isfinite(numeric):
        return None
    return int(round(numeric / step) * step)


def _public_kos_label(row):
    kecamatan = str(row.get("kecamatan") or "").strip()
    return f"Unit Kos ({kecamatan})" if kecamatan else "Unit Kos (Tersamarkan)"


def _sanitize_public_analytics_records(records):
    """Apply strict UI allowlist and strip split IDs, kos names, and raw residuals from public records."""
    sanitized = []
    for row in records:
        item = {
            key: value
            for key, value in row.items()
            if key in _PUBLIC_ANALYTICS_RECORD_COLUMNS
        }
        raw_id = row.get("id_kost")
        if raw_id is not None:
            public_id = _public_record_id(raw_id)
            item["id_kost"] = public_id
            if "kode_unit_kos" in item:
                item["kode_unit_kos"] = public_id
        if "nama_kost" in item:
            item["nama_kost"] = _public_kos_label(item)
        if "pred_rf" in item:
            item["pred_rf"] = _coarsen_public_rp(item["pred_rf"])
        if "selisih_persen" in item and item["selisih_persen"] is not None:
            try:
                val = float(item["selisih_persen"])
                item["selisih_persen"] = round(val, 0) if math.isfinite(val) else None
            except (TypeError, ValueError):
                item["selisih_persen"] = None
        sanitized.append(item)
    sanitized.sort(
        key=lambda r: (
            str(r.get("kecamatan") or ""),
            float(r.get("harga_bulanan_norm") or 0),
            str(r.get("id_kost") or ""),
        )
    )
    return sanitized


def _sanitize_public_issue44_records(records):
    """Apply Issue #44 allowlist and mask raw split IDs and kos names for public callers."""
    sanitized = []
    for row in records:
        item = {
            key: value
            for key, value in row.items()
            if key in _PUBLIC_ISSUE44_RECORD_COLUMNS
        }
        raw_id = row.get("id_kost")
        if raw_id is not None:
            public_id = _public_record_id(raw_id)
            item["id_kost"] = public_id
            if "kode_unit_kos" in item:
                item["kode_unit_kos"] = public_id
        if "nama_kost" in item:
            item["nama_kost"] = _public_kos_label(item)
        sanitized.append(item)
    sanitized.sort(
        key=lambda r: (
            str(r.get("kecamatan") or ""),
            float(r.get("harga_bulanan_norm") or 0),
            str(r.get("id_kost") or ""),
        )
    )
    return sanitized


def _sanitize_public_warehouse_rows(rows):
    """Redact row identifiers, kos names, and sensitive linking columns in public warehouse previews."""
    sanitized = []
    has_id = False
    for row in rows:
        item = {
            key: value
            for key, value in row.items()
            if key not in _PUBLIC_WAREHOUSE_STRIPPED_COLUMNS
        }
        raw_id = row.get("id_kost")
        if raw_id is not None:
            has_id = True
            public_id = _public_record_id(raw_id)
            item["id_kost"] = public_id
            if "kode_unit_kos" in item:
                item["kode_unit_kos"] = public_id
        elif item.get("kode_unit_kos") is not None:
            item["kode_unit_kos"] = _public_record_id(item["kode_unit_kos"])
        if "nama_kost" in item:
            item["nama_kost"] = _public_kos_label(row)
        sanitized.append(item)
    if has_id:
        sanitized.sort(key=lambda r: str(r.get("id_kost") or ""))
    return sanitized


def _sanitize_public_warehouse_columns(columns):
    return [col for col in columns if col not in _PUBLIC_WAREHOUSE_STRIPPED_COLUMNS]


class RequestValidationError(ValueError):
    """Raised when an API request contains invalid user input."""


class ModelUnavailableError(RuntimeError):
    """Raised when the model artifact cannot be loaded safely."""


def ensure_database():
    """Ensure the SQLite warehouse exists without retraining models implicitly."""
    if not os.path.exists(DB_PATH):
        print("[INIT] Membangun SQLite Star Schema Data Warehouse...")
        subprocess.run([sys.executable, ETL_SCRIPT_PATH, "--full"], check=True, cwd=BASE_DIR)


def read_model_manifest():
    """Baca models/registry/model_manifest.json: penunjuk model terbaik yang aktif."""
    if not os.path.exists(REGISTRY_MANIFEST_PATH):
        raise ModelUnavailableError(
            "Manifest model tidak ditemukan di models/registry/. Jalankan `python models/train_models.py` dari folder proyek."
        )
    try:
        with open(REGISTRY_MANIFEST_PATH, "r", encoding="utf-8") as f:
            manifest = json.load(f)
    except (OSError, json.JSONDecodeError) as exc:
        raise ModelUnavailableError(
            "Manifest model rusak atau tidak bisa dibaca. Jalankan `python models/train_models.py`."
        ) from exc
    if not isinstance(manifest, dict):
        raise ModelUnavailableError("Format manifest model tidak valid; latih ulang dengan models/train_models.py.")
    missing = [key for key in MANIFEST_REQUIRED_KEYS if key not in manifest]
    if missing:
        raise ModelUnavailableError(f"Manifest model tidak lengkap, kunci hilang: {', '.join(missing)}.")
    return manifest


def resolve_model_artifact(manifest):
    """Ubah model_artifact di manifest menjadi path file; wajib berada di dalam folder models/."""
    artifact_path = os.path.abspath(os.path.join(BASE_DIR, str(manifest["model_artifact"])))
    models_root = os.path.abspath(MODEL_DIR)
    if os.path.commonpath([artifact_path, models_root]) != models_root:
        raise ModelUnavailableError("Lokasi model pada manifest berada di luar folder models/.")
    if not os.path.exists(artifact_path):
        raise ModelUnavailableError(
            f"File model {manifest['model_artifact']} tidak ditemukan. Jalankan `python models/train_models.py` untuk melatih dan menyimpan model."
        )
    return artifact_path


def load_model_bundle():
    global MODEL_BUNDLE
    ensure_database()
    if MODEL_BUNDLE is not None:
        return MODEL_BUNDLE

    manifest = read_model_manifest()
    if manifest["features"] != FEATURE_COLS:
        raise ModelUnavailableError(
            "Daftar fitur pada manifest tidak sesuai dengan fitur API; latih ulang model dengan models/train_models.py."
        )
    artifact_path = resolve_model_artifact(manifest)
    expected_sha256 = manifest.get("artifact_sha256")
    if expected_sha256:
        actual_sha256 = hashlib.sha256(Path(artifact_path).read_bytes()).hexdigest()
        if actual_sha256 != expected_sha256:
            raise ModelUnavailableError(
                "Hash SHA-256 artefak model tidak cocok dengan manifest. Latih ulang atau publikasikan ulang artefak model."
            )
    try:
        with open(artifact_path, "rb") as f:
            bundle = pickle.load(f)
    except Exception as exc:
        LOGGER.exception("Gagal memuat bundle model dari %s", artifact_path)
        raise ModelUnavailableError(
            "File model tidak kompatibel atau rusak. Jalankan `python models/train_models.py` dengan dependensi dari requirements.txt."
        ) from exc

    if not isinstance(bundle, dict):
        raise ModelUnavailableError("Format bundle model tidak valid; latih ulang dengan models/train_models.py.")
    artifact_version = bundle.get("sklearn_version")
    if artifact_version != sklearn.__version__:
        raise ModelUnavailableError(
            f"Model dibuat dengan scikit-learn {artifact_version or 'versi tidak tercatat'}, "
            f"tetapi runtime menggunakan {sklearn.__version__}. Jalankan `python models/train_models.py`."
        )
    if bundle.get("features") != FEATURE_COLS:
        raise ModelUnavailableError("Urutan fitur model tidak sesuai dengan fitur API; latih ulang model.")
    if bundle.get("features") != manifest["features"] or bundle.get("best_algorithm") != manifest["best_algorithm"]:
        raise ModelUnavailableError("Manifest tidak cocok dengan isi file model; latih ulang dengan models/train_models.py.")
    expected_models = {
        "Linear Regression (Baseline)",
        "Ridge Regression (L2 Tuned)",
        "Random Forest Regressor (Tuned)",
        "Gradient Boosting (Tuned)",
    }
    if set(bundle.get("all_models", {})) != expected_models:
        raise ModelUnavailableError("Bundle tidak memuat keempat model yang didukung.")
    if set(bundle.get("metrics", {})) != expected_models:
        raise ModelUnavailableError("Metrik model tidak lengkap atau tidak konsisten dengan bundle.")
    MODEL_BUNDLE = bundle
    return MODEL_BUNDLE


def _validate_database():
    ensure_database()
    return validate()


def _json_safe(value):
    if isinstance(value, dict):
        return {str(key): _json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(item) for item in value]
    if isinstance(value, np.generic):
        return _json_safe(value.item())
    if value is pd.NA or value is pd.NaT:
        return None
    if isinstance(value, float) and not math.isfinite(value):
        return None
    return value


def _read_survey_staging_csv(path):
    return pd.read_csv(path, sep=None, engine="python")


def _build_survey_eda_payload(*, include_private=False):
    base_dir = Path(BASE_DIR)
    staging_path = base_dir / "data" / "staging" / "survey_clean_v1.csv"
    if not staging_path.exists():
        return None

    df = _read_survey_staging_csv(staging_path)
    analysis = df.loc[df["accepted_for_analysis"].eq(1)].copy()
    prices = pd.to_numeric(analysis["harga_bulanan_norm"], errors="coerce").dropna()
    areas = pd.to_numeric(analysis["luas_kamar_m2"], errors="coerce").dropna()

    def median_rows(column):
        result = (
            analysis.groupby(column)["harga_bulanan_norm"]
            .agg(["count", "median"])
            .dropna()
            .reset_index()
            .sort_values("median")
        )
        visible = visible_group_keys(result["count"], len(prices))
        items = []
        for _, row in result.iterrows():
            cnt = int(row["count"])
            if not include_private and row.name not in visible:
                continue
            med = float(row["median"])
            items.append(
                {
                    "label": str(row[column]),
                    "median": med if include_private else float(_coarsen_public_rp(med)),
                    "count": cnt,
                }
            )
        return items

    price_min = math.floor(float(prices.min()) / 50000.0) * 50000.0 if len(prices) else 0.0
    price_max = math.ceil(float(prices.max()) / 50000.0) * 50000.0 if len(prices) else 1000000.0
    if price_max <= price_min:
        price_max = price_min + 50000.0
    area_min = math.floor(float(areas.min()) / 2.0) * 2.0 if len(areas) else 0.0
    area_max = math.ceil(float(areas.max()) / 2.0) * 2.0 if len(areas) else 36.0
    if area_max <= area_min:
        area_max = area_min + 2.0

    hist_prices = (
        np.histogram(prices, bins=12)
        if include_private
        else np.histogram(prices, bins=12, range=(price_min, price_max))
    )
    hist_areas = (
        np.histogram(areas, bins=12)
        if include_private
        else np.histogram(areas, bins=12, range=(area_min, area_max))
    )
    price_counts, price_edges = (values.tolist() for values in hist_prices)
    area_counts, area_edges = (values.tolist() for values in hist_areas)
    if not include_private:
        price_counts, price_edges = merge_histogram_bins(price_counts, price_edges)
        area_counts, area_edges = merge_histogram_bins(area_counts, area_edges)

    def _facility_stat(mask):
        subset = pd.to_numeric(
            analysis.loc[mask, "harga_bulanan_norm"], errors="coerce"
        ).dropna()
        if subset.empty:
            return {"median": None, "count": 0}
        if not include_private and min(len(subset), len(prices) - len(subset)) < MIN_PUBLIC_GROUP:
            return {"median": None, "count": 0}
        med = float(subset.median())
        return {
            "median": med if include_private else float(_coarsen_public_rp(med)),
            "count": int(len(subset)),
        }

    wifi_flags = pd.to_numeric(analysis["is_wifi"], errors="coerce")
    bathroom_flags = pd.to_numeric(analysis["km_dalam"], errors="coerce")
    facility_groups = {
        "AC": {
            "Ada AC": _facility_stat(analysis["ac"].eq(1)),
            "Tidak ada AC": _facility_stat(analysis["ac"].eq(0)),
        },
        "Wi-Fi": {
            "Ada Wi-Fi": _facility_stat(wifi_flags.eq(1)),
            "Tanpa Wi-Fi": _facility_stat(wifi_flags.eq(0)),
        },
        "Kamar mandi": {
            "KM dalam": _facility_stat(bathroom_flags.eq(1)),
            "KM luar/lainnya": _facility_stat(bathroom_flags.eq(0)),
        },
    }

    distance_columns = [column for column in analysis.columns if column.startswith("jarak_")]
    distance_corr = {}
    for column in distance_columns:
        pair = pd.DataFrame({
            "harga": pd.to_numeric(analysis["harga_bulanan_norm"], errors="coerce"),
            "jarak": pd.to_numeric(analysis[column], errors="coerce"),
        }).dropna()
        if not include_private and len(pair) < MIN_PUBLIC_GROUP:
            continue
        corr = float(pair.corr(method="spearman").iloc[0, 1]) if len(pair) >= 2 else 0.0
        distance_corr[column] = corr

    q1 = float(prices.quantile(0.25)) if len(prices) else 0.0
    q3 = float(prices.quantile(0.75)) if len(prices) else 0.0
    iqr = q3 - q1
    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr
    outlier_count = int(((prices < lower) | (prices > upper)).sum())
    missing = df.isna().sum().sort_values(ascending=False)
    missing = missing.drop(
        labels=[column for column in ["rejection_reason"] if column in missing.index],
        errors="ignore",
    )

    try:
        quality_manifest = json.loads(
            (base_dir / "data" / "quality" / "survey_quality_v1.json").read_text(encoding="utf-8")
        )
    except (OSError, ValueError):
        quality_manifest = {}
    raw_count = quality_manifest.get("raw_rows") if isinstance(quality_manifest, dict) else None
    if (type(raw_count) is not int or raw_count < len(df)
            or quality_manifest.get("staging_rows") != len(df)):
        raw_count = None
    quality = {
        "raw_rows": raw_count,
        "staging_rows": int(len(df)),
        "accepted_rows": int(len(analysis)),
        "exact_duplicates": int(df["exact_duplicate"].sum()) if "exact_duplicate" in df else 0,
        "logical_duplicates": int(df["duplicate_logis"].sum()) if "duplicate_logis" in df else 0,
        "outliers": int(df["price_anomaly_iqr"].sum()) if "price_anomaly_iqr" in df else 0,
        "model_ready": int(df["model_ready"].sum()) if "model_ready" in df else 0,
        "missing": [
            {"column": str(column), "count": int(count)}
            for column, count in missing.items()
            if count > 0 and (include_private or min(count, len(df) - count) >= MIN_PUBLIC_GROUP)
        ],
    }
    if not include_private:
        accepted = len(analysis)
        for name, total in (("exact_duplicates", len(df)), ("logical_duplicates", len(df)),
                            ("outliers", accepted), ("model_ready", accepted)):
            count = quality[name]
            if 0 < min(count, total - count) < MIN_PUBLIC_GROUP:
                del quality[name]

    pair_df = pd.DataFrame(
        {
            "luas_kamar_m2": pd.to_numeric(analysis["luas_kamar_m2"], errors="coerce"),
            "harga_bulanan_norm": pd.to_numeric(
                analysis["harga_bulanan_norm"], errors="coerce"
            ),
        }
    ).dropna()
    pair_df = pair_df.sort_values(
        ["luas_kamar_m2", "harga_bulanan_norm"], kind="mergesort"
    ).reset_index(drop=True)
    n_pairs = len(pair_df)
    min_eda_bin = 20
    n_bins = max(1, min(12, n_pairs // min(min_eda_bin, max(1, n_pairs))))
    area_price_bins = []
    for idx, indices in enumerate(np.array_split(np.arange(n_pairs), n_bins), start=1):
        if len(indices) == 0 or (not include_private and len(indices) < min_eda_bin):
            continue
        chunk = pair_df.iloc[indices]
        area_price_bins.append(
            {
                "bin_index": idx,
                "bin_label": f"Kelompok Luas {idx} (n={len(chunk)})",
                "n": int(len(chunk)),
                "area_mean_m2": round(
                    round(float(chunk["luas_kamar_m2"].mean()) * 2.0) / 2.0, 1
                ),
                "price_mean_rp": float(
                    _coarsen_public_rp(chunk["harga_bulanan_norm"].mean())
                ),
            }
        )

    median_price = float(prices.median()) if len(prices) else None
    outlier_payload = {
        "n_total": int(len(prices)),
        "outlier_count": outlier_count,
        "q1_rp": q1 if include_private else float(_coarsen_public_rp(q1)),
        "median_rp": median_price
        if include_private
        else _coarsen_public_rp(median_price),
        "q3_rp": q3 if include_private else float(_coarsen_public_rp(q3)),
        "lower_fence_rp": lower
        if include_private
        else float(max(0, _coarsen_public_rp(lower))),
        "upper_fence_rp": upper if include_private else float(_coarsen_public_rp(upper)),
        "coarsen_rp_step": 5000,
    }
    if include_private:
        outlier_payload["prices"] = prices.tolist()
        outlier_payload["lower"] = lower
        outlier_payload["upper"] = upper
    elif len(prices) < MIN_PUBLIC_GROUP:
        outlier_payload = {}
    elif 0 < min(outlier_count, len(prices) - outlier_count) < MIN_PUBLIC_GROUP:
        del outlier_payload["outlier_count"]

    payload = {
        "privacy_mode": "authorized_admin" if include_private else "aggregate_public",
        "quality": quality,
        "price_histogram": {
            "counts": price_counts,
            "edges": price_edges,
            "median": median_price if include_private else (
                _coarsen_public_rp(median_price) if price_counts else None
            ),
        },
        "area_histogram": {
            "counts": area_counts,
            "edges": area_edges,
            "median": (
                float(areas.median()) if include_private
                else round(round(float(areas.median()) * 2.0) / 2.0, 1)
            ) if area_counts else None,
        },
        "kecamatan": median_rows("kecamatan"),
        "kategori_penghuni": median_rows("kategori_penghuni"),
        "area_price_bins": area_price_bins,
        "facility_groups": facility_groups,
        "distance_corr": [
            {"label": column.replace("jarak_", "").replace("_m", "").replace("_", " ").title(), "correlation": corr}
            for column, corr in sorted(distance_corr.items(), key=lambda item: item[1])
        ],
        "outlier": outlier_payload,
    }
    if include_private:
        payload["area_scatter"] = [
            {"area": float(row["luas_kamar_m2"]), "price": float(row["harga_bulanan_norm"])}
            for _, row in pair_df.iterrows()
        ]
    return payload


def _read_summary_filters(query):
    """Read and validate the supported /api/summary query parameters."""
    with connection() as conn:
        districts = [
            row[0] for row in conn.execute(
                "SELECT DISTINCT kecamatan FROM dim_lokasi "
                "WHERE kecamatan IS NOT NULL ORDER BY kecamatan"
            ).fetchall()
        ]
        resident_categories = [
            row[0] for row in conn.execute(
                "SELECT DISTINCT a.kategori_penghuni "
                "FROM fact_sewa_kos AS f "
                "JOIN dim_fasilitas_aturan AS a ON f.id_aturan = a.id_aturan "
                "WHERE f.accepted_for_analysis = 1 "
                "AND a.kategori_penghuni IS NOT NULL "
                "ORDER BY a.kategori_penghuni"
            ).fetchall()
        ]
        tenant_statuses = [
            row[0] for row in conn.execute(
                "SELECT DISTINCT a.status_penyewa "
                "FROM fact_sewa_kos AS f "
                "JOIN dim_fasilitas_aturan AS a ON f.id_aturan = a.id_aturan "
                "WHERE f.accepted_for_analysis = 1 "
                "AND a.status_penyewa IS NOT NULL "
                "ORDER BY a.status_penyewa"
            ).fetchall()
        ]
        kos_types = [
            row[0] for row in conn.execute(
                "SELECT DISTINCT jenis_kos FROM dim_spesifikasi_kamar "
                "WHERE jenis_kos IS NOT NULL ORDER BY jenis_kos"
            ).fetchall()
        ]
        payment_periods = [
            row[0] for row in conn.execute(
                "SELECT DISTINCT sewa_tahunan_bulanan FROM dim_kontrak_sewa "
                "WHERE sewa_tahunan_bulanan IS NOT NULL "
                "ORDER BY sewa_tahunan_bulanan"
            ).fetchall()
        ]
        start_years = [
            row[0] for row in conn.execute(
                "SELECT DISTINCT tahun_mulai_sewa FROM dim_kontrak_sewa "
                "WHERE tahun_mulai_sewa IS NOT NULL ORDER BY tahun_mulai_sewa"
            ).fetchall()
        ]

    allowed_filters = {
        "kecamatan": (districts, districts),
        "kategori_penghuni": (
            [str(value).lower() for value in resident_categories],
            resident_categories,
        ),
        "status_penyewa": (
            [str(value).lower() for value in tenant_statuses],
            tenant_statuses,
        ),
        "jenis_kos": (
            [str(value).lower() for value in kos_types],
            kos_types,
        ),
        "sewa_tahunan_bulanan": (
            [str(value).lower() for value in payment_periods],
            payment_periods,
        ),
        "tahun_mulai_sewa": (start_years, start_years),
        "fasilitas": (list(FACILITY_FILTERS), list(FACILITY_FILTERS)),
    }

    filters = {}
    for name, (allowed_values, canonical_values) in allowed_filters.items():
        raw_values = query.get(name)
        if not raw_values:
            continue

        value = str(raw_values[0]).strip()
        if not value or value.upper() == "ALL":
            continue

        lookup = str(value).casefold()
        matched_index = None
        for index, allowed in enumerate(allowed_values):
            if str(allowed).casefold() == lookup:
                matched_index = index
                break

        if matched_index is None:
            choices = ", ".join(str(choice) for choice in canonical_values)
            raise RequestValidationError(
                f"Nilai '{value}' tidak valid untuk parameter '{name}'. "
                f"Pilihan tersedia: {choices}."
            )

        filters[name] = canonical_values[matched_index]

    for name in ("harga_min", "harga_max"):
        raw_values = query.get(name)
        if not raw_values:
            continue

        value = str(raw_values[0]).strip()
        if not value or value.upper() == "ALL":
            continue
        try:
            numeric_value = float(value)
        except ValueError as exc:
            raise RequestValidationError(
                f"Parameter '{name}' harus berupa angka finite dan tidak negatif."
            ) from exc
        if not math.isfinite(numeric_value) or numeric_value < 0:
            raise RequestValidationError(
                f"Parameter '{name}' harus berupa angka finite dan tidak negatif."
            )
        filters[name] = numeric_value

    if (
        filters.get("harga_min") is not None
        and filters.get("harga_max") is not None
        and filters["harga_min"] > filters["harga_max"]
    ):
        raise RequestValidationError(
            "Parameter 'harga_min' tidak boleh lebih besar daripada 'harga_max'."
        )

    return filters


def _public_price_summary(query):
    """Offer one fixed cohort, so anonymous requests cannot subtract filtered results."""
    summary = get_price_summary() if not query else None
    suppressed = summary is None or min(
        summary["total_kos"], summary["valid_price_count"]
    ) < MIN_PUBLIC_GROUP
    prices = summary["price_statistics"] if not suppressed else {}
    return {
        "status": "ok",
        "privacy_mode": "fixed_public_cohort",
        "suppressed": suppressed,
        "total_data": summary["total_data"] if not suppressed else 0,
        "total_kos": summary["total_kos"] if not suppressed else 0,
        "valid_price_count": summary["valid_price_count"] if not suppressed else 0,
        "price_statistics": {
            "mean": rounded_price(prices["mean"], step=25_000) if prices else None,
            "median": rounded_price(prices["median"], step=25_000) if prices else None,
            "minimum": None,
            "maximum": None,
        },
        "message": "Ringkasan ini tidak tersedia dalam mode agregat publik." if suppressed else None,
    }


def _build_holdout_evaluation(manifest, *, include_individual=False):
    """Build verified holdout-only evaluation payload; never falls back to warehouse rows.

    Public callers receive privacy-safe aggregates only (`include_individual=False`).
    Individual pseudonymous holdout rows require explicit admin authorization.
    """
    holdout_rel = str(manifest.get("holdout_artifact") or "models/artifacts/holdout_predictions.csv")
    holdout_path = os.path.abspath(os.path.join(BASE_DIR, holdout_rel))
    models_root = os.path.abspath(MODEL_DIR)
    try:
        if os.path.commonpath([holdout_path, models_root]) != models_root:
            raise ValueError("Lokasi artefak holdout berada di luar folder models/.")
        if not os.path.isfile(holdout_path):
            raise FileNotFoundError(
                f"Artefak prediksi holdout tidak ditemukan: {holdout_rel}"
            )
        if not os.path.isfile(GROUPED_SPLIT_PATH):
            raise FileNotFoundError(
                "File grouped split resmi (data/split_ids_ablation.csv) tidak ditemukan."
            )
        return load_holdout_payload(
            holdout_path,
            GROUPED_SPLIT_PATH,
            manifest,
            include_individual=include_individual,
        ), None
    except Exception as exc:
        LOGGER.warning("Evaluasi holdout Tab 9 tidak tersedia atau gagal verifikasi: %s", exc)
        return None, str(exc)


def get_full_analytics_payload(*, include_private=False, allow_public_rows=None):
    """Mengambil seluruh data dari SQLite Star Schema + prediksi ML untuk Frontend.

    Secara default pada mode publik (`include_private=False` dan
    `ALLOW_PUBLIC_ROW_DATA=False`), baris per unit (`records` dan sample
    `star_schema`) dikosongkan agar tidak dapat ditautkan ke nama kos.
    """
    bundle = load_model_bundle()
    manifest = read_model_manifest()
    all_models = bundle["all_models"]
    metrics = bundle["metrics"]
    evaluation, evaluation_error = _build_holdout_evaluation(
        manifest, include_individual=False
    )
    evaluation_protocol = bundle.get("evaluation_protocol") or manifest.get("evaluation_protocol")
    public_rows_enabled = (
        ALLOW_PUBLIC_ROW_DATA if allow_public_rows is None else bool(allow_public_rows)
    )
    if include_private:
        privacy_mode = "authorized_admin"
        row_access_restricted = False
    elif public_rows_enabled:
        privacy_mode = "public_redacted"
        row_access_restricted = False
    else:
        privacy_mode = "public_aggregate_only"
        row_access_restricted = True

    with connection() as conn:
        df = pd.read_sql_query(
            "SELECT * FROM vw_mart_kos_lengkap WHERE accepted_for_analysis = 1",
            conn,
        )

        tables_info = {}
        for tbl in ["fact_sewa_kos", "dim_lokasi", "dim_spesifikasi_kamar", "dim_fasilitas_aturan", "dim_kontrak_sewa"]:
            cnt = conn.execute(f"SELECT COUNT(*) FROM {tbl}").fetchone()[0]
            sample_df = pd.read_sql_query(f"SELECT * FROM {tbl} LIMIT 25", conn)
            sample_columns = list(sample_df.columns)
            if include_private:
                sample_rows = sample_df.to_dict(orient="records")
            elif public_rows_enabled:
                sample_rows = _sanitize_public_warehouse_rows(
                    sample_df.to_dict(orient="records")
                )
                sample_columns = _sanitize_public_warehouse_columns(sample_columns)
            else:
                sample_rows = []
                sample_columns = _sanitize_public_warehouse_columns(sample_columns)
            tables_info[tbl] = {
                "count": int(cnt),
                "columns": sample_columns,
                "rows": sample_rows,
            }

    df = add_model_features(df)
    df = enrich_price_analysis(df, all_models, reference_algorithm=bundle["best_algorithm"])

    # Feature importance dari Random Forest & Gradient Boosting
    rf_model = all_models["Random Forest Regressor (Tuned)"]
    survey_eda = _build_survey_eda_payload(include_private=include_private)
    storytelling = get_storytelling_insights(df) if include_private else public_storytelling(df)
    if include_private:
        records = df.to_dict(orient="records")
    elif public_rows_enabled:
        records = _sanitize_public_analytics_records(df.to_dict(orient="records"))
    else:
        records = []

    return _json_safe({
        "status": "ok",
        "privacy_mode": privacy_mode,
        "row_access_restricted": row_access_restricted,
        "architecture": "Paket A: Python REST API + SQLite Star Schema DW + HTML5/Tailwind/Chart.js/Leaflet",
        "total_records": int(len(df)),
        "best_algorithm": bundle["best_algorithm"],
        "model_version": bundle["sklearn_version"],
        "metrics": metrics,
        "feature_importance": feature_importance(rf_model),
        "evaluation": evaluation,
        "evaluation_error": evaluation_error,
        "evaluation_protocol": evaluation_protocol,
        "star_schema": tables_info,
        "survey_eda": survey_eda,
        "public_price_groups": public_dashboard_price_groups(df) if row_access_restricted else {},
        "public_crosstabs": public_dashboard_crosstabs(df) if row_access_restricted else {},
        "public_distance_correlations": public_dashboard_distance_correlations(df) if row_access_restricted else [],
        "public_area_finder": public_area_finder_profiles(df) if row_access_restricted else [],
        "public_descriptive_stats": public_descriptive_stats(df) if row_access_restricted else [],
        "storytelling": storytelling,
        "records": records,
    })


def get_issue44_data_payload(*, include_private=False, allow_public_rows=None):
    """Return all accepted rows from the active dataset and verify its ETL provenance."""
    manifest_path = Path(SURVEY_QUALITY_PATH)
    staging_path = Path(SURVEY_STAGING_PATH)
    if not manifest_path.is_file() or not staging_path.is_file() or not os.path.isfile(DB_PATH):
        raise FileNotFoundError("Raw manifest, staging, atau warehouse survei aktif tidak ditemukan.")

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    raw_name = str(manifest.get("raw_path", "")).replace("\\", "/").rsplit("/", 1)[-1]
    if not raw_name:
        raise ValueError("Manifest kualitas tidak mencantumkan sumber CSV mentah.")
    raw_path = Path(BASE_DIR) / "data" / "raw" / raw_name
    if not raw_path.is_file():
        raise FileNotFoundError(f"CSV sumber pada manifest tidak ditemukan: {raw_path}")

    raw = pd.read_csv(raw_path)
    staging = _read_survey_staging_csv(staging_path)
    required_staging_columns = {
        "accepted_for_analysis",
        "nama_kost",
        "kecamatan",
        "desa_kelurahan",
        "harga_bulanan_norm",
        "luas_kamar_m2",
        "kategori_lantai",
        "kategori_penghuni",
        "tipe_kamar_mandi",
        "periode_sewa",
        "exact_duplicate",
        "duplicate_logis",
        "rejection_reason",
    }
    if not required_staging_columns.issubset(staging.columns):
        raise ValueError("Staging survei aktif tidak memiliki kolom validasi yang diperlukan.")

    acceptance = pd.to_numeric(staging["accepted_for_analysis"], errors="coerce")
    if acceptance.isna().any() or not acceptance.isin([0, 1]).all():
        raise ValueError("Staging survei aktif memiliki nilai accepted_for_analysis yang tidak valid.")
    raw_rows = len(raw)
    staging_rows = len(staging)
    accepted_rows = int(acceptance.eq(1).sum())
    rejected_rows = staging_rows - accepted_rows
    if (
        manifest.get("raw_rows") != raw_rows
        or manifest.get("staging_rows") != staging_rows
        or manifest.get("raw_columns") != len(raw.columns)
        or manifest.get("staging_columns") != len(staging.columns)
        or manifest.get("accepted_for_analysis") != accepted_rows
    ):
        raise ValueError("Ukuran raw/staging atau jumlah accepted pada manifest tidak cocok dengan datanya.")
    if manifest.get("exact_duplicates") != 0 or manifest.get("logical_duplicate_rows") != 0:
        raise ValueError("Staging aktif melaporkan duplikasi yang perlu ditinjau sebelum analisis.")
    exact_duplicates = pd.to_numeric(staging["exact_duplicate"], errors="coerce")
    logical_duplicates = pd.to_numeric(staging["duplicate_logis"], errors="coerce")
    if (
        exact_duplicates.isna().any()
        or logical_duplicates.isna().any()
        or not exact_duplicates.isin([0, 1]).all()
        or not logical_duplicates.isin([0, 1]).all()
    ):
        raise ValueError("Staging survei aktif memiliki flag duplikasi yang tidak valid.")
    if exact_duplicates.ne(0).any() or logical_duplicates.ne(0).any():
        raise ValueError("Staging aktif mengandung duplikasi yang tidak sesuai manifest.")

    accepted_staging = staging.loc[acceptance.eq(1)]
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("PRAGMA query_only = ON")
        fact_counts = conn.execute(
            """
            SELECT COUNT(*),
                   SUM(CASE WHEN accepted_for_analysis = 1 THEN 1 ELSE 0 END),
                   SUM(CASE WHEN accepted_for_analysis = 0 THEN 1 ELSE 0 END)
            FROM fact_sewa_kos
            """
        ).fetchone()
        records_df = pd.read_sql_query(
            """
            SELECT *
            FROM vw_mart_kos_lengkap
            WHERE accepted_for_analysis = 1
            ORDER BY id_kost
            """,
            conn,
        )

    fact_rows, fact_accepted, fact_rejected = fact_counts
    if (fact_rows, fact_accepted or 0, fact_rejected or 0) != (accepted_rows, accepted_rows, 0):
        raise ValueError("Warehouse aktif tidak konsisten dengan jumlah accepted pada staging.")
    if len(records_df) != accepted_rows:
        raise ValueError("View warehouse aktif tidak mengembalikan seluruh baris accepted.")
    if records_df["id_kost"].duplicated().any() or records_df["kode_unit_kos"].duplicated().any():
        raise ValueError("Warehouse aktif menggandakan identitas baris atau unit.")

    signature_fields = (
        "nama_kost",
        "kecamatan",
        "desa_kelurahan",
        "harga_bulanan_norm",
        "luas_kamar_m2",
        "kategori_lantai",
        "kategori_penghuni",
        "tipe_kamar_mandi",
        "periode_sewa",
    )
    staging_signatures = accepted_staging[list(signature_fields)].fillna("").astype(str)
    records_signatures = records_df[list(signature_fields)].fillna("").astype(str)
    if sorted(map(tuple, staging_signatures.to_numpy())) != sorted(map(tuple, records_signatures.to_numpy())):
        raise ValueError("Warehouse aktif tidak cocok dengan baris accepted pada staging.")

    public_rows_enabled = (
        ALLOW_PUBLIC_ROW_DATA if allow_public_rows is None else bool(allow_public_rows)
    )
    if include_private:
        privacy_mode = "authorized_admin"
        row_access_restricted = False
        records = records_df.to_dict(orient="records")
    elif public_rows_enabled:
        privacy_mode = "public_redacted"
        row_access_restricted = False
        records = _sanitize_public_issue44_records(records_df.to_dict(orient="records"))
    else:
        privacy_mode = "public_aggregate_only"
        row_access_restricted = True
        records = []

    return {
        "status": "ok",
        "privacy_mode": privacy_mode,
        "row_access_restricted": row_access_restricted,
        "dataset_id": "survey_clean_v1",
        "source_raw_file": raw_name,
        "raw_rows": raw_rows,
        "staging_rows": staging_rows,
        "accepted_rows": accepted_rows,
        "rejected_rows": rejected_rows,
        "records": records,
    }


def _read_numeric(payload, name, default, *, integer=False, binary=False):
    value = payload[name] if name in payload else default
    if value is None or value == "" or isinstance(value, bool):
        raise RequestValidationError(f"Fitur '{name}' harus berupa angka yang valid.")
    try:
        numeric = float(value)
    except (TypeError, ValueError) as exc:
        raise RequestValidationError(f"Fitur '{name}' harus berupa angka yang valid.") from exc
    if not math.isfinite(numeric):
        raise RequestValidationError(f"Fitur '{name}' harus berupa angka finite.")
    if numeric < 0:
        raise RequestValidationError(f"Fitur '{name}' tidak boleh negatif.")
    if binary and numeric not in (0, 1):
        raise RequestValidationError(f"Fitur '{name}' hanya menerima nilai 0 atau 1.")
    if integer and not numeric.is_integer():
        raise RequestValidationError(f"Fitur '{name}' harus berupa bilangan bulat.")
    if name == "jumlah_lantai" and numeric < 1:
        raise RequestValidationError("Fitur 'jumlah_lantai' minimal bernilai 1.")
    if name == "luas_kamar_m2" and numeric == 0:
        raise RequestValidationError("Fitur 'luas_kamar_m2' harus lebih besar dari 0.")
    if name == "actual_monthly_rp" and numeric <= 0:
        raise RequestValidationError("Fitur 'actual_monthly_rp' harus lebih besar dari 0.")
    return int(numeric) if integer or binary else numeric


def predict_single_kos(payload):
    """Predict with each available model using the shared training feature order."""
    bundle = load_model_bundle()
    all_models = bundle["all_models"]
    metrics = bundle["metrics"]

    binary_defaults = {
        "km_dalam": 1, "is_ac": 0, "is_wifi": 1, "ada_tv": 0,
        "ada_meja_belajar": 1, "parkir_mobil": 0, "dapur_pribadi": 0,
        "dapur_bersama": 1, "keamanan_penjaga": 0, "keamanan_cctv": 1,
        "bebas_24jam": 1, "listrik_termasuk": 0, "is_tahunan": 0
    }
    values = {
        "luas_kamar_m2": _read_numeric(payload, "luas_kamar_m2", 12),
        "jumlah_lantai": _read_numeric(payload, "jumlah_lantai", 1, integer=True),
        **{
            name: _read_numeric(payload, name, default, binary=True)
            for name, default in binary_defaults.items()
        },
        "jarak_ke_kampus_kantor_sekolah_terdekat_km": _read_numeric(
            payload, "jarak_ke_kampus_kantor_sekolah_terdekat_km", 0.8
        ),
        "jarak_ke_pasar_km": _read_numeric(payload, "jarak_ke_pasar_km", 1.0),
        "jarak_krusial_km": _read_numeric(payload, "jarak_krusial_km", 1.5),
        "jarak_ke_jalan_raya_m": _read_numeric(payload, "jarak_ke_jalan_raya_m", 100)
    }

    row_df = add_derived_features(pd.DataFrame([values]))
    skor_fas = float(row_df.iloc[0]["skor_kelengkapan_fasilitas"])
    indeks_aks = float(row_df.iloc[0]["indeks_aksesibilitas_lokasi"])
    row_df = build_feature_frame(row_df)

    selected_algo = payload.get("algorithm", bundle["best_algorithm"])
    if not isinstance(selected_algo, str) or selected_algo not in all_models:
        raise RequestValidationError("Algoritma tidak dikenal. Pilih salah satu algoritma yang tersedia.")

    predictions = {}
    for name, model in all_models.items():
        try:
            output = np.asarray(model.predict(row_df)).reshape(-1)
            if output.size != 1 or not np.isfinite(output[0]):
                raise ValueError("Model tidak menghasilkan satu prediksi numerik finite.")
            predictions[name] = int(round(float(output[0])))
        except Exception as exc:
            LOGGER.exception("Prediksi model gagal: %s", name)
            predictions[name] = {"status": "error", "message": str(exc)}

    selected_result = predictions[selected_algo]
    reference_algo = bundle["best_algorithm"]
    reference_result = predictions.get(reference_algo)
    reference_monthly_rp = (
        reference_result
        if isinstance(reference_result, int) and reference_result > 0
        else None
    )

    fair_eval = None
    fair_price_error = None
    if "actual_monthly_rp" in payload and payload["actual_monthly_rp"] not in (None, ""):
        actual_rp = _read_numeric(payload, "actual_monthly_rp", None)
        if reference_monthly_rp is not None:
            fair_eval = classify_fair_price(
                actual_rp,
                reference_monthly_rp,
                reference_model=reference_algo,
            )
        else:
            fair_price_error = (
                f"Model referensi kewajaran standar ({reference_algo}) tidak tersedia."
            )

    if isinstance(selected_result, dict):
        return {
            "status": "partial",
            "selected_algorithm": selected_algo,
            "predicted_monthly_rp": None,
            "predicted_yearly_rp": None,
            "range_min_rp": None,
            "range_max_rp": None,
            "mae_rp": None,
            "skor_kelengkapan_fasilitas": skor_fas,
            "indeks_aksesibilitas_lokasi": indeks_aks,
            "best_algorithm": reference_algo,
            "reference_algorithm": reference_algo,
            "reference_monthly_rp": reference_monthly_rp,
            "all_predictions": predictions,
            "fair_price_evaluation": fair_eval,
            "fair_price_error": fair_price_error,
        }

    mae_val = int(metrics[selected_algo]["MAE"])
    simulation = simulate_facility_upgrades(
        values, all_models[selected_algo], model_name=selected_algo
    )

    return {
        "status": "ok" if all(not isinstance(prediction, dict) for prediction in predictions.values()) else "partial",
        "selected_algorithm": selected_algo,
        "predicted_monthly_rp": selected_result,
        "predicted_yearly_rp": selected_result * 12,
        "range_min_rp": selected_result - mae_val,
        "range_max_rp": selected_result + mae_val,
        "mae_rp": mae_val,
        "skor_kelengkapan_fasilitas": skor_fas,
        "indeks_aksesibilitas_lokasi": indeks_aks,
        "best_algorithm": reference_algo,
        "reference_algorithm": reference_algo,
        "reference_monthly_rp": reference_monthly_rp,
        "all_predictions": predictions,
        "fair_price_evaluation": fair_eval,
        "fair_price_error": fair_price_error,
        "facility_simulation": simulation,
    }


def simulate_kos_facilities(payload):
    """Run counterfactual facility simulation and optional fair-price classification (Issues #22, #28, #33, #39)."""
    bundle = load_model_bundle()
    all_models = bundle["all_models"]
    selected_algo = payload.get("algorithm", bundle["best_algorithm"])
    if not isinstance(selected_algo, str) or selected_algo not in all_models:
        raise RequestValidationError("Algoritma tidak dikenal. Pilih salah satu algoritma yang tersedia.")

    binary_defaults = {
        "km_dalam": 1, "is_ac": 0, "is_wifi": 1, "ada_tv": 0,
        "ada_meja_belajar": 1, "parkir_mobil": 0, "dapur_pribadi": 0,
        "dapur_bersama": 1, "keamanan_penjaga": 0, "keamanan_cctv": 1,
        "bebas_24jam": 1, "listrik_termasuk": 0, "is_tahunan": 0
    }
    values = {
        "luas_kamar_m2": _read_numeric(payload, "luas_kamar_m2", 12),
        "jumlah_lantai": _read_numeric(payload, "jumlah_lantai", 1, integer=True),
        **{
            name: _read_numeric(payload, name, default, binary=True)
            for name, default in binary_defaults.items()
        },
        "jarak_ke_kampus_kantor_sekolah_terdekat_km": _read_numeric(
            payload, "jarak_ke_kampus_kantor_sekolah_terdekat_km", 0.5
        ),
        "jarak_ke_pasar_km": _read_numeric(payload, "jarak_ke_pasar_km", 0.6),
        "jarak_krusial_km": _read_numeric(payload, "jarak_krusial_km", 0.9),
        "jarak_ke_jalan_raya_m": _read_numeric(payload, "jarak_ke_jalan_raya_m", 50)
    }

    upgrades = payload.get("upgrades")
    if upgrades is not None:
        if not isinstance(upgrades, list) or any(u not in SIMULATABLE_FACILITIES for u in upgrades):
            raise RequestValidationError(
                f"Daftar 'upgrades' tidak valid. Pilihan: {', '.join(SIMULATABLE_FACILITIES)}."
            )

    sim_result = simulate_facility_upgrades(
        values,
        all_models[selected_algo],
        candidate_upgrades=upgrades,
        model_name=selected_algo,
    )
    reference_algo = bundle["best_algorithm"]
    if selected_algo == reference_algo:
        reference_monthly_rp = sim_result["baseline_monthly_rp"]
    elif reference_algo in all_models:
        ref_df = build_feature_frame(add_derived_features(pd.DataFrame([values])))
        ref_out = np.asarray(all_models[reference_algo].predict(ref_df)).reshape(-1)
        reference_monthly_rp = (
            int(round(float(ref_out[0])))
            if ref_out.size == 1 and np.isfinite(ref_out[0]) and float(ref_out[0]) > 0
            else None
        )
    else:
        reference_monthly_rp = None

    sim_result["selected_algorithm"] = selected_algo
    sim_result["reference_algorithm"] = reference_algo
    sim_result["reference_monthly_rp"] = reference_monthly_rp

    if "actual_monthly_rp" in payload and payload["actual_monthly_rp"] not in (None, ""):
        actual_rp = _read_numeric(payload, "actual_monthly_rp", None)
        if reference_monthly_rp is not None and reference_monthly_rp > 0:
            sim_result["fair_price_evaluation"] = classify_fair_price(
                actual_rp,
                reference_monthly_rp,
                reference_model=reference_algo,
            )
            sim_result["fair_price_error"] = None
        else:
            sim_result["fair_price_evaluation"] = None
            sim_result["fair_price_error"] = (
                f"Model referensi kewajaran standar ({reference_algo}) tidak tersedia."
            )
    return sim_result


def insert_new_kos_to_dw(payload):
    """Menyimpan unit kos baru langsung ke tabel fact_sewa_kos di SQLite Data Warehouse."""
    ensure_database()
    conn = connect()
    cur = conn.cursor()

    total_now = cur.execute("SELECT COUNT(*) FROM fact_sewa_kos").fetchone()[0]
    new_id = f"TOBA_{total_now + 1:03d}"
    nama_kost = str(payload.get("nama_kost", f"Kost Baru Toba {total_now + 1}")).strip()
    kecamatan = str(payload.get("kecamatan", "Laguboti")).strip()
    desa = str(payload.get("desa_kelurahan", "Sitoluama")).strip()

    # Cari id_lokasi yang cocok di dim_lokasi atau ambil default
    lok_row = cur.execute(
        "SELECT id_lokasi FROM dim_lokasi WHERE kecamatan = ? LIMIT 1", (kecamatan,)
    ).fetchone()
    if lok_row is None:
        lok_row = cur.execute(
            "SELECT id_lokasi FROM dim_lokasi ORDER BY id_lokasi LIMIT 1"
        ).fetchone()
    if lok_row is None:
        raise sqlite3.IntegrityError("Tidak ada dim_lokasi yang dapat dipakai untuk insert.")
    id_lokasi = lok_row[0]

    tipe_km = "dalam" if int(payload.get("km_dalam", 1)) == 1 else "luar"
    ac_str = "ac" if int(payload.get("is_ac", 0)) == 1 else "non-ac"
    spk_row = cur.execute(
        "SELECT id_spesifikasi FROM dim_spesifikasi_kamar WHERE tipe_kamar_mandi = ? AND ac_non_ac = ? LIMIT 1",
        (tipe_km, ac_str)
    ).fetchone()
    if spk_row is None:
        spk_row = cur.execute(
            "SELECT id_spesifikasi FROM dim_spesifikasi_kamar ORDER BY id_spesifikasi LIMIT 1"
        ).fetchone()
    if spk_row is None:
        raise sqlite3.IntegrityError("Tidak ada dim_spesifikasi_kamar yang dapat dipakai untuk insert.")
    id_spesifikasi = spk_row[0]

    wifi_str = "wifi" if int(payload.get("is_wifi", 1)) == 1 else "non-wifi"
    atr_row = cur.execute(
        "SELECT id_aturan FROM dim_fasilitas_aturan WHERE wifi_non_wifi = ? LIMIT 1", (wifi_str,)
    ).fetchone()
    if atr_row is None:
        atr_row = cur.execute(
            "SELECT id_aturan FROM dim_fasilitas_aturan ORDER BY id_aturan LIMIT 1"
        ).fetchone()
    if atr_row is None:
        raise sqlite3.IntegrityError("Tidak ada dim_fasilitas_aturan yang dapat dipakai untuk insert.")
    id_aturan = atr_row[0]

    kontrak_row = cur.execute(
        """
        SELECT id_kontrak
        FROM dim_kontrak_sewa
        WHERE sewa_tahunan = 0
        ORDER BY id_kontrak
        LIMIT 1
        """
    ).fetchone()
    if kontrak_row is None:
        kontrak_row = cur.execute(
            "SELECT id_kontrak FROM dim_kontrak_sewa ORDER BY id_kontrak LIMIT 1"
        ).fetchone()
    if kontrak_row is None:
        raise sqlite3.IntegrityError("Tidak ada dim_kontrak_sewa yang dapat dipakai untuk insert.")
    id_kontrak = kontrak_row[0]
    harga_bulanan = int(payload.get("harga_bulanan_norm", 700000))
    jarak_kampus = float(payload.get("jarak_ke_kampus_kantor_sekolah_terdekat_km", 0.8))
    jarak_pasar = float(payload.get("jarak_ke_pasar_km", 1.0))
    jarak_rs = float(payload.get("jarak_krusial_km", 1.5))
    jarak_jalan = int(payload.get("jarak_ke_jalan_raya_m", 100))

    skor_fas = round(int(payload.get("km_dalam", 1)) * 2.5 + int(payload.get("is_ac", 0)) * 3.5 + int(payload.get("is_wifi", 1)) * 1.5 + 1.5, 1)
    indeks_aks = round((1.0 / (1.0 + jarak_kampus)) * 35 + (1.0 / (1.0 + jarak_pasar)) * 25 + 30.0, 1)

    cur.execute("""
        INSERT INTO fact_sewa_kos (
            id_kost, kode_unit_kos, nama_kost, id_lokasi, id_spesifikasi, id_aturan, id_kontrak,
            harga_sewa, harga_bulanan_norm,
            jarak_ke_kampus_kantor_sekolah_terdekat_km, jarak_ke_pasar_km,
            jarak_krusial_km, jarak_laundry_m, jarak_ibadah_m, jarak_pusat_kota_m, jarak_ke_jalan_raya_m,
            skor_kelengkapan_fasilitas, indeks_aksesibilitas_lokasi,
            latitude, longitude, source_url
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        new_id, f"KOS_NEW_{total_now+1}", f"{nama_kost} ({desa})",
        id_lokasi, id_spesifikasi, id_aturan, id_kontrak,
        harga_bulanan, harga_bulanan,
        jarak_kampus, jarak_pasar, jarak_rs, 250, 400, 1500, jarak_jalan,
        skor_fas, indeks_aks, 2.3855, 99.1482, "Input Web Paket A"
    ))
    conn.commit()
    conn.close()
    return {"status": "ok", "new_id_kost": new_id, "message": f"Unit {new_id} ({nama_kost}) berhasil disimpan ke SQLite Star Schema Data Warehouse."}


def get_capabilities(request):
    """Return coarse-grained capabilities without exposing the admin secret."""
    is_admin = bool(ADMIN_API_KEY) and request.headers.get("X-API-Key") == ADMIN_API_KEY
    return {
        "status": "ok",
        "role": "admin" if is_admin else "user",
        "permissions": {
            "read_analytics": True,
            "predict": True,
            "row_data_access": is_admin,
            "write_warehouse": is_admin,
            "refresh_pipeline": is_admin,
        },
        "admin_configured": bool(ADMIN_API_KEY),
    }


class PaketARequestHandler(BaseHTTPRequestHandler):
    """HTTP Handler ringan yang melayani Frontend HTML5 dan REST API SQLite + ML."""

    def _send_json(self, data, status=200):
        raw = json.dumps(_json_safe(data), ensure_ascii=False, allow_nan=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        origin = self.headers.get("Origin")
        allowed_origins = {f"http://localhost:{PORT}", f"http://127.0.0.1:{PORT}"}
        if origin in allowed_origins:
            self.send_header("Access-Control-Allow-Origin", origin)
        self.send_header("Vary", "Origin, X-API-Key")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(raw)

    def _read_json_body(self):
        length_text = self.headers.get("Content-Length", "0")
        try:
            length = int(length_text)
        except ValueError as exc:
            raise RequestValidationError("Content-Length tidak valid.") from exc
        if length < 0 or length > 1024 * 1024:
            raise RequestValidationError("Ukuran request harus kurang dari 1 MB.")
        if length == 0:
            return {}
        try:
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise RequestValidationError("Body harus berisi JSON UTF-8 yang valid.") from exc
        if not isinstance(payload, dict):
            raise RequestValidationError("Body JSON harus berupa object.")
        return payload

    def _send_api_exception(self, exc):
        if isinstance(exc, RequestValidationError):
            self._send_json({"status": "error", "message": str(exc)}, HTTPStatus.BAD_REQUEST)
        elif isinstance(exc, ModelUnavailableError):
            LOGGER.exception("Model tidak tersedia untuk request %s", self.path)
            self._send_json({"status": "error", "message": str(exc)}, HTTPStatus.SERVICE_UNAVAILABLE)
        else:
            LOGGER.exception("API gagal memproses request %s", self.path)
            self._send_json(
                {"status": "error", "message": "Terjadi kesalahan internal. Periksa log server untuk traceback."},
                HTTPStatus.INTERNAL_SERVER_ERROR
            )

    def _send_static_file(self, file_path, content_type):
        resolved_path = os.path.realpath(file_path)
        allowed_roots = (
            os.path.realpath(os.path.join(BASE_DIR, "frontend")),
            os.path.realpath(os.path.join(BASE_DIR, "reports", "figures", "issue-30")),
        )
        try:
            if not any(
                os.path.commonpath((root, resolved_path)) == root
                for root in allowed_roots
            ):
                self._send_json({"error": "File tidak ditemukan"}, HTTPStatus.NOT_FOUND)
                return
        except ValueError:
            self._send_json({"error": "File tidak ditemukan"}, HTTPStatus.NOT_FOUND)
            return

        try:
            with open(resolved_path, "rb") as f:
                content = f.read()
        except (FileNotFoundError, IsADirectoryError):
            self._send_json({"error": "File statis tidak ditemukan"}, HTTPStatus.NOT_FOUND)
            return
        except OSError as exc:
            LOGGER.exception("Gagal menyajikan file statis")
            self._send_json({"status": "error", "message": str(exc)}, HTTPStatus.INTERNAL_SERVER_ERROR)
            return

        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(content)

    def _send_distance_report(self):
        source = Path(BASE_DIR) / DISTANCE_REPORT_URL.lstrip("/")
        try:
            report = json.loads(source.read_text(encoding="utf-8"))
            if not _is_admin_request(self.headers):
                report = public_distance_report(report)
            self._send_json(report)
        except FileNotFoundError:
            self._send_json({"error": "Ringkasan jarak tidak tersedia."}, HTTPStatus.NOT_FOUND)
        except Exception as exc:
            self._send_api_exception(exc)

    def _static_files(self):
        return {
            "/": (FRONTEND_HTML_PATH, "text/html; charset=utf-8"),
            "/index.html": (FRONTEND_HTML_PATH, "text/html; charset=utf-8"),
            "/frontend/css/app.css": (
                os.path.join(BASE_DIR, "frontend", "css", "app.css"),
                "text/css; charset=utf-8",
            ),
            "/frontend/js/services/api.js": (
                os.path.join(BASE_DIR, "frontend", "js", "services", "api.js"),
                "text/javascript; charset=utf-8",
            ),
            "/frontend/js/model_evaluation_helpers.js": (
                os.path.join(BASE_DIR, "frontend", "js", "model_evaluation_helpers.js"),
                "text/javascript; charset=utf-8",
            ),
            "/frontend/js/fair_price_helpers.js": (
                os.path.join(BASE_DIR, "frontend", "js", "fair_price_helpers.js"),
                "text/javascript; charset=utf-8",
            ),
            "/frontend/js/app.js": (
                os.path.join(BASE_DIR, "frontend", "js", "app.js"),
                "text/javascript; charset=utf-8",
            ),
            "/frontend/data/toba-kecamatan.geojson": (
                os.path.join(BASE_DIR, "frontend", "data", "toba-kecamatan.geojson"),
                "application/geo+json; charset=utf-8",
            ),
        }

    def do_OPTIONS(self):
        self.send_response(200)
        origin = self.headers.get("Origin")
        allowed_origins = {f"http://localhost:{PORT}", f"http://127.0.0.1:{PORT}"}
        if origin in allowed_origins:
            self.send_header("Access-Control-Allow-Origin", origin)
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Max-Age", "600")
        self.send_header("Vary", "Origin")
        self.end_headers()

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path == DISTANCE_REPORT_URL:
            self._send_distance_report()
            return

        static_file = self._static_files().get(path)
        if static_file:
            file_path, content_type = static_file
            self._send_static_file(file_path, content_type)
            return

        if path == "/api/health":
            database_status = "connected"
            model_status = "loaded"
            result = {"status": "ok", "database": database_status, "model": model_status}
            try:
                result["database_records"] = _validate_database()
            except Exception as exc:
                LOGGER.exception("Health check gagal memeriksa SQLite Data Warehouse")
                result["database"] = "error"
                result["database_error"] = str(exc)
            try:
                bundle = load_model_bundle()
                result["model_version"] = bundle["sklearn_version"]
                result["best_algorithm"] = bundle["best_algorithm"]
            except Exception as exc:
                LOGGER.exception("Health check gagal memuat model")
                result["model"] = "error"
                result["model_error"] = str(exc)
            if result["database"] != "connected" or result["model"] != "loaded":
                result["status"] = "degraded"
            status_code = (
                HTTPStatus.SERVICE_UNAVAILABLE
                if result["status"] == "degraded"
                else HTTPStatus.OK
            )
            self._send_json(result, status_code)
            return

        if path == "/api/capabilities":
            self._send_json(get_capabilities(self))
            return

        if path == "/api/data":
            try:
                self._send_json(
                    get_full_analytics_payload(
                        include_private=_is_admin_request(self.headers),
                        allow_public_rows=False,
                    )
                )
            except Exception as exc:
                self._send_api_exception(exc)
            return

        if path == "/api/listings":
            self._send_json(read_public_listings(PUBLIC_LISTINGS_PATH))
            return

        if path == "/api/listings/summary":
            try:
                query = parse_qs(parsed.query, keep_blank_values=True)
                self._send_json(summarize_public_listings(PUBLIC_LISTINGS_PATH, query))
            except ValueError as exc:
                self._send_json({"status": "error", "message": str(exc)}, HTTPStatus.BAD_REQUEST)
            return

        if path == "/api/issue44/data":
            try:
                self._send_json(
                    get_issue44_data_payload(
                        include_private=_is_admin_request(self.headers),
                        allow_public_rows=False,
                    )
                )
            except Exception as exc:
                self._send_api_exception(exc)
            return

        if path == "/api/summary":
            try:
                if _is_admin_request(self.headers):
                    filters = _read_summary_filters(parse_qs(parsed.query, keep_blank_values=True))
                    self._send_json(get_price_summary(filters))
                else:
                    self._send_json(_public_price_summary(parsed.query))
            except Exception as exc:
                self._send_api_exception(exc)
            return

        if path == "/api/storytelling":
            try:
                include_private = _is_admin_request(self.headers)
                query = "SELECT * FROM vw_mart_kos_lengkap"
                if not include_private:
                    query += " WHERE accepted_for_analysis = 1"
                with connection() as conn:
                    df_s = pd.read_sql_query(query, conn)
                try:
                    bundle = load_model_bundle()
                    df_s = add_model_features(df_s)
                    df_s = enrich_price_analysis(
                        df_s,
                        bundle["all_models"],
                        reference_algorithm=bundle["best_algorithm"],
                    )
                except Exception:
                    pass
                if include_private:
                    self._send_json(get_storytelling_insights(df_s))
                else:
                    self._send_json(public_storytelling(df_s))
            except Exception as exc:
                self._send_api_exception(exc)
            return

        if path == "/api/evaluation/holdout":
            if not ADMIN_API_KEY:
                self._send_json(
                    {
                        "status": "error",
                        "message": "Evaluasi holdout individual dibatasi izin data: set TOBAKOST_ADMIN_API_KEY.",
                    },
                    HTTPStatus.SERVICE_UNAVAILABLE,
                )
                return
            if self.headers.get("X-API-Key") != ADMIN_API_KEY:
                self._send_json(
                    {
                        "status": "error",
                        "message": "API key admin diperlukan untuk mengakses evaluasi holdout individual.",
                    },
                    HTTPStatus.UNAUTHORIZED,
                )
                return
            try:
                manifest = read_model_manifest()
                evaluation, evaluation_error = _build_holdout_evaluation(
                    manifest, include_individual=True
                )
                if evaluation is None:
                    self._send_json(
                        {
                            "status": "error",
                            "message": evaluation_error
                            or "Artefak evaluasi holdout tidak tersedia.",
                        },
                        HTTPStatus.SERVICE_UNAVAILABLE,
                    )
                    return
                self._send_json({"status": "ok", "evaluation": evaluation})
            except Exception as exc:
                self._send_api_exception(exc)
            return

        if path == "/api/warehouse":
            qs = parse_qs(parsed.query)
            table_name = qs.get("table", ["fact_sewa_kos"])[0]
            try:
                table_name = ensure_readable_object(table_name)
            except ValueError as exc:
                self._send_json({"status": "error", "message": str(exc)}, HTTPStatus.BAD_REQUEST)
                return
            try:
                is_admin = _is_admin_request(self.headers)
                with connection() as conn:
                    df_t = pd.read_sql_query(f"SELECT * FROM {table_name} LIMIT 100", conn)
                    total_c = conn.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]
                rows = df_t.to_dict(orient="records")
                columns = list(df_t.columns)
                if is_admin:
                    privacy_mode = "authorized_admin"
                    row_access_restricted = False
                else:
                    privacy_mode = "public_schema_only"
                    row_access_restricted = True
                    rows = []
                    columns = _sanitize_public_warehouse_columns(columns)
                self._send_json({
                    "status": "ok",
                    "privacy_mode": privacy_mode,
                    "row_access_restricted": row_access_restricted,
                    "table": table_name,
                    "total_rows": int(total_c),
                    "columns": columns,
                    "rows": rows,
                })
            except Exception as exc:
                self._send_api_exception(exc)
            return

        self._send_json({"error": "Endpoint atau file tidak ditemukan"}, HTTPStatus.NOT_FOUND)

    def do_HEAD(self):
        path = urlparse(self.path).path
        if path == DISTANCE_REPORT_URL:
            self._send_distance_report()
            return
        static_file = self._static_files().get(path)
        if static_file:
            file_path, content_type = static_file
            self._send_static_file(file_path, content_type)
            return
        self._send_json({"error": "Endpoint atau file tidak ditemukan"}, HTTPStatus.NOT_FOUND)

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path not in {"/api/predict", "/api/simulate", "/api/kos", "/api/run-etl"}:
            self._send_json({"status": "error", "message": "Endpoint tidak ditemukan"}, HTTPStatus.NOT_FOUND)
            return
        try:
            body = self._read_json_body()
        except RequestValidationError as exc:
            self._send_api_exception(exc)
            return

        if parsed.path in {"/api/kos", "/api/run-etl"}:
            if not ADMIN_API_KEY:
                self._send_json(
                    {"status": "error", "message": "Operasi admin dinonaktifkan: set TOBAKOST_ADMIN_API_KEY."},
                    HTTPStatus.SERVICE_UNAVAILABLE,
                )
                return
            if self.headers.get("X-API-Key") != ADMIN_API_KEY:
                self._send_json(
                    {"status": "error", "message": "API key admin diperlukan untuk operasi tulis."},
                    HTTPStatus.UNAUTHORIZED,
                )
                return

        if parsed.path == "/api/predict":
            try:
                self._send_json(predict_single_kos(body))
            except Exception as exc:
                self._send_api_exception(exc)
            return

        if parsed.path == "/api/simulate":
            try:
                self._send_json(simulate_kos_facilities(body))
            except Exception as exc:
                self._send_api_exception(exc)
            return

        if parsed.path == "/api/kos":
            try:
                self._send_json(insert_new_kos_to_dw(body))
            except Exception as exc:
                self._send_api_exception(exc)
            return

        if parsed.path == "/api/run-etl":
            try:
                subprocess.run([sys.executable, ETL_SCRIPT_PATH, "--full"], check=True, cwd=BASE_DIR)
                subprocess.run([sys.executable, TRAIN_SCRIPT_PATH], check=True, cwd=BASE_DIR)
                global MODEL_BUNDLE
                MODEL_BUNDLE = None
                bundle = load_model_bundle()
                records_count = _validate_database()
                self._send_json({
                    "status": "ok",
                    "warehouse_records": records_count,
                    "best_algorithm": bundle["best_algorithm"],
                    "quality_report_updated": os.path.exists(SURVEY_QUALITY_PATH),
                    "message": (
                        "Pipeline Normalisasi Survei, ETL Star Schema, & Pelatihan 4 Model Regresi "
                        f"berhasil dijalankan ulang ({records_count} baris accepted)."
                    ),
                })
            except Exception as exc:
                self._send_api_exception(exc)
            return


def run_server(port=PORT):
    ensure_database()
    url = f"http://localhost:{port}"
    print("=" * 72)
    print(" TOBAKOST ANALYTICS & ML — ARSITEKTUR PAKET A SIAP!")
    print(f" Database Star Schema : {DB_PATH}")
    print(f" Model Regresi ML     : {MODEL_PKL_PATH}")
    print(f" Frontend HTML5/JS    : {FRONTEND_HTML_PATH}")
    print(f" Buka di Browser      : {url}")
    print("=" * 72)
    try:
        webbrowser.open(url)
    except Exception:
        LOGGER.warning("Browser tidak dapat dibuka otomatis; kunjungi %s", url, exc_info=True)
    server = HTTPServer((HOST, port), PaketARequestHandler)
    try:
        print(f" Health Check         : {url}/api/health")
        print(" Model akan divalidasi saat health check atau saat digunakan.")
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer dihentikan.")
        server.server_close()


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s"
    )
    run_server()
