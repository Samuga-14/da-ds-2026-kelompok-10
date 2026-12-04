"""Generate reproducible data-quality visualizations for the Toba Kost survey."""

from __future__ import annotations

import re
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import FuncFormatter, LogLocator

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from etl.normalize_survey import normalize_survey

FIGURE_DIR = PROJECT_ROOT / "reports" / "figures" / "survey-quality"
PALETTE = {
    "navy": "#16324F",
    "blue": "#4776A8",
    "teal": "#2A9D8F",
    "amber": "#E9A23B",
    "coral": "#E76F51",
    "slate": "#738197",
    "pale": "#EAF0F6",
    "white": "#FFFFFF",
}


def _missing_counts(frame: pd.DataFrame) -> pd.Series:
    return frame.apply(
        lambda column: (
            column.isna()
            | column.astype("string").str.fullmatch(r"\s*").fillna(False)
        ).sum()
    ).astype(int)


def _short_label(value: str, limit: int = 48) -> str:
    label = re.sub(r"^\s*\d+[.)]\s*", "", str(value))
    label = " ".join(label.split())
    return label if len(label) <= limit else f"{label[:limit - 1]}…"


def _save_figure(fig, filename: str) -> Path:
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    path = FIGURE_DIR / filename
    fig.savefig(path, dpi=190, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    return path


def _plot_missingness(raw: pd.DataFrame, staging: pd.DataFrame, report: dict) -> Path:
    raw_missing = _missing_counts(raw)
    raw_missing = raw_missing[raw_missing.gt(0)].sort_values(ascending=True)
    stage_missing = {
        column: count
        for column, count in report["missing_cells_by_column"].items()
        if column != "rejection_reason" and count > 0
    }

    fig, (raw_ax, stage_ax) = plt.subplots(
        1,
        2,
        figsize=(18, max(7.5, 0.48 * max(len(raw_missing), len(stage_missing)))),
        gridspec_kw={"width_ratios": [1.65, 1]},
    )
    fig.patch.set_facecolor(PALETTE["pale"])
    for ax in (raw_ax, stage_ax):
        ax.set_facecolor(PALETTE["white"])
        ax.grid(axis="x", color=PALETTE["pale"], linewidth=1)
        ax.set_axisbelow(True)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.spines["bottom"].set_color("#D5DEE8")

    raw_pct = raw_missing / len(raw) * 100
    raw_colors = [
        PALETTE["coral"] if count == len(raw) else PALETTE["amber"]
        for count in raw_missing
    ]
    raw_ax.barh(
        [_short_label(label) for label in raw_missing.index],
        raw_pct,
        color=raw_colors,
        height=0.68,
    )
    raw_ax.set_title(
        f"Kolom sumber Google Form · {len(raw_missing)} dari {len(raw.columns)} kolom",
        loc="left",
        color=PALETTE["navy"],
        fontweight="bold",
        pad=14,
    )
    raw_ax.set_xlabel("Respons kosong (%)")
    raw_ax.set_xlim(0, 130)
    raw_ax.tick_params(axis="y", labelsize=9, length=0, pad=8)
    raw_ax.tick_params(axis="x", colors=PALETTE["slate"])
    for row, (count, pct) in enumerate(zip(raw_missing, raw_pct)):
        raw_ax.text(pct + 1.5, row, f"{count}/{len(raw)} · {pct:.1f}%", va="center", fontsize=8)

    stage_items = sorted(stage_missing.items(), key=lambda item: item[1])
    if stage_items:
        stage_counts = [count for _, count in stage_items]
        stage_labels = [column.replace("_", " ") for column, _ in stage_items]
        stage_pct = np.array(stage_counts) / len(staging) * 100
        stage_colors = [
            PALETTE["coral"] if count == len(staging) else PALETTE["amber"]
            for count in stage_counts
        ]
        stage_ax.barh(stage_labels, stage_pct, color=stage_colors, height=0.68)
        stage_ax.set_xlim(0, 130)
        for row, (count, pct) in enumerate(zip(stage_counts, stage_pct)):
            stage_ax.text(pct + 1.5, row, f"{count}/{len(staging)} · {pct:.1f}%", va="center", fontsize=8)
    else:
        stage_ax.text(0.5, 0.5, "Tidak ada nilai kosong", ha="center", va="center")
        stage_ax.set_xlim(0, 100)
    stage_ax.set_title(
        "Kolom kanonik setelah normalisasi",
        loc="left",
        color=PALETTE["navy"],
        fontweight="bold",
        pad=14,
    )
    stage_ax.set_xlabel("Baris kosong (%)")
    stage_ax.tick_params(axis="y", labelsize=9, length=0, pad=8)
    stage_ax.tick_params(axis="x", colors=PALETTE["slate"])

    fig.suptitle(
        "Kelengkapan data survei",
        x=0.06,
        y=0.99,
        ha="left",
        fontsize=20,
        fontweight="bold",
        color=PALETTE["navy"],
    )
    fig.text(
        0.06,
        0.015,
        "Merah = kolom kosong seluruhnya; amber = sebagian kosong. Kolom sumber yang kosong "
        "bisa bersifat opsional/tidak terisi, bukan otomatis respons tidak valid. "
        "`rejection_reason` tidak dihitung sebagai missing karena nilai kosong berarti tidak ada alasan reject.",
        fontsize=9,
        color=PALETTE["slate"],
    )
    fig.tight_layout(rect=(0.04, 0.06, 0.98, 0.95), w_pad=3)
    return _save_figure(fig, "01_kelengkapan_data.png")


def _plot_quality_funnel(staging: pd.DataFrame, report: dict) -> Path:
    raw_count = len(staging)
    accepted = int(staging["accepted_for_analysis"].sum())
    model_ready = int(staging["model_ready"].sum())
    rejected = raw_count - accepted

    fig, (flow_ax, flags_ax) = plt.subplots(
        1, 2, figsize=(15, 6.5), gridspec_kw={"width_ratios": [1.1, 1]}
    )
    fig.patch.set_facecolor(PALETTE["pale"])
    for ax in (flow_ax, flags_ax):
        ax.set_facecolor(PALETTE["white"])
        ax.grid(axis="y" if ax is flow_ax else "x", color=PALETTE["pale"], linewidth=1)
        ax.set_axisbelow(True)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.spines["bottom"].set_color("#D5DEE8")

    stages = [
        ("Respons mentah", raw_count, PALETTE["blue"]),
        ("Lolos validasi dasar", accepted, PALETTE["teal"]),
        ("Siap untuk baseline", model_ready, PALETTE["navy"]),
    ]
    bars = flow_ax.bar(
        [stage[0] for stage in stages],
        [stage[1] for stage in stages],
        color=[stage[2] for stage in stages],
        width=0.64,
    )
    flow_ax.set_ylim(0, raw_count * 1.18)
    flow_ax.set_ylabel("Jumlah baris")
    flow_ax.set_title(
        "Alur penyaringan",
        loc="left",
        color=PALETTE["navy"],
        fontweight="bold",
        pad=14,
    )
    flow_ax.tick_params(axis="x", labelsize=9, length=0)
    flow_ax.tick_params(axis="y", colors=PALETTE["slate"])
    for bar, (_, count, _) in zip(bars, stages):
        flow_ax.text(
            bar.get_x() + bar.get_width() / 2,
            count + raw_count * 0.025,
            f"{count}\n{count / raw_count:.1%} dari raw",
            ha="center",
            va="bottom",
            color=PALETTE["navy"],
            fontsize=10,
            fontweight="bold",
        )

    flags = [
        ("Duplikasi logis", int(staging["duplicate_logis"].sum()), PALETTE["amber"]),
        ("Kandidat outlier harga IQR", int(staging["price_anomaly_iqr"].sum()), PALETTE["coral"]),
        ("Gagal validasi dasar", rejected, PALETTE["slate"]),
        ("Exact duplicate", int(staging["exact_duplicate"].sum()), PALETTE["blue"]),
    ]
    flags.sort(key=lambda item: item[1])
    flag_bars = flags_ax.barh(
        [flag[0] for flag in flags],
        [flag[1] for flag in flags],
        color=[flag[2] for flag in flags],
        height=0.62,
    )
    flags_ax.set_xlim(0, max(max(flag[1] for flag in flags) * 1.42, 10))
    flags_ax.set_xlabel("Baris dengan flag")
    flags_ax.set_title(
        "Flag untuk ditinjau · dapat tumpang tindih",
        loc="left",
        color=PALETTE["navy"],
        fontweight="bold",
        pad=14,
    )
    flags_ax.tick_params(axis="y", labelsize=9, length=0, pad=8)
    flags_ax.tick_params(axis="x", colors=PALETTE["slate"])
    for bar, (_, count, _) in zip(flag_bars, flags):
        flags_ax.text(count + 0.7, bar.get_y() + bar.get_height() / 2, str(count), va="center", fontweight="bold")

    fig.suptitle(
        "Dari respons survei ke subset analisis",
        x=0.06,
        y=0.99,
        ha="left",
        fontsize=20,
        fontweight="bold",
        color=PALETTE["navy"],
    )
    fig.text(
        0.06,
        0.015,
        f"{rejected} baris tidak lolos validasi dasar; {accepted - model_ready} baris lain "
        "tidak masuk subset model_ready. Flag duplikasi/outlier bisa mengenai baris yang sama, "
        "jadi jumlah flag tidak boleh dijumlahkan untuk menghitung total baris unik.",
        fontsize=9,
        color=PALETTE["slate"],
    )
    fig.tight_layout(rect=(0.04, 0.07, 0.98, 0.94), w_pad=3)
    return _save_figure(fig, "02_alur_kualitas.png")


def _plot_price_area(staging: pd.DataFrame, report: dict) -> Path:
    plot_data = staging.copy()
    plot_data["luas_kamar_m2"] = pd.to_numeric(plot_data["luas_kamar_m2"], errors="coerce")
    plot_data["harga_bulanan_norm"] = pd.to_numeric(plot_data["harga_bulanan_norm"], errors="coerce")
    plot_data = plot_data.loc[
        plot_data["accepted_for_analysis"].eq(1)
        & plot_data["luas_kamar_m2"].gt(0)
        & plot_data["harga_bulanan_norm"].gt(0)
        & np.isfinite(plot_data["luas_kamar_m2"])
        & np.isfinite(plot_data["harga_bulanan_norm"])
    ].copy()

    anomaly = plot_data["price_anomaly_iqr"].eq(1)
    fig, (ax, reject_ax) = plt.subplots(
        1, 2, figsize=(15, 7.5), gridspec_kw={"width_ratios": [1.9, 1]}
    )
    fig.patch.set_facecolor(PALETTE["pale"])
    for chart_ax in (ax, reject_ax):
        chart_ax.set_facecolor(PALETTE["white"])
        chart_ax.grid(axis="y" if chart_ax is ax else "x", color=PALETTE["pale"], linewidth=1)
        chart_ax.set_axisbelow(True)
        chart_ax.spines[["top", "right", "left"]].set_visible(False)
        chart_ax.spines["bottom"].set_color("#D5DEE8")

    for label, mask, color in [
        ("Dalam rentang IQR", ~anomaly, PALETTE["teal"]),
        ("Kandidat outlier IQR", anomaly, PALETTE["coral"]),
    ]:
        subset = plot_data.loc[mask]
        ax.scatter(
            subset["luas_kamar_m2"],
            subset["harga_bulanan_norm"],
            label=f"{label} · n={len(subset)}",
            color=color,
            marker="o",
            s=58,
            alpha=0.78,
            linewidths=0.7,
            edgecolors=PALETTE["white"],
        )

    bounds = report["price_iqr_bounds"]
    ax.axhline(bounds["lower"], color=PALETTE["coral"], linestyle="--", linewidth=1.3, alpha=0.9)
    ax.axhline(bounds["upper"], color=PALETTE["coral"], linestyle="--", linewidth=1.3, alpha=0.9)
    ax.set_yscale("log")
    ax.yaxis.set_major_locator(LogLocator(base=10))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f"Rp{value:,.0f}"))
    ax.set_xlim(left=0, right=max(10, float(plot_data["luas_kamar_m2"].max()) * 1.08))
    ax.set_xlabel("Luas kamar hasil parsing (m²)")
    ax.set_ylabel("Harga sewa setara bulanan (skala log)")
    ax.set_title(
        "Harga vs luas · baris lolos validasi dasar",
        loc="left",
        color=PALETTE["navy"],
        fontsize=14,
        fontweight="bold",
        pad=16,
    )
    ax.text(
        0.01,
        1.015,
        "Harga tahunan dinormalisasi ke bulanan. Garis putus = batas kandidat IQR.",
        transform=ax.transAxes,
        color=PALETTE["slate"],
        fontsize=9,
    )
    ax.legend(frameon=False, loc="upper right", fontsize=9)

    reasons = staging["rejection_reason"].fillna("")
    reason_labels = ["Harga/luas tidak valid", "Kos tidak beroperasi"]
    reason_counts = [
        int(reasons.str.contains("harga atau luas kamar tidak valid", regex=False).sum()),
        int(reasons.str.contains("kos tidak beroperasi", regex=False).sum()),
    ]
    reject_bars = reject_ax.barh(
        reason_labels[::-1],
        reason_counts[::-1],
        color=[PALETTE["slate"], PALETTE["amber"]],
        height=0.58,
    )
    reject_ax.set_xlim(0, max(reason_counts) * 1.45)
    reject_ax.set_xlabel("Baris dengan alasan")
    reject_ax.set_title(
        "Alasan penolakan",
        loc="left",
        color=PALETTE["navy"],
        fontsize=14,
        fontweight="bold",
        pad=16,
    )
    reject_ax.tick_params(axis="y", labelsize=9, length=0, pad=8)
    reject_ax.tick_params(axis="x", colors=PALETTE["slate"])
    for bar, count in zip(reject_bars, reason_counts[::-1]):
        reject_ax.text(count + 0.4, bar.get_y() + bar.get_height() / 2, str(count), va="center", fontweight="bold")
    rejected_unique = int(staging["accepted_for_analysis"].eq(0).sum())
    overlap = sum(reason_counts) - rejected_unique

    fig.suptitle(
        "Review kualitas harga dan data unit",
        x=0.06,
        y=0.99,
        ha="left",
        fontsize=19,
        fontweight="bold",
        color=PALETTE["navy"],
    )
    fig.text(
        0.06,
        0.015,
        f"Kandidat IQR perlu ditinjau bersama periode, lokasi, luas, dan fasilitas; "
        f"bukan bukti nilai salah. Alasan penolakan dapat tumpang tindih ({overlap} baris); "
        "nama kos/responden tidak ditampilkan.",
        fontsize=9,
        color=PALETTE["slate"],
    )
    fig.tight_layout(rect=(0.03, 0.07, 0.98, 0.94), w_pad=3)
    return _save_figure(fig, "03_review_harga_luas.png")


def _plot_floor_review(staging: pd.DataFrame) -> Path:
    floor = pd.to_numeric(staging["jumlah_lantai"], errors="coerce")
    values = sorted(float(value) for value in floor.dropna().unique())
    labels = [str(int(value)) if value.is_integer() else str(value) for value in values]
    counts = [int(floor.eq(value).sum()) for value in values]
    colors = [
        PALETTE["teal"] if value.is_integer() and int(value) in (1, 2, 3) else PALETTE["coral"]
        for value in values
    ]
    missing_count = int(floor.isna().sum())
    if missing_count:
        labels.append("Kosong")
        counts.append(missing_count)
        colors.append(PALETTE["amber"])

    fig, ax = plt.subplots(figsize=(10, 5.5))
    fig.patch.set_facecolor(PALETTE["pale"])
    ax.set_facecolor(PALETTE["white"])
    ax.grid(axis="y", color=PALETTE["pale"], linewidth=1)
    ax.set_axisbelow(True)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color("#D5DEE8")

    bars = ax.bar(labels, counts, color=colors, width=0.62)
    ax.set_ylabel("Jumlah respons")
    ax.set_xlabel("Jumlah lantai yang tercatat")
    ax.set_title(
        "Pemeriksaan nilai lantai kos",
        loc="left",
        color=PALETTE["navy"],
        fontsize=16,
        fontweight="bold",
        pad=14,
    )
    ax.tick_params(axis="x", length=0)
    ax.tick_params(axis="y", colors=PALETTE["slate"])
    ax.set_ylim(0, max(counts, default=0) * 1.2)
    for bar, count in zip(bars, counts):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            count + max(counts, default=1) * 0.025,
            f"{count} · {count / len(staging):.1%}",
            ha="center",
            va="bottom",
            color=PALETTE["navy"],
            fontweight="bold",
        )

    flagged = int(floor.notna().sum() - floor.isin([1, 2, 3]).sum())
    fig.text(
        0.08,
        0.015,
        f"Nilai 1–3 ditampilkan sebagai rentang wajar; {flagged} nilai di luar rentang perlu "
        "dikonfirmasi (mis. lantai 9 dapat benar atau salah input). Flag ini belum otomatis "
        "mengeluarkan baris dari `model_ready`.",
        fontsize=9,
        color=PALETTE["slate"],
    )
    fig.tight_layout(rect=(0.04, 0.08, 0.98, 0.94))
    return _save_figure(fig, "04_review_lantai.png")


def _plot_ac_mapping(raw: pd.DataFrame, staging: pd.DataFrame) -> tuple[Path, int]:
    source_column = next(
        column for column in raw.columns if "ada pendingin" in column.lower()
    )
    source_values = raw[source_column].fillna("").astype(str).str.strip().str.casefold()
    source_flags = source_values.map({"tidak ada": 0, "ada": 1})
    categories = ["Ada AC", "Tidak ada AC"]
    source_counts = [int(source_values.eq("ada").sum()), int(source_values.eq("tidak ada").sum())]
    canonical_counts = [
        int(staging["ac"].eq(1).sum()),
        int(staging["ac"].eq(0).sum()),
    ]
    mismatch_count = int(
        (source_flags.notna() & source_flags.ne(staging["ac"])).sum()
    )
    unrecognized_count = int(source_flags.isna().sum())

    fig, ax = plt.subplots(figsize=(10, 5.5))
    fig.patch.set_facecolor(PALETTE["pale"])
    ax.set_facecolor(PALETTE["white"])
    ax.grid(axis="y", color=PALETTE["pale"], linewidth=1)
    ax.set_axisbelow(True)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color("#D5DEE8")

    x = np.arange(len(categories))
    width = 0.34
    source_bars = ax.bar(
        x - width / 2, source_counts, width, label="Jawaban sumber", color=PALETTE["blue"]
    )
    canonical_bars = ax.bar(
        x + width / 2,
        canonical_counts,
        width,
        label="Flag kanonik",
        color=PALETTE["teal"],
    )
    ax.set_xticks(x, categories)
    ax.set_ylabel("Jumlah respons")
    ax.set_title(
        "Audit parsing fasilitas AC: sumber vs staging",
        loc="left",
        color=PALETTE["navy"],
        fontsize=15,
        fontweight="bold",
        pad=14,
    )
    ax.legend(frameon=False, loc="upper center", ncol=2)
    ax.tick_params(axis="x", length=0)
    ax.tick_params(axis="y", colors=PALETTE["slate"])
    ax.set_ylim(0, max(source_counts + canonical_counts, default=0) * 1.2)
    for bars in (source_bars, canonical_bars):
        for bar in bars:
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + len(staging) * 0.02,
                f"{int(bar.get_height())}",
                ha="center",
                color=PALETTE["navy"],
                fontweight="bold",
            )

    fig.text(
        0.08,
        0.015,
        f"Selisih klasifikasi sumber–staging: {mismatch_count} baris; "
        f"jawaban kosong/tidak dikenal: {unrecognized_count}. Jawaban “Tidak Ada” "
        "tidak boleh dihitung sebagai fasilitas tersedia.",
        fontsize=9,
        color=PALETTE["slate"],
    )
    fig.tight_layout(rect=(0.04, 0.08, 0.98, 0.94))
    return _save_figure(fig, "05_audit_parsing_ac.png"), mismatch_count


def run_quality_eda() -> dict:
    """Rebuild canonical survey data, generate figures, and return audit metrics."""
    raw_path = PROJECT_ROOT / "data" / "raw" / "data_fix.csv"
    if not raw_path.exists():
        raise FileNotFoundError(f"Dataset survei tidak ditemukan: {raw_path}")

    raw = pd.read_csv(raw_path)
    staging, report = normalize_survey(raw_path)
    figures = [
        _plot_missingness(raw, staging, report),
        _plot_quality_funnel(staging, report),
        _plot_price_area(staging, report),
        _plot_floor_review(staging),
    ]
    ac_figure, ac_mismatches = _plot_ac_mapping(raw, staging)
    figures.append(ac_figure)

    raw_missing = _missing_counts(raw)
    floor = pd.to_numeric(staging["jumlah_lantai"], errors="coerce")
    source_ac_column = next(
        column for column in raw.columns if "ada pendingin" in column.lower()
    )
    source_ac = raw[source_ac_column].fillna("").astype(str).str.strip().str.casefold()
    metrics = {
        "dataset_version": "survey_clean_v1",
        "raw_rows": len(raw),
        "raw_columns": len(raw.columns),
        "raw_fields_with_missing": int(raw_missing.gt(0).sum()),
        "raw_all_blank_fields": int(raw_missing.eq(len(raw)).sum()),
        "accepted_for_analysis": int(staging["accepted_for_analysis"].sum()),
        "model_ready": int(staging["model_ready"].sum()),
        "exact_duplicates": int(staging["exact_duplicate"].sum()),
        "logical_duplicate_rows": int(staging["duplicate_logis"].sum()),
        "price_iqr_candidates": int(staging["price_anomaly_iqr"].sum()),
        "price_iqr_bounds": report["price_iqr_bounds"],
        "missing_cells_by_column": report["missing_cells_by_column"],
        "floor_values_needing_review": int(floor.notna().sum() - floor.isin([1, 2, 3]).sum()),
        "missing_floor_values": int(floor.isna().sum()),
        "ac_source_yes": int(source_ac.eq("ada").sum()),
        "ac_source_no": int(source_ac.eq("tidak ada").sum()),
        "ac_mapping_mismatches": ac_mismatches,
        "figures": [str(path) for path in figures],
    }
    return metrics


if __name__ == "__main__":
    result = run_quality_eda()
    print(pd.Series(result).drop(labels=["figures"]).to_string())
    print("Figures:")
    print("\n".join(result["figures"]))
