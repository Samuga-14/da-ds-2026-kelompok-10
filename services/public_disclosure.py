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
    districts = visible_group_keys(stats["count"], len(prices))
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
