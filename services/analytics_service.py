"""Analytics transformations, fair-price classification, facility simulation, and storytelling shared by dashboard endpoints."""

import math
import statistics

import numpy as np
import pandas as pd

from models.features import FEATURE_COLS, add_derived_features, build_feature_frame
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
        WHERE f.accepted_for_analysis = 1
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

    status_penyewa = selected_value("status_penyewa")
    if status_penyewa is not None:
        query += " AND LOWER(a.status_penyewa) = LOWER(?)"
        params.append(status_penyewa)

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
            "status_penyewa",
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


def classify_fair_price(
    actual_price: float,
    predicted_price: float,
    threshold_pct: float = FAIR_PRICE_THRESHOLD_PCT,
    *,
    reference_model: str | None = None,
) -> dict:
    """Classify fair price using the canonical Policy #22 rule (±6.00% inclusive).

    Both actual and reference prices are normalized to positive whole monthly Rupiah,
    percentage difference `(actual - reference) / reference * 100` is rounded to two
    decimals before classification, and category/color/reason are returned from this
    single server implementation.
    """
    if isinstance(actual_price, bool) or isinstance(predicted_price, bool):
        raise ValueError("Harga aktual dan harga referensi harus berupa angka valid.")
    try:
        actual = float(actual_price)
        predicted = float(predicted_price)
    except (TypeError, ValueError) as exc:
        raise ValueError("Harga aktual dan harga referensi harus berupa angka valid.") from exc

    if not math.isfinite(actual) or actual <= 0:
        raise ValueError("Harga aktual harus berupa angka positif yang finite.")
    if not math.isfinite(predicted) or predicted <= 0:
        raise ValueError("Harga referensi model harus berupa angka positif yang finite.")

    actual_rp = int(round(actual))
    predicted_rp = int(round(predicted))
    if actual_rp <= 0 or predicted_rp <= 0:
        raise ValueError("Harga aktual dan harga referensi bulanan harus lebih besar dari Rp0.")

    diff_rp = actual_rp - predicted_rp
    diff_pct = round((diff_rp / predicted_rp) * 100.0, 2)
    ref_label = f" ({reference_model})" if reference_model else ""

    if diff_pct < -threshold_pct:
        status = "Underpriced (Sangat Hemat)"
        category = "murah"
        color = "emerald"
        reason = (
            f"Harga aktual (Rp{actual_rp:,.0f}) lebih rendah {abs(diff_pct):.2f}% "
            f"(Rp{abs(diff_rp):,.0f}) dibanding estimasi referensi model{ref_label} "
            f"(Rp{predicted_rp:,.0f}) di luar batas toleransi -{threshold_pct:.2f}%."
        )
    elif diff_pct > threshold_pct:
        status = "Overpriced (Kemahalan)"
        category = "mahal"
        color = "rose"
        reason = (
            f"Harga aktual (Rp{actual_rp:,.0f}) lebih tinggi {diff_pct:.2f}% "
            f"(+Rp{diff_rp:,.0f}) dibanding estimasi referensi model{ref_label} "
            f"(Rp{predicted_rp:,.0f}) di luar batas toleransi +{threshold_pct:.2f}%. "
            "Pertimbangkan negosiasi atau periksa fasilitas tambahan non-standar."
        )
    else:
        status = "Fair Price (Harga Wajar)"
        category = "wajar"
        color = "blue"
        reason = (
            f"Harga aktual (Rp{actual_rp:,.0f}) berada dalam rentang toleransi wajar "
            f"(±{threshold_pct:.2f}% inklusif, selisih {diff_pct:+.2f}%) terhadap estimasi "
            f"referensi model{ref_label} (Rp{predicted_rp:,.0f})."
        )

    return {
        "actual_monthly_rp": actual_rp,
        "predicted_monthly_rp": predicted_rp,
        "reference_monthly_rp": predicted_rp,
        "reference_model": reference_model,
        "selisih_rp": diff_rp,
        "selisih_persen": diff_pct,
        "threshold_persen": float(threshold_pct),
        "kategori_harga": category,
        "status_kewajaran": status,
        "warna_indikator": color,
        "alasan_rekomendasi": reason,
    }


def enrich_price_analysis(
    df,
    models,
    threshold_pct: float = FAIR_PRICE_THRESHOLD_PCT,
    *,
    reference_algorithm: str | None = None,
):
    """Add model predictions and canonical Policy #22 fair-price classification to an analytics frame."""
    df = df.copy()
    df["pred_rf"] = np.round(
        models["Random Forest Regressor (Tuned)"].predict(df[FEATURE_COLS])
    ).astype(int)
    df["pred_ridge"] = np.round(
        models["Ridge Regression (L2 Tuned)"].predict(df[FEATURE_COLS])
    ).astype(int)
    df["pred_gb"] = np.round(
        models["Gradient Boosting (Tuned)"].predict(df[FEATURE_COLS])
    ).astype(int)
    df["pred_ols"] = np.round(
        models["Linear Regression (Baseline)"].predict(df[FEATURE_COLS])
    ).astype(int)

    ref_algo = reference_algorithm or (
        "Gradient Boosting (Tuned)" if "Gradient Boosting (Tuned)" in models else next(iter(models))
    )
    if ref_algo not in models:
        raise ValueError(f"Model referensi kewajaran tidak tersedia: {ref_algo}")

    ref_preds = np.round(models[ref_algo].predict(df[FEATURE_COLS])).astype(int)
    df["pred_reference"] = ref_preds
    df["reference_model"] = ref_algo

    selisih_rp_list = []
    selisih_persen_list = []
    abs_error_list = []
    kategori_list = []
    status_list = []
    warna_list = []
    alasan_list = []

    for actual_val, pred_val in zip(df["harga_bulanan_norm"].to_numpy(), ref_preds):
        try:
            ev = classify_fair_price(
                actual_val,
                pred_val,
                threshold_pct=threshold_pct,
                reference_model=ref_algo,
            )
            selisih_rp_list.append(ev["selisih_rp"])
            selisih_persen_list.append(ev["selisih_persen"])
            abs_error_list.append(abs(ev["selisih_rp"]))
            kategori_list.append(ev["kategori_harga"])
            status_list.append(ev["status_kewajaran"])
            warna_list.append(ev["warna_indikator"])
            alasan_list.append(ev["alasan_rekomendasi"])
        except ValueError:
            selisih_rp_list.append(None)
            selisih_persen_list.append(None)
            abs_error_list.append(None)
            kategori_list.append(None)
            status_list.append("Tidak Tersedia")
            warna_list.append("slate")
            alasan_list.append("Evaluasi kewajaran tidak tersedia karena tarif atau referensi tidak valid.")

    df["selisih_rp"] = selisih_rp_list
    df["selisih_persen"] = selisih_persen_list
    df["abs_error"] = abs_error_list
    df["kategori_harga"] = kategori_list
    df["status_kewajaran"] = status_list
    df["warna_indikator"] = warna_list
    df["alasan_rekomendasi"] = alasan_list
    return df


def simulate_facility_upgrades(
    base_features: dict,
    model,
    candidate_upgrades: list[str] | None = None,
    *,
    model_name: str | None = None,
) -> dict:
    """
    Counterfactual what-if simulation of adding or toggling kos facilities (Issue #33 / #22-B).
    Uses the exact same estimator for baseline, individual upgrades, and combined upgrade,
    and recalculates derived facility & accessibility scores consistently.
    """
    defaults = {
        "luas_kamar_m2": 12.0,
        "jumlah_lantai": 1,
        "km_dalam": 1,
        "is_ac": 0,
        "is_wifi": 1,
        "ada_tv": 0,
        "ada_meja_belajar": 1,
        "parkir_mobil": 0,
        "dapur_pribadi": 0,
        "dapur_bersama": 1,
        "keamanan_penjaga": 0,
        "keamanan_cctv": 1,
        "bebas_24jam": 1,
        "listrik_termasuk": 0,
        "jarak_ke_kampus_kantor_sekolah_terdekat_km": 0.5,
        "jarak_ke_pasar_km": 0.6,
        "jarak_krusial_km": 0.9,
        "jarak_ke_jalan_raya_m": 50,
        "is_tahunan": 0,
    }
    current = {key: base_features.get(key, default) for key, default in defaults.items()}

    base_df = build_feature_frame(add_derived_features(pd.DataFrame([current])))
    base_pred = int(round(float(np.asarray(model.predict(base_df)).reshape(-1)[0])))

    if candidate_upgrades is None:
        candidate_upgrades = [
            key for key in SIMULATABLE_FACILITIES if int(current.get(key, 0)) == 0
        ]

    simulations = []
    combined = dict(current)
    for feat in candidate_upgrades:
        if feat not in SIMULATABLE_FACILITIES:
            continue
        previously_active = bool(int(current.get(feat, 0)) == 1)
        trial = dict(current)
        if not previously_active:
            trial[feat] = 1
            if feat == "dapur_pribadi":
                trial["dapur_bersama"] = 0
            if feat == "keamanan_penjaga":
                trial["keamanan_cctv"] = 0

            combined[feat] = 1
            if feat == "dapur_pribadi":
                combined["dapur_bersama"] = 0

        trial_df = build_feature_frame(add_derived_features(pd.DataFrame([trial])))
        new_pred = (
            base_pred
            if previously_active
            else int(round(float(np.asarray(model.predict(trial_df)).reshape(-1)[0])))
        )
        delta_rp = new_pred - base_pred
        delta_pct = round((delta_rp / max(1, base_pred)) * 100.0, 2)
        simulations.append({
            "feature": feat,
            "label": SIMULATABLE_FACILITIES[feat],
            "previously_active": previously_active,
            "simulated_monthly_rp": new_pred,
            "delta_monthly_rp": delta_rp,
            "delta_pct": delta_pct,
            "recommendation": (
                f"{SIMULATABLE_FACILITIES[feat]} sudah aktif pada unit ini (perubahan Rp0/bulan)."
                if previously_active
                else (
                    f"Menambahkan {SIMULATABLE_FACILITIES[feat]} menggeser estimasi model "
                    f"{delta_rp:+,.0f} Rp/bulan ({delta_pct:+.2f}%)."
                )
            ),
        })

    if not candidate_upgrades or all(item["previously_active"] for item in simulations):
        combined_pred = base_pred
    else:
        combined_df = build_feature_frame(add_derived_features(pd.DataFrame([combined])))
        combined_pred = int(round(float(np.asarray(model.predict(combined_df)).reshape(-1)[0])))
    simulations.sort(key=lambda item: item["delta_monthly_rp"], reverse=True)

    return {
        "status": "ok",
        "simulation_algorithm": model_name,
        "baseline_monthly_rp": base_pred,
        "combined_upgrade_monthly_rp": combined_pred,
        "combined_delta_rp": combined_pred - base_pred,
        "simulations": simulations,
        "limitations": (
            "Simulasi menunjukkan perubahan prediksi kondisional model berdasarkan pola data survei "
            "Kabupaten Toba (523 baris model_ready), bukan jaminan kausalitas mutlak di pasar."
        ),
    }


def get_storytelling_insights(df: pd.DataFrame) -> dict:
    """
    Build structured data storytelling and evidence-backed summaries
    from the active accepted Toba kos survey cohort (Issue #45).
    Final narrative polish awaits #34/#20; public disclosure is enforced
    by `services.public_disclosure.public_storytelling`.
    """
    from services.storytelling_evidence import evidence as build_storytelling_evidence

    prices = pd.to_numeric(df["harga_bulanan_norm"], errors="coerce").dropna()
    n_obs = int(len(df))
    median_all = int(round(float(prices.median()))) if not prices.empty else 0
    mean_all = int(round(float(prices.mean()))) if not prices.empty else 0

    kec_stats = (
        df.groupby("kecamatan")["harga_bulanan_norm"]
        .agg(["count", "median", "mean"])
        .sort_values("median", ascending=False)
    )
    district_summary = [
        {
            "kecamatan": str(idx),
            "count": int(row["count"]),
            "median_rp": int(round(float(row["median"]))),
            "mean_rp": int(round(float(row["mean"]))),
        }
        for idx, row in kec_stats.iterrows()
    ]

    fair_counts = (
        df["status_kewajaran"].value_counts().to_dict()
        if "status_kewajaran" in df.columns
        else {}
    )
    agg_evidence = build_storytelling_evidence(df)

    return {
        "status": "ok",
        "narrative_status": "contract_ready_pending_issue_34_20",
        "headline": (
            f"Ringkasan Tarif Kos Kabupaten Toba ({n_obs} Observasi Accepted): "
            f"Median Bulanan Rp{median_all:,.0f}"
        ),
        "overview_statistics": {
            "total_analyzed_units": n_obs,
            "median_monthly_rp": median_all,
            "mean_monthly_rp": mean_all,
            "q1_monthly_rp": int(round(float(prices.quantile(0.25)))) if not prices.empty else 0,
            "q3_monthly_rp": int(round(float(prices.quantile(0.75)))) if not prices.empty else 0,
            "fair_price_distribution": {str(k): int(v) for k, v in fair_counts.items()},
        },
        "evidence": agg_evidence,
        "district_summary": district_summary,
        "key_findings": [
            {
                "title": "1. Variasi Tarif Antar-Kecamatan pada Kohort Survei Aktif",
                "evidence": (
                    f"Dari {n_obs} observasi accepted, kecamatan dengan sampel memadai (n >= 10) "
                    "menunjukkan variasi median tarif bulanan antarwilayah. Kelompok kecil (< 10 observasi) "
                    "disembunyikan pada ringkasan publik sesuai kebijakan #42."
                ),
            },
            {
                "title": "2. Asosiasi Kelengkapan Fasilitas terhadap Tarif Bulanan",
                "evidence": (
                    "Observasi survei menunjukkan unit dengan fasilitas lebih lengkap (AC, kamar mandi dalam, "
                    "dan Wi-Fi) cenderung berasosiasi dengan median tarif lebih tinggi; asosiasi deskriptif "
                    "tidak menyatakan efek kausal."
                ),
            },
            {
                "title": "3. Konsistensi Evaluasi Kewajaran Harga dengan Model Manifest",
                "evidence": (
                    "Klasifikasi kewajaran harga mengikuti kebijakan #22 (±6,00% inklusif terhadap estimasi "
                    "model produksi aktif pada manifest) sebagai indikator pembanding, bukan standar pasar resmi."
                ),
            },
            {
                "title": "4. Finalisasi Narasi Menunggu Integrasi Analisis #34 dan #20",
                "evidence": (
                    "Kontrak agregat aman telah disiapkan untuk Tab 6; pemolesan narasi akhir akan "
                    "diselaraskan setelah hasil #34 dan #20 tersedia."
                ),
            },
        ],
        "recommendations": {
            "untuk_penyewa": [
                "Gunakan kalkulator prediksi dan indikator kewajaran harga (±6,00% inklusif) sebagai bahan pembanding awal sebelum survei lokasi langsung.",
                "Perhatikan kecocokan fasilitas utama (kamar mandi dalam, Wi-Fi, keamanan) dan jarak terhadap kebutuhan harian.",
            ],
            "untuk_pemilik_kos": [
                "Gunakan simulator fasilitas pada Tab 8 untuk melihat estimasi kondisional perubahan tarif model (bukan jaminan kenaikan pasar).",
                "Sesuaikan penetapan tarif dengan kondisi fisik bangunan dan daya saing lingkungan sekitar.",
            ],
        },
        "limitations": (
            f"Ringkasan diturunkan dari {n_obs} observasi survei accepted di Kabupaten Toba pada satu periode survei. "
            "Asosiasi deskriptif dan estimasi model bukan klaim kausal serta tidak menggantikan survei fisik langsung."
        ),
    }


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
