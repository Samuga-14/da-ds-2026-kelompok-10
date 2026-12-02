"""Analytics transformations shared by dashboard endpoints."""

import math
import statistics

import numpy as np

from models.features import FEATURE_COLS
from services.database import connection


FAIR_PRICE_THRESHOLD_PCT = 6.0

SIMULATABLE_FACILITIES = {
    "is_ac": "Pendingin Ruangan (AC)",
    "km_dalam": "Kamar Mandi Dalam",
    "is_wifi": "Internet Wi-Fi",
    "ada_tv": "Televisi (TV)",
    "ada_meja_belajar": "Meja & Kursi Belajar",
    "parkir_mobil": "Lahan Parkir Mobil & Motor",
    "dapur_pribadi": "Dapur Pribadi",
    "dapur_bersama": "Dapur Bersama",
    "keamanan_penjaga": "Keamanan Penjaga / Satpam",
    "keamanan_cctv": "Keamanan CCTV",
    "bebas_24jam": "Akses Bebas 24 Jam",
    "listrik_termasuk": "Listrik Termasuk Sewa",
}


def _contains(column, value):
    return f"INSTR(LOWER(COALESCE({column}, '')), ?) > 0", (value,)


def _equals(column, value):
    return f"LOWER(TRIM(COALESCE({column}, ''))) = ?", (value.strip().lower(),)


def _one_of(column, *values):
    placeholders = ", ".join("?" for _ in values)
    return (
        f"LOWER(TRIM(COALESCE({column}, ''))) IN ({placeholders})",
        tuple(value.strip().lower() for value in values),
    )


def _has_token(column, *values):
    normalized = f"LOWER(TRIM(COALESCE({column}, '')))"
    for _ in range(4):
        normalized = f"REPLACE(REPLACE({normalized}, ', ', ','), ' ,', ',')"
    conditions = [
        f"INSTR(',' || {normalized} || ',', ',' || ? || ',') > 0"
        for _ in values
    ]
    return (
        "(" + " OR ".join(conditions) + ")",
        tuple(value.strip().lower() for value in values),
    )


def _flag(column):
    return f"COALESCE({column}, 0) = 1", ()


def _any(*conditions):
    sql = " OR ".join(f"({condition[0]})" for condition in conditions)
    params = tuple(value for _, values in conditions for value in values)
    return f"({sql})", params


FACILITY_FILTERS = {
    "dipan": _any(
        _flag("s.ada_dipan"),
        _has_token("s.fasilitas_kamar_detail", "dipan", "rangka tempat tidur / dipan"),
    ),
    "kasur": _any(_flag("s.ada_kasur"), _has_token("s.fasilitas_kamar_detail", "kasur")),
    "lemari": _any(_flag("s.ada_lemari"), _has_token("s.fasilitas_kamar_detail", "lemari")),
    "meja_belajar": _any(
        _flag("s.ada_meja_belajar"),
        _has_token("s.fasilitas_kamar_detail", "meja & kursi", "meja saja", "meja"),
    ),
    "tv": _any(
        _flag("s.ada_tv"),
        _has_token("s.fasilitas_kamar_detail", "televisi", "televisi (tv)"),
    ),
    "cermin": _any(_flag("s.ada_cermin"), _has_token("s.fasilitas_kamar_detail", "cermin")),
    "kulkas_mini": _any(
        _flag("s.ada_kulkas_pribadi"),
        _has_token(
            "s.fasilitas_kamar_detail",
            "kulkas mini/pribadi",
            "kulkas mini",
            "kulkas pribadi",
        ),
    ),
    "ventilasi": _has_token("s.fasilitas_kamar_detail", "ventilasi", "ventilasi jendela"),
    "gorden": _has_token("s.fasilitas_kamar_detail", "gorden"),
    "rak_sepatu": _has_token("s.fasilitas_kamar_detail", "rak sepatu"),
    "gantungan_baju": _has_token("s.fasilitas_kamar_detail", "gantungan baju"),
    "kamar_kosong": _any(
        _has_token("s.fasilitas_kamar_detail", "kamar kosong"),
        _equals("s.fasilitas", "Kamar Kosong (Tanpa Furnitur)"),
    ),
    "ac": _equals("s.ac_non_ac", "ac"),
    "non_ac": _equals("s.ac_non_ac", "non-ac"),
    "km_dalam": _equals("s.tipe_kamar_mandi", "dalam"),
    "km_luar": _equals("s.tipe_kamar_mandi", "luar"),
    "kloset_duduk": _any(
        _flag("s.kloset_duduk"),
        _has_token(
            "s.kelengkapan_kamar_mandi",
            "menggunakan kloset duduk",
            "toilet duduk",
            "kloset duduk",
        ),
    ),
    "kloset_jongkok": _any(
        _flag("s.kloset_jongkok"),
        _has_token(
            "s.kelengkapan_kamar_mandi",
            "menggunakan kloset jongkok",
            "toilet jongkok",
            "kloset jongkok",
        ),
    ),
    "shower": _any(
        _flag("s.ada_shower"),
        _has_token("s.kelengkapan_kamar_mandi", "shower"),
    ),
    "water_heater": _any(
        _flag("s.ada_water_heater"),
        _has_token("s.kelengkapan_kamar_mandi", "water heater"),
    ),
    "bak_mandi": _has_token("s.kelengkapan_kamar_mandi", "bak mandi"),
    "air_pdam": _equals("a.sumber_air_utama", "Air PDAM"),
    "air_sumur_bor": _equals("a.sumber_air_utama", "Air Sumur Bor"),
    "air_sumur_gali": _equals("a.sumber_air_utama", "Air Sumur Gali"),
    "air_gunung": _equals("a.sumber_air_utama", "Air Gunung"),
    "wifi": _equals("a.wifi_non_wifi", "wifi"),
    "non_wifi": _equals("a.wifi_non_wifi", "non-wifi"),
    "dapur_pribadi": _any(
        _equals("a.dapur", "pribadi"),
        _equals("a.fasilitas_dapur_kulkas", "Dapur Pribadi dan kulkas pribadi dikamar"),
    ),
    "dapur_bersama_kulkas": _equals("a.fasilitas_dapur_kulkas", "Dapur Bersama dengan Kulkas"),
    "dapur_bersama_tanpa_kulkas": _equals("a.fasilitas_dapur_kulkas", "Dapur Bersama tanpa Kulkas"),
    "kulkas_bersama": _equals("a.fasilitas_dapur_kulkas", "Hanya Kulkas Bersama"),
    "tanpa_dapur": _any(
        _equals("a.dapur", "tidak ada"),
        _equals("a.fasilitas_dapur_kulkas", "Tidak Ada Fasilitas Dapur dan Kulkas"),
    ),
    "laundry_kos": _equals(
        "a.fasilitas_cuci_jemur",
        "Tersedia Layanan Laundry Kos (Gratis/Berbayar)",
    ),
    "mesin_cuci_jemur": _equals(
        "a.fasilitas_cuci_jemur",
        "Tersedia Mesin Cuci Bersama dan Area Jemuran",
    ),
    "mesin_cuci_saja": _equals("a.fasilitas_cuci_jemur", "Hanya Mesin Cuci Bersama"),
    "jemuran_saja": _equals(
        "a.fasilitas_cuci_jemur",
        "Hanya area penjemuran tanpa mesin cuci",
    ),
    "tanpa_cuci_jemur": _equals(
        "a.fasilitas_cuci_jemur",
        "Tidak Ada Area Jemuran & Mesin Cuci",
    ),
    "penjaga_cctv": _equals("a.keamanan_kos", "Penjaga & CCTV"),
    "penjaga_satpam": _equals("a.keamanan_kos", "Penjaga/Satpam"),
    "cctv": _one_of("a.keamanan_kos", "CCTV", "CCTV Saja"),
    "cctv_saja": _any(
        _equals("a.keamanan_kos", "CCTV"),
        _equals("a.keamanan_kos", "CCTV Saja"),
    ),
    "tanpa_keamanan": _equals("a.keamanan_kos", "Tidak Ada"),
    "parkir_mobil_motor": _equals("a.lahan_parkir", "Mobil & Motor"),
    "parkir_motor": _any(
        _equals("a.lahan_parkir", "Motor"),
        _equals("a.lahan_parkir", "Motor Saja"),
    ),
    "tanpa_parkir": _equals("a.lahan_parkir", "Tidak Ada"),
    "bebas_24jam": _equals("a.aturan_jam_malam_masuk", "Bebas 24 Jam"),
    "jam_malam": _equals("a.aturan_jam_malam_masuk", "Ada Batas Jam Malam"),
    "listrik_termasuk": _equals("a.skema_biaya_listrik", "termasuk sewa"),
    "listrik_token": _equals("a.skema_biaya_listrik", "token sendiri"),
}


def get_price_summary(filters=None):
    """Return filtered warehouse counts and statistics for valid monthly-normalized prices."""
    if filters is None:
        filters = {}
    if not isinstance(filters, dict):
        raise TypeError("filters harus berupa dictionary.")

    def selected_value(name):
        value = filters.get(name)
        if value is None:
            return None
        value = str(value).strip()
        if not value or value.upper() == "ALL":
            return None
        return value

    query = """
        SELECT f.kode_unit_kos, f.harga_bulanan_norm
        FROM fact_sewa_kos AS f
        JOIN dim_lokasi AS l ON f.id_lokasi = l.id_lokasi
        JOIN dim_spesifikasi_kamar AS s ON f.id_spesifikasi = s.id_spesifikasi
        JOIN dim_fasilitas_aturan AS a ON f.id_aturan = a.id_aturan
        JOIN dim_kontrak_sewa AS k ON f.id_kontrak = k.id_kontrak
        WHERE 1 = 1
    """
    params = []

    kecamatan = selected_value("kecamatan")
    if kecamatan is not None:
        query += " AND l.kecamatan = ?"
        params.append(kecamatan)

    kategori_penghuni = selected_value("kategori_penghuni")
    if kategori_penghuni is not None:
        query += " AND LOWER(a.kategori_penghuni) = LOWER(?)"
        params.append(kategori_penghuni)

    jenis_kos = selected_value("jenis_kos")
    if jenis_kos is not None:
        query += " AND LOWER(s.jenis_kos) = LOWER(?)"
        params.append(jenis_kos)

    sewa_tahunan_bulanan = selected_value("sewa_tahunan_bulanan")
    if sewa_tahunan_bulanan is not None:
        query += " AND LOWER(k.sewa_tahunan_bulanan) = LOWER(?)"
        params.append(sewa_tahunan_bulanan)

    tahun_mulai_sewa = selected_value("tahun_mulai_sewa")
    if tahun_mulai_sewa is not None:
        query += " AND k.tahun_mulai_sewa = ?"
        params.append(tahun_mulai_sewa)

    harga_min = selected_value("harga_min")
    if harga_min is not None:
        query += " AND f.harga_bulanan_norm >= ?"
        params.append(float(harga_min))

    harga_max = selected_value("harga_max")
    if harga_max is not None:
        query += " AND f.harga_bulanan_norm <= ?"
        params.append(float(harga_max))

    fasilitas = selected_value("fasilitas")
    if fasilitas is not None:
        facility_key = fasilitas.casefold()
        if facility_key not in FACILITY_FILTERS:
            raise ValueError(f"Fasilitas tidak dikenal: {fasilitas}.")
        condition, values = FACILITY_FILTERS[facility_key]
        query += f" AND {condition}"
        params.extend(values)

    with connection() as conn:
        rows = conn.execute(query, params).fetchall()

    total_data = len(rows)
    total_kos = len({kode_unit for kode_unit, _ in rows if kode_unit is not None})

    valid_prices = []
    for _, value in rows:
        if not isinstance(value, (int, float)):
            continue
        try:
            price = float(value)
        except OverflowError:
            continue
        if math.isfinite(price) and price > 0:
            valid_prices.append(price)

    statistics_payload = {
        "mean": statistics.mean(valid_prices) if valid_prices else None,
        "median": statistics.median(valid_prices) if valid_prices else None,
        "minimum": min(valid_prices) if valid_prices else None,
        "maximum": max(valid_prices) if valid_prices else None,
    }
    message = None
    active_filters = any(
        selected_value(name) is not None
        for name in (
            "kecamatan",
            "kategori_penghuni",
            "jenis_kos",
            "sewa_tahunan_bulanan",
            "tahun_mulai_sewa",
            "harga_min",
            "harga_max",
            "fasilitas",
        )
    )
    if total_data == 0 and active_filters:
        message = "Tidak ada data yang cocok dengan filter."
    elif total_data == 0:
        message = "Data kos belum tersedia di warehouse."
    elif not valid_prices:
        message = "Tidak ada harga bulanan valid untuk dihitung."

    return {
        "status": "ok",
        "total_data": total_data,
        "total_kos": total_kos,
        "valid_price_count": len(valid_prices),
        "price_statistics": statistics_payload,
        "message": message,
    }


def enrich_price_analysis(df, models):
    """Add model predictions and pricing diagnostics to an analytics frame."""
    df = df.copy()
    df["pred_rf"] = np.round(
        models["Random Forest Regressor (Tuned)"].predict(df[FEATURE_COLS])
    ).astype(int)
    df["pred_ridge"] = np.round(
        models["Ridge Regression (L2 Tuned)"].predict(df[FEATURE_COLS])
    ).astype(int)
    df["pred_gb"] = np.round(
        models["Gradient Boosting / XGBoost (Tuned)"].predict(df[FEATURE_COLS])
    ).astype(int)
    df["pred_ols"] = np.round(
        models["Linear Regression (Baseline)"].predict(df[FEATURE_COLS])
    ).astype(int)
    df["selisih_rp"] = df["harga_bulanan_norm"] - df["pred_rf"]
    df["selisih_persen"] = ((df["selisih_rp"] / df["pred_rf"]) * 100.0).round(2)
    df["abs_error"] = df["selisih_rp"].abs()
    df["status_kewajaran"] = np.where(
        df["selisih_persen"] < -6.0,
        "Underpriced (Sangat Hemat)",
        np.where(
            df["selisih_persen"] > 6.0,
            "Overpriced (Kemahalan)",
            "Fair Price (Harga Wajar)",
        ),
    )
    return df


def feature_importance(model):
    """Return a stable, display-ready feature importance payload."""
    pairs = sorted(
        zip(FEATURE_COLS, model.feature_importances_),
        key=lambda item: item[1],
        reverse=True,
    )
    return [
        {"feature": name, "importance_pct": round(float(value) * 100.0, 2)}
        for name, value in pairs[:12]
    ]
