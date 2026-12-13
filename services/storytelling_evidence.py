"""Privacy-safe aggregate storytelling evidence & dynamic narrative helper (#45, #42).

Computes all storytelling statistics live from the active survey DataFrame and binds
the output to a deterministic cohort `snapshot_sha256` covering every variable used
by evidence and narrative generation. Enforces Policy #42: k-anonymous group
suppression (`min_group >= 10`) with complement protection against the full public
cohort total (including missing-value complements), Rp5.000 price coarsening,
validation of external diagnostic JSON artifacts against the active cohort, strictly
descriptive non-causal wording, zero legacy 923 figures, and zero ROI claims.
"""

from __future__ import annotations

import hashlib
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

STORYTELLING_SNAPSHOT_COLS = (
    "harga_bulanan_norm",
    "kecamatan",
    "status_kewajaran",
    "luas_kamar_m2",
    "jumlah_lantai",
    "jumlah_fasilitas",
    "skor_kelengkapan_fasilitas",
    "is_ac",
    "ac",
    "km_dalam",
    "is_wifi",
    "wifi",
    "parkir_mobil",
    "keamanan_penjaga",
    "keamanan_cctv",
    "keamanan_kos",
    "lahan_parkir",
    "aturan_jam_malam_masuk",
    "jarak_jalan_raya_m",
    "jarak_ke_jalan_raya_m",
    "jarak_ke_kampus_kantor_sekolah_terdekat_km",
)

FACILITY_LABELS = {
    "km_dalam": "Kamar Mandi Dalam",
    "is_ac": "Pendingin Ruangan (AC)",
    "is_wifi": "Internet Wi-Fi",
    "parkir_mobil": "Parkir Mobil",
    "keamanan_penjaga": "Keamanan Penjaga / Satpam",
    "keamanan_cctv": "Keamanan CCTV",
}


def _fmt_rp(value: int) -> str:
    return f"Rp{int(value):,}".replace(",", ".")


def _canonical_cell(value):
    """Normalize a cell value to a deterministic JSON-serializable primitive."""
    if value is None:
        return None
    if isinstance(value, (bool, np.bool_)):
        return int(value)
    if isinstance(value, (int, np.integer)):
        return int(value)
    if isinstance(value, (float, np.floating)):
        fval = float(value)
        if not np.isfinite(fval):
            return None
        if fval.is_integer():
            return int(fval)
        return round(fval, 6)
    try:
        if pd.isna(value):
            return None
    except (TypeError, ValueError):
        pass
    text = str(value).strip()
    return text if text != "" else None


def _valid_price_frame(rows: pd.DataFrame) -> pd.DataFrame:
    if not isinstance(rows, pd.DataFrame) or "harga_bulanan_norm" not in rows.columns:
        return pd.DataFrame()
    d = rows.copy()
    d["harga_bulanan_norm"] = pd.to_numeric(
        d["harga_bulanan_norm"], errors="coerce"
    ).replace([np.inf, -np.inf], np.nan)
    return d.loc[d["harga_bulanan_norm"].notna() & d["harga_bulanan_norm"].gt(0)].copy()


def _safe_missing_complement(valid_n: int, public_total: int, min_group: int) -> bool:
    """Ensure published valid counts do not expose a small missing-value complement (< min_group)."""
    if valid_n < min_group or valid_n > public_total:
        return False
    missing_n = public_total - valid_n
    return missing_n == 0 or missing_n >= min_group


def cohort_snapshot_sha256(rows: pd.DataFrame) -> str | None:
    """Compute a deterministic SHA-256 fingerprint across all evidence & narrative variables."""
    if not isinstance(rows, pd.DataFrame) or rows.empty:
        return None
    present_cols = [col for col in STORYTELLING_SNAPSHOT_COLS if col in rows.columns]
    if "harga_bulanan_norm" not in present_cols:
        return None

    serialized_rows = []
    for row in rows[present_cols].itertuples(index=False, name=None):
        canonical_row = [_canonical_cell(cell) for cell in row]
        serialized_rows.append(
            json.dumps(canonical_row, separators=(",", ":"), ensure_ascii=False)
        )
    serialized_rows.sort()

    envelope = {
        "schema_version": "storytelling_snapshot_v2",
        "total_rows": int(len(rows)),
        "columns": present_cols,
        "rows": serialized_rows,
    }
    payload = json.dumps(envelope, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _spearman_rho(x: pd.Series, y: pd.Series) -> tuple[float, int] | None:
    xv = pd.to_numeric(x, errors="coerce")
    yv = pd.to_numeric(y, errors="coerce")
    mask = xv.notna() & yv.notna() & np.isfinite(xv) & np.isfinite(yv)
    n = int(mask.sum())
    if n < MIN_PUBLIC_GROUP:
        return None
    xr = xv.loc[mask].rank()
    yr = yv.loc[mask].rank()
    if xr.nunique() < 2 or yr.nunique() < 2:
        return None
    rho = float(xr.corr(yr))
    if not np.isfinite(rho):
        return None
    return rho, n


def _artifact_snapshot_hash(raw: dict) -> str | None:
    """Extract a compatible 64-hex SHA-256 snapshot hash from a diagnostic artifact."""
    if not isinstance(raw, dict):
        return None
    schema = raw.get("snapshot_schema_version")
    if schema is not None and schema != "storytelling_snapshot_v2":
        return None
    value = raw.get("cohort_snapshot_sha256") or raw.get("snapshot_sha256")
    if not isinstance(value, str):
        return None
    cleaned = value.strip().lower()
    if len(cleaned) != 64 or any(ch not in "0123456789abcdef" for ch in cleaned):
        return None
    return cleaned


def diagnostic_artifacts_summary(
    rows: pd.DataFrame | None = None,
    *,
    snapshot_sha256: str | None = None,
    min_group: int = MIN_PUBLIC_GROUP,
    price_step: int = PUBLIC_PRICE_STEP,
    facility_artifact_path: Path = FACILITY_DIAGNOSTIC_PATH,
    distance_artifact_path: Path = DISTANCE_DIAGNOSTIC_PATH,
) -> dict:
    """Summarize tracked diagnostic artifacts strictly when their SHA-256 matches the active cohort.

    Never treats matching `n`, median, or Spearman statistics as snapshot identity.
    Legacy artifacts without a compatible `cohort_snapshot_sha256` or with a mismatched
    hash are labeled historical under `historical_artifacts` and are NOT loaded as active
    statistics.
    """
    d = _valid_price_frame(rows) if isinstance(rows, pd.DataFrame) else pd.DataFrame()
    public_total = int(len(rows)) if isinstance(rows, pd.DataFrame) else 0
    active_n = int(len(d))
    active_hash = snapshot_sha256 or (cohort_snapshot_sha256(rows) if isinstance(rows, pd.DataFrame) else None)

    summary: dict = {
        "snapshot_sha256": active_hash,
        "facility_diagnostics": None,
        "distance_diagnostics": None,
        "historical_artifacts": [],
        "pending_team_inputs": [],
    }

    if facility_artifact_path.is_file():
        raw = json.loads(facility_artifact_path.read_text(encoding="utf-8"))
        spearman = raw.get("spearman") or {}
        art_n = int((raw.get("audit") or {}).get("accepted_rows") or 0)
        art_rho = spearman.get("rho")
        art_hash = _artifact_snapshot_hash(raw)

        if active_hash is not None and art_hash is not None and art_hash == active_hash:
            top_tests = []
            for item in raw.get("mann_whitney_tests") or []:
                n_pres = int(item.get("n_present") or 0)
                n_abs = int(item.get("n_absent") or 0)
                vis_pair = visible_group_keys({"present": n_pres, "absent": n_abs}, public_total)
                if vis_pair != {"present", "absent"} or min(n_pres, n_abs) < min_group:
                    continue
                med_p = rounded_price(item["median_present_rp_per_bulan"], price_step)
                med_a = rounded_price(item["median_absent_rp_per_bulan"], price_step)
                top_tests.append(
                    {
                        "facility": str(item.get("facility") or item.get("column")),
                        "n_present": n_pres,
                        "n_absent": n_abs,
                        "median_present_rp": med_p,
                        "median_absent_rp": med_a,
                        "delta_median_rp": int(med_p - med_a),
                        "p_value_bh": float(item.get("p_value_bh", 1.0)),
                    }
                )
            summary["facility_diagnostics"] = {
                "snapshot_status": "verified_active_cohort_hash",
                "is_historical": False,
                "snapshot_sha256": active_hash,
                "n_accepted": art_n,
                "spearman_rho": round(float(art_rho), 4) if art_rho is not None else None,
                "top_facilities": top_tests[:6],
            }
        else:
            status = (
                "historical_unverified_hash_excluded"
                if art_hash is None
                else "historical_hash_mismatch_excluded"
            )
            reason = (
                "Artefak diagnostik fasilitas historis tidak memiliki cohort_snapshot_sha256 yang kompatibel "
                "sehingga ditandai historis dan tidak dimuat sebagai statistik aktif."
                if art_hash is None
                else "Hash snapshot artefak fasilitas tidak cocok dengan cohort_snapshot_sha256 kohort aktif "
                "sehingga ditandai historis dan tidak dimuat sebagai statistik aktif."
            )
            summary["historical_artifacts"].append(
                {
                    "artifact": facility_artifact_path.name,
                    "snapshot_status": status,
                    "is_historical": True,
                    "artifact_snapshot_sha256": art_hash,
                    "active_snapshot_sha256": active_hash,
                    "artifact_n_accepted": art_n,
                    "active_n_accepted": active_n,
                    "reason": reason,
                }
            )

    if distance_artifact_path.is_file():
        raw_d = json.loads(distance_artifact_path.read_text(encoding="utf-8"))
        art_n = int(raw_d.get("accepted_n") or 0)
        art_hash = _artifact_snapshot_hash(raw_d)

        if active_hash is not None and art_hash is not None and art_hash == active_hash:
            corrs = [
                {
                    "label": str(row["label"]),
                    "n": int(row["n"]),
                    "spearman_rho": round(float(row["spearman_rho"]), 4),
                    "distance_median_m": int(round(float(row["distance_median_m"]) / 50) * 50),
                }
                for row in (raw_d.get("spearman_correlations") or [])
                if _safe_missing_complement(int(row.get("n") or 0), public_total, min_group)
                and row.get("distance_median_m") is not None
            ]
            summary["distance_diagnostics"] = {
                "snapshot_status": "verified_active_cohort_hash",
                "is_historical": False,
                "snapshot_sha256": active_hash,
                "n_accepted": art_n,
                "spearman_correlations": corrs,
            }
        else:
            status = (
                "historical_unverified_hash_excluded"
                if art_hash is None
                else "historical_hash_mismatch_excluded"
            )
            reason = (
                "Artefak diagnostik jarak historis tidak memiliki cohort_snapshot_sha256 yang kompatibel "
                "sehingga ditandai historis dan tidak dimuat sebagai statistik aktif."
                if art_hash is None
                else "Hash snapshot artefak jarak tidak cocok dengan cohort_snapshot_sha256 kohort aktif "
                "sehingga ditandai historis dan tidak dimuat sebagai statistik aktif."
            )
            summary["historical_artifacts"].append(
                {
                    "artifact": distance_artifact_path.name,
                    "snapshot_status": status,
                    "is_historical": True,
                    "artifact_snapshot_sha256": art_hash,
                    "active_snapshot_sha256": active_hash,
                    "artifact_n_accepted": art_n,
                    "active_n_accepted": active_n,
                    "reason": reason,
                }
            )

    return summary


def build_public_storytelling_narrative(
    rows: pd.DataFrame,
    *,
    min_group: int = MIN_PUBLIC_GROUP,
    price_step: int = PUBLIC_PRICE_STEP,
) -> dict:
    """Compute #42-safe diagnostic findings, recommendations, and limitations live from `rows`.

    Binds output to `snapshot_sha256`, uses strictly descriptive non-causal titles, and
    enforces complement protection against the full public cohort total (`len(rows)`)
    even when columns contain missing values.
    """
    if min_group < MIN_PUBLIC_GROUP:
        raise ValueError(f"min_group must be at least {MIN_PUBLIC_GROUP} per policy #42.")

    public_total = int(len(rows)) if isinstance(rows, pd.DataFrame) else 0
    d = _valid_price_frame(rows)
    n_valid = int(len(d))
    snap_hash = cohort_snapshot_sha256(rows)

    valid_cohort_safe = _safe_missing_complement(n_valid, public_total, min_group)
    limitations = (
        f"Seluruh temuan dihitung langsung dari {public_total} observasi survei accepted di Kabupaten Toba "
        "(asosiasi deskriptif, bukan klaim sebab-akibat atau sensus menyeluruh). "
        "Kelompok kecil (n < 10) serta komplemen terhadap total kohort publik (termasuk data kosong) "
        "digabung atau disembunyikan, dan seluruh tarif publik dibulatkan ke Rp5.000 sesuai kebijakan #42."
        if valid_cohort_safe
        else "Agregat survei menggunakan tarif bulanan yang dibulatkan dan menyembunyikan kelompok kecil."
    )

    if not valid_cohort_safe:
        return {
            "snapshot_sha256": snap_hash,
            "n_observations": None,
            "key_findings": [],
            "recommendations": {"untuk_penyewa": [], "untuk_pemilik_kos": []},
            "limitations": limitations,
        }

    findings: list[dict[str, str]] = []

    # 1. Fasilitas (#26)
    fac_parts: list[str] = []
    fac_count_col = next(
        (c for c in ("jumlah_fasilitas", "skor_kelengkapan_fasilitas") if c in d.columns),
        None,
    )
    if fac_count_col:
        sp = _spearman_rho(d[fac_count_col], d["harga_bulanan_norm"])
        if sp is not None and _safe_missing_complement(sp[1], public_total, min_group):
            rho_val, sp_n = sp
            fac_parts.append(
                f"Pada {sp_n} observasi accepted, kelengkapan fasilitas berkorelasi dengan tarif "
                f"(Spearman rho = {rho_val:.4f})."
            )
    fac_snippets: list[str] = []
    for candidates, label in (
        (("is_ac", "ac"), "AC"),
        (("km_dalam",), "kamar mandi dalam"),
        (("is_wifi", "wifi"), "Wi-Fi"),
    ):
        col = next((c for c in candidates if c in d.columns), None)
        if not col:
            continue
        flag = pd.to_numeric(d[col], errors="coerce")
        g1 = d.loc[flag.eq(1), "harga_bulanan_norm"]
        g0 = d.loc[flag.eq(0), "harga_bulanan_norm"]
        vis_pair = visible_group_keys({"with": int(len(g1)), "without": int(len(g0))}, public_total)
        if vis_pair == {"with", "without"} and min(len(g1), len(g0)) >= min_group:
            m1 = _fmt_rp(rounded_price(g1.median(), price_step))
            m0 = _fmt_rp(rounded_price(g0.median(), price_step))
            fac_snippets.append(f"{label} (n = {len(g1)} vs {len(g0)}, median bulat {m1} vs {m0})")
    if fac_snippets:
        fac_parts.append("Perbandingan deskriptif (n >= 10, terlindungi komplemen): " + "; ".join(fac_snippets) + ".")
    if fac_parts:
        findings.append(
            {
                "title": "1. Asosiasi Kelengkapan Fasilitas dengan Tarif Bulanan (#26)",
                "evidence": " ".join(fac_parts),
            }
        )

    # 2. Luas Kamar & Lantai (#43) — complement-protected against public_total
    space_parts: list[str] = []
    if "luas_kamar_m2" in d.columns:
        sp_area = _spearman_rho(d["luas_kamar_m2"], d["harga_bulanan_norm"])
        if sp_area is not None and _safe_missing_complement(sp_area[1], public_total, min_group):
            space_parts.append(
                f"Luas kamar berkorelasi dengan tarif (Spearman rho = {sp_area[0]:.4f}, n = {sp_area[1]})."
            )
        area_vals = pd.to_numeric(d["luas_kamar_m2"], errors="coerce")
        valid_area = d.loc[area_vals.notna() & area_vals.gt(0)].copy()
        if len(valid_area) >= min_group:
            area_bins = pd.cut(
                area_vals.loc[valid_area.index],
                [0, 8, 12, 16, float("inf")],
                labels=["<=8 m²", ">8–12 m²", ">12–16 m²", ">16 m²"],
            )
            ag = (
                valid_area.assign(_bin=area_bins)
                .groupby("_bin", observed=True)["harga_bulanan_norm"]
                .agg(n="size", med="median")
            )
            vis_area = visible_group_keys(ag["n"].to_dict(), public_total)
            area_items = [
                f"{lbl} (n = {int(row['n'])}, {_fmt_rp(rounded_price(row['med'], price_step))})"
                for lbl, row in ag.iterrows()
                if lbl in vis_area and int(row["n"]) >= min_group
            ]
            if area_items:
                space_parts.append(
                    "Median bulat per kelas luas terlindungi komplemen: " + ", ".join(area_items) + "."
                )
    if "jumlah_lantai" in d.columns:
        fl = pd.to_numeric(d["jumlah_lantai"], errors="coerce")
        valid_fl = d.loc[fl.notna() & fl.ge(1)].copy()
        if len(valid_fl) >= min_group:
            fl_grp = np.where(fl.loc[valid_fl.index].eq(1), "Lantai 1", "Lantai >= 2")
            fg = (
                valid_fl.assign(_fl=fl_grp)
                .groupby("_fl")["harga_bulanan_norm"]
                .agg(n="size", med="median")
            )
            vis_fl = visible_group_keys(fg["n"].to_dict(), public_total)
            fl_items = [
                f"{lbl} (n = {int(row['n'])}, {_fmt_rp(rounded_price(row['med'], price_step))})"
                for lbl in ("Lantai 1", "Lantai >= 2")
                if lbl in vis_fl and lbl in fg.index and int(fg.loc[lbl, "n"]) >= min_group
                for row in (fg.loc[lbl],)
            ]
            if len(fl_items) >= 2:
                space_parts.append("Kelompok lantai terlindungi komplemen: " + " vs ".join(fl_items) + ".")
    if space_parts:
        findings.append(
            {
                "title": "2. Variasi Tarif menurut Luas Kamar dan Kelompok Lantai (#43)",
                "evidence": " ".join(space_parts),
            }
        )

    # 3. Keamanan, Parkir, Jam Malam (#47) — complement-protected against public_total
    sec_parts: list[str] = []
    if "keamanan_kos" in d.columns:
        kg = d.groupby("keamanan_kos", dropna=True)["harga_bulanan_norm"].agg(n="size", med="median")
        vis_k = visible_group_keys(kg["n"].to_dict(), public_total)
        k_items = [
            f"{k} (n = {int(row['n'])}, {_fmt_rp(rounded_price(row['med'], price_step))})"
            for k, row in kg.sort_values("med").iterrows()
            if k in vis_k and int(row["n"]) >= min_group
        ]
        if len(k_items) >= 2:
            sec_parts.append("Keamanan: " + " -> ".join(k_items) + ".")
    if "lahan_parkir" in d.columns:
        pg = d.groupby("lahan_parkir", dropna=True)["harga_bulanan_norm"].agg(n="size", med="median")
        vis_p = visible_group_keys(pg["n"].to_dict(), public_total)
        p_items = [
            f"{k} (n = {int(row['n'])}, {_fmt_rp(rounded_price(row['med'], price_step))})"
            for k, row in pg.sort_values("med").iterrows()
            if k in vis_p and int(row["n"]) >= min_group
        ]
        if len(p_items) >= 2:
            sec_parts.append("Lahan parkir: " + " -> ".join(p_items) + ".")
    if "aturan_jam_malam_masuk" in d.columns:
        jg = d.groupby("aturan_jam_malam_masuk", dropna=True)["harga_bulanan_norm"].agg(n="size", med="median")
        vis_j = visible_group_keys(jg["n"].to_dict(), public_total)
        j_items = [
            f"{k} (n = {int(row['n'])}, {_fmt_rp(rounded_price(row['med'], price_step))})"
            for k, row in jg.sort_values("med").iterrows()
            if k in vis_j and int(row["n"]) >= min_group
        ]
        if len(j_items) >= 2:
            sec_parts.append("Jam malam: " + " vs ".join(j_items) + ".")
    if sec_parts:
        findings.append(
            {
                "title": "3. Pola Tarif menurut Keamanan, Parkir, dan Aturan Jam Malam (#47)",
                "evidence": " ".join(sec_parts),
            }
        )

    # 4. Aksesibilitas Jalan Raya & Jarak Tujuan Utama (#43, #30) — complement-protected against public_total
    dist_parts: list[str] = []
    road_col = next((c for c in ("jarak_jalan_raya_m", "jarak_ke_jalan_raya_m") if c in d.columns), None)
    if road_col:
        sp_road = _spearman_rho(d[road_col], d["harga_bulanan_norm"])
        if sp_road is not None and _safe_missing_complement(sp_road[1], public_total, min_group):
            dist_parts.append(
                f"Jarak ke jalan raya utama menunjukkan korelasi Spearman rho = {sp_road[0]:.4f} "
                f"(n = {sp_road[1]}) terhadap tarif bulanan."
            )
    if "jarak_ke_kampus_kantor_sekolah_terdekat_km" in d.columns:
        dist_km = pd.to_numeric(d["jarak_ke_kampus_kantor_sekolah_terdekat_km"], errors="coerce")
        valid_dk = d.loc[dist_km.notna() & dist_km.ge(0)].copy()
        if len(valid_dk) >= min_group:
            tiers = pd.cut(
                dist_km.loc[valid_dk.index],
                [-0.000001, 0.5, 1.0, 3.0, float("inf")],
                labels=["<=0,5 km", "0,5–1 km", "1–3 km", ">3 km"],
            )
            tg = (
                valid_dk.assign(_t=tiers)
                .groupby("_t", observed=True)["harga_bulanan_norm"]
                .agg(n="size", med="median")
            )
            vis_t = visible_group_keys(tg["n"].to_dict(), public_total)
            t_items = [
                f"{lbl} (n = {int(row['n'])}, {_fmt_rp(rounded_price(row['med'], price_step))})"
                for lbl, row in tg.iterrows()
                if lbl in vis_t and int(row["n"]) >= min_group
            ]
            if t_items:
                dist_parts.append("Median bulat menurut jarak tujuan utama: " + ", ".join(t_items) + ".")
    if dist_parts:
        findings.append(
            {
                "title": "4. Asosiasi Aksesibilitas Jalan Raya dan Jarak Tujuan Utama dengan Tarif (#43, #30)",
                "evidence": " ".join(dist_parts),
            }
        )

    # 5. Pembanding Harga Wajar Manifest (#22, #112)
    med_all = _fmt_rp(rounded_price(d["harga_bulanan_norm"].median(), price_step))
    findings.append(
        {
            "title": f"{len(findings) + 1}. Pembanding Harga Wajar Mengacu Model Manifest Aktif (#22, #112)",
            "evidence": (
                f"Pada kohort aktif (n = {public_total}, median bulat {med_all}), evaluasi kewajaran harga "
                "menggunakan model produksi aktif dari manifest (Gradient Boosting (Tuned)) dengan "
                "toleransi operasional ±6,00% inklusif sebagai estimasi pembanding, bukan standar pasar resmi."
            ),
        }
    )

    return {
        "snapshot_sha256": snap_hash,
        "n_observations": public_total,
        "key_findings": findings,
        "recommendations": {
            "untuk_penyewa": [
                "Bandingkan tarif yang ditawarkan dengan kelompok luas kamar, fasilitas (KM dalam, Wi-Fi, keamanan), dan zona lokasi yang cukup terwakili (n >= 10) sebelum memutuskan sewa.",
                "Gunakan Kalkulator Prediksi (Tab 7) dan Evaluasi Kewajaran Harga ±6,00% inklusif (Tab 8) sebagai referensi awal, lalu tetap verifikasi kondisi fisik kamar dan aturan kos secara langsung.",
            ],
            "untuk_pemilik_kos": [
                "Gunakan pola asosiasi fasilitas dan Simulator Upgrade (Tab 8) untuk melihat perubahan estimasi kondisional model; selisih median kelompok bukan jaminan kenaikan tarif atau pengembalian investasi pasti.",
                "Sesuaikan penetapan tarif dengan kelengkapan fasilitas, kualitas keamanan/parkir, kondisi bangunan, serta daya saing kos sekitar.",
            ],
        },
        "limitations": limitations,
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

    public_total = int(len(rows))
    d = _valid_price_frame(rows)
    n_valid = int(len(d))
    narrative = build_public_storytelling_narrative(rows, min_group=min_group, price_step=price_step)
    valid_cohort_safe = _safe_missing_complement(n_valid, public_total, min_group)

    out: dict = {
        "contract_status": "finalized_dynamic_snapshot_bound",
        "snapshot_sha256": narrative["snapshot_sha256"],
        "privacy_mode": "aggregate_public",
        "n_observations": public_total if valid_cohort_safe else None,
        "median_rp": rounded_price(d["harga_bulanan_norm"].median(), price_step)
        if valid_cohort_safe
        else None,
        "mean_rp": rounded_price(d["harga_bulanan_norm"].mean(), price_step)
        if valid_cohort_safe
        else None,
        "min_group_n": int(min_group),
        "price_round_step_rp": int(price_step),
        "districts": [],
        "facility_comparisons": [],
        "distance_comparisons": [],
        "diagnostics": diagnostic_artifacts_summary(
            rows,
            snapshot_sha256=narrative["snapshot_sha256"],
            min_group=min_group,
            price_step=price_step,
        ),
        "limitations": narrative["limitations"],
    }

    if not valid_cohort_safe:
        return out

    if "kecamatan" in d.columns:
        g = (
            d.groupby("kecamatan", dropna=True)["harga_bulanan_norm"]
            .agg(n="size", median_rp="median")
            .sort_values("median_rp", ascending=False)
        )
        visible = visible_group_keys(g["n"].to_dict(), public_total)
        out["districts"] = [
            {
                "kecamatan": str(kec),
                "n": int(row["n"]),
                "median_rp": rounded_price(row["median_rp"], price_step),
            }
            for kec, row in g.iterrows()
            if kec in visible and int(row["n"]) >= min_group
        ]

    for col, label in FACILITY_LABELS.items():
        if col not in d.columns:
            continue
        flag = pd.to_numeric(d[col], errors="coerce")
        g0 = d.loc[flag.eq(0), "harga_bulanan_norm"]
        g1 = d.loc[flag.eq(1), "harga_bulanan_norm"]
        vis_pair = visible_group_keys({"without": int(len(g0)), "with": int(len(g1))}, public_total)
        if vis_pair == {"without", "with"} and min(len(g0), len(g1)) >= min_group:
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
            visible_tiers = visible_group_keys(tg["n"].to_dict(), public_total)
            out["distance_comparisons"] = [
                {
                    "tier": str(tier),
                    "n": int(row["n"]),
                    "median_rp": rounded_price(row["median_rp"], price_step),
                }
                for tier, row in tg.iterrows()
                if tier in visible_tiers and int(row["n"]) >= min_group
            ]

    return out
