"""Privacy-safe aggregate storytelling evidence helper (#45, #42).

Computes verified descriptive statistics from the active accepted survey cohort
(557 observations) using k-anonymous group suppression (`min_group >= 10`) with
complement protection and Rp5.000 price coarsening. Never hardcodes legacy 923
counts and never makes causal or ROI claims.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from services.public_disclosure import (
    MIN_PUBLIC_GROUP,
    PUBLIC_PRICE_STEP,
    rounded_price,
    visible_group_keys,
)

BASE_DIR = Path(__file__).resolve().parents[1]
FACILITY_DIAGNOSTIC_PATH = (
    BASE_DIR / "reports" / "figures" / "why-happened" / "01_pengaruh_fasilitas_kamar.json"
)
DISTANCE_DIAGNOSTIC_PATH = (
    BASE_DIR / "reports" / "figures" / "issue-30" / "ringkasan_jarak_meter.json"
)


def diagnostic_artifacts_summary(
    *,
    min_group: int = MIN_PUBLIC_GROUP,
    price_step: int = PUBLIC_PRICE_STEP,
) -> dict:
    """Summarize verified diagnostic artifacts already tracked on develop (n=557 accepted).

    Filters all group-level metrics to `min_group >= 10` and rounds Rupiah figures to
    `price_step` (Rp5.000) per policy #42. Explicitly tracks pending deliverables from
    Intan (#43/#47/#34/#20) and Novsiana (#15/#26).
    """
    summary: dict = {
        "facility_diagnostics": None,
        "distance_diagnostics": None,
        "pending_team_inputs": [
            "Novsiana (#15/#26): PR final EDA kualitas & fasilitas kamar",
            "Intan (#43/#47/#34/#20): PR final diagnostik keamanan/parkir & laporan Why Did It Happen",
        ],
    }

    if FACILITY_DIAGNOSTIC_PATH.is_file():
        raw = json.loads(FACILITY_DIAGNOSTIC_PATH.read_text(encoding="utf-8"))
        spearman = raw.get("spearman") or {}
        top_tests = []
        for item in raw.get("mann_whitney_tests") or []:
            n_pres = int(item.get("n_present") or 0)
            n_abs = int(item.get("n_absent") or 0)
            if min(n_pres, n_abs) < min_group:
                continue
            top_tests.append(
                {
                    "facility": str(item.get("facility") or item.get("column")),
                    "n_present": n_pres,
                    "n_absent": n_abs,
                    "median_present_rp": rounded_price(item["median_present_rp_per_bulan"], price_step),
                    "median_absent_rp": rounded_price(item["median_absent_rp_per_bulan"], price_step),
                    "delta_median_rp": int(
                        rounded_price(item["median_present_rp_per_bulan"], price_step)
                        - rounded_price(item["median_absent_rp_per_bulan"], price_step)
                    ),
                    "p_value_bh": float(item.get("p_value_bh", 1.0)),
                }
            )
        summary["facility_diagnostics"] = {
            "n_accepted": int((raw.get("audit") or {}).get("accepted_rows") or 0),
            "spearman_rho": round(float(spearman.get("rho", 0.0)), 4) if spearman else None,
            "top_facilities": top_tests[:6],
        }

    if DISTANCE_DIAGNOSTIC_PATH.is_file():
        raw_d = json.loads(DISTANCE_DIAGNOSTIC_PATH.read_text(encoding="utf-8"))
        corrs = [
            {
                "label": str(row["label"]),
                "n": int(row["n"]),
                "spearman_rho": round(float(row["spearman_rho"]), 4),
                "distance_median_m": int(round(float(row["distance_median_m"]) / 50) * 50),
            }
            for row in (raw_d.get("spearman_correlations") or [])
            if int(row.get("n") or 0) >= min_group and row.get("distance_median_m") is not None
        ]
        summary["distance_diagnostics"] = {
            "n_accepted": int(raw_d.get("accepted_n") or 0),
            "spearman_correlations": corrs,
        }

    return summary

FACILITY_LABELS = {
    "km_dalam": "Kamar Mandi Dalam",
    "is_ac": "Pendingin Ruangan (AC)",
    "is_wifi": "Internet Wi-Fi",
    "parkir_mobil": "Parkir Mobil",
    "keamanan_penjaga": "Keamanan Penjaga / Satpam",
    "keamanan_cctv": "Keamanan CCTV",
}


def evidence(
    rows: pd.DataFrame,
    *,
    min_group: int = MIN_PUBLIC_GROUP,
    price_step: int = PUBLIC_PRICE_STEP,
) -> dict:
    """Build privacy-safe aggregate evidence for Tab 6 storytelling (#45)."""
    if min_group < MIN_PUBLIC_GROUP:
        raise ValueError(f"min_group must be at least {MIN_PUBLIC_GROUP} per policy #42.")
    if "harga_bulanan_norm" not in rows.columns:
        raise ValueError("Kolom 'harga_bulanan_norm' diperlukan untuk bukti storytelling.")

    d = rows.copy()
    d["harga_bulanan_norm"] = pd.to_numeric(
        d["harga_bulanan_norm"], errors="coerce"
    ).replace([np.inf, -np.inf], np.nan)
    d = d.loc[d["harga_bulanan_norm"].notna() & d["harga_bulanan_norm"].gt(0)].copy()

    n_total = int(len(d))
    out: dict = {
        "contract_status": "prepared_pending_issue_34_20",
        "privacy_mode": "aggregate_public",
        "n_observations": n_total if n_total >= min_group else None,
        "median_rp": rounded_price(d["harga_bulanan_norm"].median(), price_step)
        if n_total >= min_group
        else None,
        "mean_rp": rounded_price(d["harga_bulanan_norm"].mean(), price_step)
        if n_total >= min_group
        else None,
        "min_group_n": int(min_group),
        "price_round_step_rp": int(price_step),
        "districts": [],
        "facility_comparisons": [],
        "distance_comparisons": [],
        "diagnostics": diagnostic_artifacts_summary(
            min_group=min_group, price_step=price_step
        ),
        "limitations": (
            "Asosiasi deskriptif dari observasi survei tervalidasi (bukan klaim kausal "
            "atau sensus menyeluruh). Kelompok kecil (< 10 observasi) beserta komplemen "
            "yang berisiko mengisolasi kelompok kecil disembunyikan sesuai kebijakan #42."
        ),
    }

    if n_total < min_group:
        return out

    if "kecamatan" in d.columns:
        g = (
            d.groupby("kecamatan", dropna=True)["harga_bulanan_norm"]
            .agg(n="size", median_rp="median")
            .sort_values("median_rp", ascending=False)
        )
        visible = visible_group_keys(g["n"].to_dict(), n_total)
        out["districts"] = [
            {
                "kecamatan": str(kec),
                "n": int(row["n"]),
                "median_rp": rounded_price(row["median_rp"], price_step),
            }
            for kec, row in g.iterrows()
            if kec in visible
        ]

    for col, label in FACILITY_LABELS.items():
        if col not in d.columns:
            continue
        flag = pd.to_numeric(d[col], errors="coerce")
        g0 = d.loc[flag.eq(0), "harga_bulanan_norm"]
        g1 = d.loc[flag.eq(1), "harga_bulanan_norm"]
        if min(len(g0), len(g1)) >= min_group:
            med0 = rounded_price(g0.median(), price_step)
            med1 = rounded_price(g1.median(), price_step)
            out["facility_comparisons"].append(
                {
                    "feature": col,
                    "label": label,
                    "n_without": int(len(g0)),
                    "n_with": int(len(g1)),
                    "median_without_rp": med0,
                    "median_with_rp": med1,
                    "delta_median_rp": int(med1 - med0),
                }
            )

    if "jarak_ke_kampus_kantor_sekolah_terdekat_km" in d.columns:
        dist = pd.to_numeric(
            d["jarak_ke_kampus_kantor_sekolah_terdekat_km"], errors="coerce"
        )
        valid_dist = d.loc[dist.notna() & dist.ge(0)].copy()
        if len(valid_dist) >= min_group:
            tiers = pd.cut(
                dist.loc[valid_dist.index],
                [-0.000001, 0.5, 1.0, 3.0, float("inf")],
                labels=["<=0,5 km", "0,5-1 km", "1-3 km", ">3 km"],
            )
            tg = (
                valid_dist.assign(tier=tiers)
                .groupby("tier", observed=True)["harga_bulanan_norm"]
                .agg(n="size", median_rp="median")
            )
            visible_tiers = visible_group_keys(tg["n"].to_dict(), len(valid_dist))
            out["distance_comparisons"] = [
                {
                    "tier": str(tier),
                    "n": int(row["n"]),
                    "median_rp": rounded_price(row["median_rp"], price_step),
                }
                for tier, row in tg.iterrows()
                if tier in visible_tiers
            ]

    return out
