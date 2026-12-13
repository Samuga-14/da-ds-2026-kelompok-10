"""Disclosure rules for fixed public dashboard aggregates (#42)."""

import pandas as pd


MIN_PUBLIC_GROUP = 10
PUBLIC_PRICE_STEP = 5_000


def rounded_price(value, step=PUBLIC_PRICE_STEP):
    return int(round(float(value) / step) * step)


def visible_group_keys(counts, total):
    """Suppress small groups and protect their complement when the total is known."""
    visible = {key for key, count in counts.items() if count >= MIN_PUBLIC_GROUP}
    hidden_count = total - sum(counts[key] for key in visible)
    if visible and 0 < hidden_count < MIN_PUBLIC_GROUP:
        visible.remove(min(visible, key=lambda key: (counts[key], str(key))))
    return visible


def merge_histogram_bins(counts, edges):
    """Merge adjacent small bins without publishing their original counts or boundaries."""
    if sum(counts) < MIN_PUBLIC_GROUP:
        return [], []

    combined_counts = []
    combined_edges = [edges[0]]
    pending = 0
    for count, right_edge in zip(counts, edges[1:]):
        pending += count
        if pending >= MIN_PUBLIC_GROUP:
            combined_counts.append(pending)
            combined_edges.append(right_edge)
            pending = 0

    combined_counts[-1] += pending
    combined_edges[-1] = edges[-1]
    return combined_counts, combined_edges


def public_storytelling(df):
    """Publish verified fixed-cohort storytelling with #42 group suppression and rounding."""
    from services.storytelling_evidence import build_public_storytelling_narrative

    prices = pd.to_numeric(df["harga_bulanan_norm"], errors="coerce").dropna()
    stats = df.assign(_price=prices).groupby("kecamatan")["_price"].agg(
        ["count", "median", "mean"]
    )
    districts = visible_group_keys(stats["count"], len(df))
    fair_counts = (
        df["status_kewajaran"].value_counts() if "status_kewajaran" in df else {}
    )
    fair_visible = visible_group_keys(fair_counts, len(df))

    enough_prices = len(prices) >= MIN_PUBLIC_GROUP
    narrative = (
        build_public_storytelling_narrative(df)
        if enough_prices
        else {
            "snapshot_sha256": None,
            "key_findings": [],
            "recommendations": {"untuk_penyewa": [], "untuk_pemilik_kos": []},
            "limitations": "Agregat survei menggunakan tarif bulanan yang dibulatkan dan menyembunyikan kelompok kecil.",
        }
    )
    return {
        "status": "ok",
        "privacy_mode": "aggregate_public",
        "snapshot_sha256": narrative.get("snapshot_sha256"),
        "headline": f"Ringkasan tarif bulanan survei Kabupaten Toba ({len(df)} observasi accepted)"
        if enough_prices
        else "Ringkasan tarif bulanan survei Kabupaten Toba",
        "overview_statistics": {
            "total_analyzed_units": len(df) if len(df) >= MIN_PUBLIC_GROUP else None,
            "median_monthly_rp": rounded_price(prices.median()) if enough_prices else None,
            "mean_monthly_rp": rounded_price(prices.mean()) if enough_prices else None,
            "q1_monthly_rp": rounded_price(prices.quantile(0.25)) if enough_prices else None,
            "q3_monthly_rp": rounded_price(prices.quantile(0.75)) if enough_prices else None,
            "fair_price_distribution": {
                str(key): int(value) for key, value in fair_counts.items() if key in fair_visible
            },
        },
        "district_summary": [
            {
                "kecamatan": str(district),
                "count": int(row["count"]),
                "median_rp": rounded_price(row["median"]),
                "mean_rp": rounded_price(row["mean"]),
            }
            for district, row in stats.sort_values("median", ascending=False).iterrows()
            if district in districts
        ],
        "key_findings": narrative["key_findings"],
        "recommendations": narrative["recommendations"],
        "limitations": narrative["limitations"],
    }


def public_dashboard_price_groups(df):
    """Return fixed one-way partitions for public dashboard charts."""
    prices = pd.to_numeric(df["harga_bulanan_norm"], errors="coerce").where(
        lambda values: values.gt(0)
    )
    labels = {
        "tenant": ("status_penyewa", ("Keluarga", "Mahasiswa", "Pekerja", "Pelajar")),
        "occupant": ("kategori_penghuni", ("Putra", "Putri", "Campur")),
        "year": ("tahun_mulai_sewa", ("2023 atau sebelumnya", "2024", "2025", "2026")),
        "period": ("sewa_tahunan_bulanan", ("bulanan", "tahunan")),
        "lodging_type": ("jenis_kos", ("ekonomi", "eksekutif")),
        "security": ("keamanan_kos", ("Tidak Ada", "CCTV", "Penjaga/Satpam", "Penjaga & CCTV")),
        "water": ("sumber_air_utama", ("Air Gunung", "Air PDAM", "Air Sumur Bor", "Air Sumur Gali")),
        "parking": ("lahan_parkir", ("Tidak Ada", "Motor Saja", "Mobil & Motor")),
        "furniture": ("fasilitas", (
            "Kamar Kosong (Tanpa Furnitur)", "Dasar (Kasur & Lemari)",
            "Menengah (Dipan, Kasur, Lemari, Meja & Kursi)",
            "Lengkap (Dipan, Kasur, Lemari, Meja, Cermin)",
            "Eksekutif (Lengkap + TV & Kulkas Mini)",
        )),
    }

    def summarize(groups, order=None, *, include_quartiles=False):
        if order is not None:
            groups = pd.Categorical(groups.where(groups.isin(order)), categories=order, ordered=True)
        grouped = prices.groupby(groups, observed=True)
        stats = grouped.agg(["count", "mean", "median"])
        visible = visible_group_keys(stats["count"], len(df))
        result = []
        for label, row in stats.iterrows():
            if label not in visible:
                continue
            item = {"label": str(label), "count": int(row["count"])}
            item.update({metric: rounded_price(row[metric]) for metric in ("mean", "median")})
            if include_quartiles:
                group = grouped.get_group(label)
                item.update(q1=rounded_price(group.quantile(0.25)), q3=rounded_price(group.quantile(0.75)))
            result.append(item)
        return result

    output = {
        chart: summarize(df[column], order)
        for chart, (column, order) in labels.items()
        if column in df
    }
    for group in output.get("tenant", []):
        if group["label"] == "Keluarga":
            group["label"] = "Rumah tangga"
    if "kecamatan" in df:
        output["district"] = summarize(df["kecamatan"], include_quartiles=True)
    if "kapasitas_kamar" in df:
        output["capacity"] = summarize(
            df["kapasitas_kamar"],
            ("1 orang", "2 orang", "3 orang atau lebih"),
            include_quartiles=True,
        )
    if "kategori_lantai" in df:
        floors = pd.to_numeric(df["kategori_lantai"], errors="coerce")
        floor_labels = pd.Series(index=df.index, dtype="string")
        floor_labels.loc[floors.eq(1)] = "Lantai 1"
        floor_labels.loc[floors.gt(1)] = "Lantai 2 ke atas"
        output["floor"] = summarize(floor_labels, ("Lantai 1", "Lantai 2 ke atas"), include_quartiles=True)
    bin_specs = {
        "score": ("skor_kelengkapan_fasilitas", [0, 2, 4, 6, 10],
                  ["0–2", ">2–4", ">4–6", ">6–10"]),
        "facility_count": ("jumlah_fasilitas", [0, 5, 8, 10, 12, 19],
                           ["0–5 item", "6–8 item", "9–10 item", "11–12 item", "13–19 item"]),
        "campus": ("jarak_ke_kampus_kantor_sekolah_terdekat_km", [0, 0.5, 1, 2, float("inf")],
                   ["≤0,5 km", ">0,5–1 km", ">1–2 km", ">2 km"]),
        "accessibility_index": ("indeks_aksesibilitas_lokasi", [0, 40, 55, 65, 75, 100],
                                ["≤40", ">40–55", ">55–65", ">65–75", ">75–100"]),
    }
    for chart, (column, edges, names) in bin_specs.items():
        if column in df:
            bins = pd.cut(pd.to_numeric(df[column], errors="coerce"), edges, labels=names, include_lowest=True)
            output[chart] = summarize(bins, include_quartiles=True)
    return output


def public_dashboard_crosstabs(df):
    """Build privacy-safe 2D median price heatmaps where every visible cell and complement satisfies n >= 10."""
    prices = pd.to_numeric(df["harga_bulanan_norm"], errors="coerce").where(lambda v: v.gt(0))
    water_order = ("Air Gunung", "Air PDAM", "Air Sumur Bor", "Air Sumur Gali")
    if "sumber_air_utama" not in df:
        return {}

    col_specs = []
    if "wifi_non_wifi" in df:
        col_specs.extend([
            ("Non-Wi-Fi", df["wifi_non_wifi"].astype(str).str.lower().eq("non-wifi")),
            ("Wi-Fi", df["wifi_non_wifi"].astype(str).str.lower().eq("wifi")),
        ])
    if "skema_biaya_listrik" in df:
        col_specs.extend([
            ("Listrik Termasuk", df["skema_biaya_listrik"].astype(str).str.lower().eq("termasuk sewa")),
            ("Token Sendiri", df["skema_biaya_listrik"].astype(str).str.lower().eq("token sendiri")),
        ])
    if not col_specs:
        return {}

    rows_present = [w for w in water_order if int((df["sumber_air_utama"].eq(w) & prices.notna()).sum()) >= MIN_PUBLIC_GROUP]
    if len(rows_present) < 2:
        return {}

    x_labels = [label for label, _ in col_specs]
    z_matrix = []
    counts_matrix = []
    for water in rows_present:
        water_mask = df["sumber_air_utama"].eq(water) & prices.notna()
        row_total = int(water_mask.sum())
        row_z = []
        row_n = []
        for _, col_mask in col_specs:
            cell_prices = prices[water_mask & col_mask].dropna()
            cell_n = int(len(cell_prices))
            complement_n = row_total - cell_n
            if cell_n >= MIN_PUBLIC_GROUP and (complement_n == 0 or complement_n >= MIN_PUBLIC_GROUP):
                row_z.append(rounded_price(cell_prices.median()))
                row_n.append(cell_n)
            else:
                row_z.append(None)
                row_n.append(None)
        z_matrix.append(row_z)
        counts_matrix.append(row_n)

    if not any(val is not None for row in z_matrix for val in row):
        return {}
    return {
        "water_utilities": {
            "x": x_labels,
            "y": rows_present,
            "z": z_matrix,
            "counts": counts_matrix,
        }
    }


def _safe_facility_share(series_bool, total_n):
    yes_n = int(series_bool.sum())
    no_n = int(total_n - yes_n)
    if yes_n == 0:
        return {"pct": 0, "label": "0%"}
    if no_n == 0:
        return {"pct": 100, "label": "100%"}
    if yes_n >= MIN_PUBLIC_GROUP and no_n >= MIN_PUBLIC_GROUP:
        pct = int(round((100.0 * yes_n / total_n) / 5.0) * 5)
        pct = max(5, min(95, pct))
        return {"pct": pct, "label": f"~{pct}%"}
    if yes_n < MIN_PUBLIC_GROUP:
        return {"pct": None, "label": "Terbatas (<10)"}
    return {"pct": None, "label": "Mayoritas"}


def public_area_finder_profiles(df):
    """Build privacy-safe district recommendations for public Kos Finder when individual listings are not yet approved."""
    if "kecamatan" not in df or "harga_bulanan_norm" not in df:
        return []
    prices = pd.to_numeric(df["harga_bulanan_norm"], errors="coerce").where(lambda v: v.gt(0))
    areas = pd.to_numeric(df["luas_kamar_m2"], errors="coerce") if "luas_kamar_m2" in df else pd.Series(index=df.index, dtype=float)
    valid = df.assign(_price=prices, _area=areas).dropna(subset=["_price"])
    counts = valid.groupby("kecamatan")["_price"].count()
    visible = visible_group_keys(counts, len(df))

    profiles = []
    for district, grp in valid.groupby("kecamatan"):
        if district not in visible:
            continue
        n = int(len(grp))
        p = grp["_price"]
        a = grp["_area"].dropna()
        km_mask = grp["tipe_kamar_mandi"].astype(str).str.lower().eq("dalam") if "tipe_kamar_mandi" in grp else pd.Series(False, index=grp.index)
        wifi_mask = grp["wifi_non_wifi"].astype(str).str.lower().eq("wifi") if "wifi_non_wifi" in grp else pd.Series(False, index=grp.index)
        ac_mask = grp["ac_non_ac"].astype(str).str.lower().eq("ac") if "ac_non_ac" in grp else pd.Series(False, index=grp.index)
        profiles.append({
            "kecamatan": str(district),
            "count": n,
            "q1_rp": rounded_price(p.quantile(0.25)),
            "median_rp": rounded_price(p.median()),
            "mean_rp": rounded_price(p.mean()),
            "q3_rp": rounded_price(p.quantile(0.75)),
            "median_area_m2": round(float(a.median()) * 2.0) / 2.0 if len(a) >= MIN_PUBLIC_GROUP else None,
            "facilities": {
                "km_dalam": _safe_facility_share(km_mask, n),
                "wifi": _safe_facility_share(wifi_mask, n),
                "ac": _safe_facility_share(ac_mask, n),
            },
        })
    profiles.sort(key=lambda item: (item["median_rp"], -item["count"], item["kecamatan"]))
    return profiles


def public_dashboard_distance_correlations(df):
    """Publish fixed Pearson & Spearman distance correlations for all 7 survey distance variables."""
    price = pd.to_numeric(df["harga_bulanan_norm"], errors="coerce")
    fields = [
        ("Jalan raya utama", ("jarak_jalan_raya_m", "jarak_ke_jalan_raya_m"), 1.0),
        ("Kampus / kantor", ("jarak_kampus_sekolah_tempatkerja_m", "jarak_ke_kampus_kantor_sekolah_terdekat_km"), 1000.0),
        ("Tempat ibadah", ("jarak_tempat_ibadah_m", "jarak_ibadah_m"), 1.0),
        ("Laundry", ("jarak_laundry_m",), 1.0),
        ("Pusat kota", ("jarak_pusat_kota_m",), 1.0),
        ("Pasar / minimarket", ("jarak_pasar_minimarket_m", "jarak_ke_pasar_km"), 1000.0),
        ("Fasilitas kesehatan", ("jarak_fasilitas_kesehatan_m", "jarak_krusial_km"), 1000.0),
    ]
    output = []
    for label, col_candidates, km_factor in fields:
        column = next((c for c in col_candidates if c in df), None)
        if column is None:
            continue
        distance = pd.to_numeric(df[column], errors="coerce")
        valid = price.gt(0) & distance.ge(0)
        count = int(valid.sum())
        if count < MIN_PUBLIC_GROUP or 0 < len(df) - count < MIN_PUBLIC_GROUP:
            continue
        x, y = distance[valid], price[valid]
        if x.nunique() < 2 or y.nunique() < 2:
            continue
        r_pearson = x.corr(y, method="pearson")
        r_spearman = x.corr(y, method="spearman")
        scale = km_factor if column.endswith("_km") else 1.0
        med_m = int(round((float(x.median()) * scale) / 50.0) * 50)
        if pd.notna(r_pearson) and pd.notna(r_spearman):
            output.append({
                "label": label,
                "correlation": round(float(r_pearson), 3),
                "spearman_rho": round(float(r_spearman), 3),
                "median_distance_m": med_m,
                "count": count,
            })
    output.sort(key=lambda item: item["spearman_rho"])
    return output


def public_descriptive_stats(df):
    """Publish rounded county-wide descriptive statistics (Mean, SD, Q1, Median, Q3) without raw extrema."""
    specs = [
        ("Tarif Bulanan Ekuivalen (Rp)", "harga_bulanan_norm", "rp", 5000, 0),
        ("Luas Kamar (m²)", "luas_kamar_m2", "number", None, 1),
        ("Jumlah Fasilitas Kamar (item)", "jumlah_fasilitas", "number", None, 1),
        ("Skor Kelengkapan Fasilitas (0–10)", "skor_kelengkapan_fasilitas", "number", None, 2),
        ("Indeks Aksesibilitas Lokasi (0–100)", "indeks_aksesibilitas_lokasi", "number", None, 1),
        ("Jarak ke Kampus / Kantor (km)", "jarak_ke_kampus_kantor_sekolah_terdekat_km", "number", None, 2),
        ("Jarak ke Pasar / Minimarket (km)", "jarak_ke_pasar_km", "number", None, 2),
        ("Jarak Masuk Jalan Raya Utama (m)", "jarak_ke_jalan_raya_m", "meter", 10, 0),
    ]

    def fmt_num(val, step, decimals):
        if step:
            return int(round(float(val) / step) * step)
        return round(float(val), decimals)

    rows = []
    for label, column, unit, step, decimals in specs:
        if column not in df:
            continue
        series = pd.to_numeric(df[column], errors="coerce").dropna()
        if column == "harga_bulanan_norm":
            series = series[series > 0]
        else:
            series = series[series >= 0]
        if len(series) < MIN_PUBLIC_GROUP:
            continue
        rows.append({
            "label": label,
            "unit": unit,
            "count": int(len(series)),
            "mean": fmt_num(series.mean(), step, decimals),
            "std": fmt_num(series.std(ddof=1), step, decimals),
            "q1": fmt_num(series.quantile(0.25), step, decimals),
            "median": fmt_num(series.median(), step, decimals),
            "q3": fmt_num(series.quantile(0.75), step, decimals),
        })
    return rows


def public_distance_report(report):
    """Expose the fields used by the public charts after group checks."""
    total = report.get("accepted_n", 0)
    tiers = {}
    for key, rows in report.get("tier_statistics", {}).items():
        visible = visible_group_keys({row["classification"]: row["n"] for row in rows}, total)
        tiers[key] = [
            {
                "classification": row["classification"],
                "n": row["n"],
                **{metric: rounded_price(row[metric]) for metric in ("median", "q1", "q3")},
            }
            for row in rows
            if row["classification"] in visible
        ]
    return {
        "accepted_n": total if total >= MIN_PUBLIC_GROUP else None,
        "spearman_correlations": [
            {
                "label": row["label"],
                "n": row["n"],
                "spearman_rho": row["spearman_rho"],
                "p_value": row["p_value"],
                "distance_median_m": round(row["distance_median_m"] / 50) * 50,
            }
            for row in report.get("spearman_correlations", [])
            if row["n"] >= MIN_PUBLIC_GROUP and row["distance_median_m"] is not None
        ],
        "tier_statistics": tiers,
    }
