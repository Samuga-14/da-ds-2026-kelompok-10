"""Generate reproducible data-quality visualizations for the Toba Kost survey."""

from __future__ import annotations

import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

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


def _save_interactive_figure(fig, filename: str) -> Path:
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    path = FIGURE_DIR / filename
    fig.write_html(
        path,
        full_html=True,
        include_plotlyjs="cdn",
        config={"responsive": True, "displaylogo": False},
    )
    return path


def _style_report_figure(fig, title: str, footnote: str, height: int, margin: dict) -> None:
    fig.update_layout(
        template="plotly_white",
        title={"text": title, "x": 0.03, "xanchor": "left", "font": {"size": 20, "color": PALETTE["navy"]}},
        height=height,
        margin=margin,
        paper_bgcolor=PALETTE["pale"],
        plot_bgcolor=PALETTE["white"],
        font={"family": "Arial, sans-serif", "color": PALETTE["navy"], "size": 12},
        hoverlabel={"bgcolor": PALETTE["white"]},
    )
    if footnote:
        fig.add_annotation(
            x=0.02,
            y=-0.16,
            xref="paper",
            yref="paper",
            xanchor="left",
            yanchor="top",
            text=footnote,
            showarrow=False,
            align="left",
            font={"size": 10, "color": PALETTE["slate"]},
        )


def _plot_missingness(raw: pd.DataFrame, staging: pd.DataFrame, report: dict) -> Path:
    raw_missing = _missing_counts(raw)
    raw_missing = raw_missing[raw_missing.gt(0)].sort_values(ascending=True)
    stage_missing = {
        column: count
        for column, count in report["missing_cells_by_column"].items()
        if column != "rejection_reason" and count > 0
    }

    raw_labels = [_short_label(label) for label in raw_missing.index]
    raw_counts = raw_missing.astype(int).tolist()
    raw_percentages = (raw_missing / len(raw) * 100).tolist()
    stage_items = sorted(stage_missing.items(), key=lambda item: item[1])
    stage_labels = [column.replace("_", " ") for column, _ in stage_items]
    stage_counts = [int(count) for _, count in stage_items]
    stage_percentages = [count / len(staging) * 100 for count in stage_counts]
    fig = make_subplots(
        rows=1,
        cols=2,
        column_widths=[0.62, 0.38],
        horizontal_spacing=0.14,
        subplot_titles=[
            f"Kolom sumber Google Form · {len(raw_missing)} dari {len(raw.columns)} kolom",
            "Kolom kanonik setelah normalisasi",
        ],
    )
    raw_colors = [
        PALETTE["coral"] if count == len(raw) else PALETTE["amber"]
        for count in raw_counts
    ]
    fig.add_trace(
        go.Bar(
            x=raw_percentages,
            y=raw_labels,
            orientation="h",
            marker={"color": raw_colors},
            text=[f"{count}/{len(raw)} · {percent:.1f}%" for count, percent in zip(raw_counts, raw_percentages)],
            textposition="outside",
            cliponaxis=False,
            customdata=list(zip(raw_counts, raw_missing.index.astype(str))),
            hovertemplate="<b>%{customdata[1]}</b><br>Respons kosong: %{customdata[0]} dari "
            + str(len(raw))
            + "<br>Persentase: %{x:.1f}%<extra></extra>",
            name="Kolom sumber",
        ),
        row=1,
        col=1,
    )
    if stage_items:
        stage_colors = [
            PALETTE["coral"] if count == len(staging) else PALETTE["amber"]
            for count in stage_counts
        ]
        fig.add_trace(
            go.Bar(
                x=stage_percentages,
                y=stage_labels,
                orientation="h",
                marker={"color": stage_colors},
                text=[f"{count}/{len(staging)} · {percent:.1f}%" for count, percent in zip(stage_counts, stage_percentages)],
                textposition="outside",
                cliponaxis=False,
                customdata=list(zip(stage_counts, [column for column, _ in stage_items])),
                hovertemplate="<b>%{customdata[1]}</b><br>Baris kosong: %{customdata[0]} dari "
                + str(len(staging))
                + "<br>Persentase: %{x:.1f}%<extra></extra>",
                name="Kolom kanonik",
            ),
            row=1,
            col=2,
        )
    else:
        fig.add_annotation(
            x=0.82,
            y=0.5,
            xref="paper",
            yref="paper",
            text="Tidak ada nilai kosong",
            showarrow=False,
        )
    height = max(700, 24 * max(len(raw_labels), len(stage_labels), 1) + 230)
    _style_report_figure(
        fig,
        "Kelengkapan data survei",
        "Merah = kolom kosong seluruhnya; amber = sebagian kosong. Kolom sumber kosong bisa bersifat opsional/tidak terisi, bukan otomatis respons tidak valid. `rejection_reason` tidak dihitung sebagai missing karena kosong berarti tidak ada alasan reject.",
        height,
        {"l": 190, "r": 130, "t": 125, "b": 145},
    )
    fig.update_xaxes(title_text="Persentase kosong (%)", range=[0, 130], gridcolor=PALETTE["pale"])
    fig.update_yaxes(showgrid=False, automargin=True)
    return _save_interactive_figure(fig, "01_kelengkapan_data.html")


def _plot_quality_funnel(raw: pd.DataFrame, staging: pd.DataFrame, report: dict) -> Path:
    raw_count = len(raw)
    staging_count = len(staging)
    accepted = int(staging["accepted_for_analysis"].sum())
    model_ready = int(staging["model_ready"].sum())
    rejected = staging_count - accepted
    cleaning_actions = report["logical_cleaning_actions"]

    stages = [
        ("Respons sumber", raw_count, PALETTE["blue"]),
        ("Lolos normalisasi", staging_count, PALETTE["navy"]),
        ("Lolos validasi dasar", accepted, PALETTE["teal"]),
        ("Siap untuk baseline", model_ready, PALETTE["navy"]),
    ]
    flags = [
        ("Duplikasi logis dikeluarkan", int(cleaning_actions["dropped_kos_duplicate_rows"]), PALETTE["amber"]),
        ("Kandidat outlier harga IQR", int(staging["price_anomaly_iqr"].sum()), PALETTE["coral"]),
        ("Gagal validasi dasar", rejected, PALETTE["slate"]),
        ("Exact duplicate", int(report["exact_duplicates"]), PALETTE["blue"]),
    ]
    flags.sort(key=lambda item: item[1])
    fig = make_subplots(
        rows=1,
        cols=2,
        column_widths=[0.52, 0.48],
        horizontal_spacing=0.16,
        subplot_titles=["Alur penyaringan", "Flag untuk ditinjau · dapat tumpang tindih"],
    )
    fig.add_trace(
        go.Bar(
            x=[stage[0] for stage in stages],
            y=[stage[1] for stage in stages],
            marker={"color": [stage[2] for stage in stages]},
            text=[f"{stage[1]}<br>{stage[1] / raw_count:.1%} dari sumber" if raw_count else "0" for stage in stages],
            textposition="outside",
            cliponaxis=False,
            customdata=[stage[1] for stage in stages],
            hovertemplate="<b>%{x}</b><br>Jumlah baris: %{y}<br>Proporsi dari sumber: %{text}<extra></extra>",
            name="Tahap",
        ),
        row=1,
        col=1,
    )
    fig.add_trace(
        go.Bar(
            x=[flag[1] for flag in flags],
            y=[flag[0] for flag in flags],
            orientation="h",
            marker={"color": [flag[2] for flag in flags]},
            text=[str(flag[1]) for flag in flags],
            textposition="outside",
            cliponaxis=False,
            hovertemplate="<b>%{y}</b><br>Baris dengan flag: %{x}<extra></extra>",
            name="Flag audit",
        ),
        row=1,
        col=2,
    )
    _style_report_figure(
        fig,
        "Dari respons survei ke subset analisis",
        f"{raw_count - staging_count} respons tidak masuk staging saat pembersihan awal; {rejected} baris staging gagal validasi dasar; {accepted - model_ready} baris validasi dasar tidak masuk subset model_ready. Flag bisa tumpang tindih, jadi jangan dijumlahkan sebagai total baris unik.",
        620,
        {"l": 65, "r": 90, "t": 120, "b": 135},
    )
    fig.update_yaxes(title_text="Jumlah baris", range=[0, max(raw_count * 1.18, 1)], gridcolor=PALETTE["pale"], row=1, col=1)
    fig.update_xaxes(title_text="Baris dengan flag", range=[0, max(max(flag[1] for flag in flags) * 1.42, 10)], gridcolor=PALETTE["pale"], row=1, col=2)
    fig.update_yaxes(autorange="reversed", showgrid=False, row=1, col=2)
    return _save_interactive_figure(fig, "02_alur_kualitas.html")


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
    fig = make_subplots(
        rows=1,
        cols=2,
        column_widths=[0.66, 0.34],
        horizontal_spacing=0.16,
        subplot_titles=[
            "Harga vs luas · baris lolos validasi dasar",
            "Alasan penolakan",
        ],
    )
    for label, mask, color in [
        ("Dalam rentang IQR", ~anomaly, PALETTE["teal"]),
        ("Kandidat outlier IQR", anomaly, PALETTE["coral"]),
    ]:
        subset = plot_data.loc[mask]
        fig.add_trace(
            go.Scatter(
                x=subset["luas_kamar_m2"],
                y=subset["harga_bulanan_norm"],
                mode="markers",
                name=f"{label} · n={len(subset)}",
                marker={"color": color, "size": 9, "opacity": 0.78, "line": {"color": PALETTE["white"], "width": 1}},
                hovertemplate="Luas kamar: %{x:.1f} m²<br>Tarif bulanan: Rp %{y:,.0f}<extra>%{fullData.name}</extra>",
            ),
            row=1,
            col=1,
        )

    bounds = report["price_iqr_bounds"]
    for bound in (bounds["lower"], bounds["upper"]):
        fig.add_hline(y=bound, line_dash="dash", line_color=PALETTE["coral"], opacity=0.9, row=1, col=1)

    reasons = staging["rejection_reason"].fillna("")
    reason_labels = ["Harga/luas tidak valid", "Kos tidak beroperasi"]
    reason_counts = [
        int(reasons.str.contains("harga atau luas kamar tidak valid", regex=False).sum()),
        int(reasons.str.contains("kos tidak beroperasi", regex=False).sum()),
    ]
    ordered_reasons = list(zip(reason_labels[::-1], reason_counts[::-1], [PALETTE["slate"], PALETTE["amber"]]))
    fig.add_trace(
        go.Bar(
            x=[item[1] for item in ordered_reasons],
            y=[item[0] for item in ordered_reasons],
            orientation="h",
            marker={"color": [item[2] for item in ordered_reasons]},
            text=[str(item[1]) for item in ordered_reasons],
            textposition="outside",
            cliponaxis=False,
            hovertemplate="<b>%{y}</b><br>Baris dengan alasan: %{x}<extra></extra>",
            name="Alasan",
        ),
        row=1,
        col=2,
    )
    rejected_unique = int(staging["accepted_for_analysis"].eq(0).sum())
    overlap = sum(reason_counts) - rejected_unique

    _style_report_figure(
        fig,
        "Review kualitas harga dan data unit",
        f"Harga tahunan dinormalisasi ke bulanan. Garis putus = batas kandidat IQR. Kandidat perlu ditinjau bersama periode, lokasi, luas, dan fasilitas; bukan bukti nilai salah. Alasan penolakan dapat tumpang tindih ({overlap} baris); nama kos/responden tidak ditampilkan.",
        720,
        {"l": 80, "r": 75, "t": 125, "b": 135},
    )
    fig.update_xaxes(title_text="Luas kamar hasil parsing (m²)", range=[0, max(10, float(plot_data["luas_kamar_m2"].max()) * 1.08)], gridcolor=PALETTE["pale"], row=1, col=1)
    fig.update_yaxes(title_text="Harga sewa setara bulanan (skala log)", type="log", tickprefix="Rp ", tickformat=",.0f", gridcolor=PALETTE["pale"], row=1, col=1)
    fig.update_xaxes(title_text="Baris dengan alasan", range=[0, max(max(reason_counts) * 1.45, 1)], gridcolor=PALETTE["pale"], row=1, col=2)
    fig.update_yaxes(autorange="reversed", showgrid=False, automargin=True, row=1, col=2)
    fig.update_layout(legend={"orientation": "h", "x": 0.02, "y": 1.01, "xanchor": "left", "yanchor": "bottom"})
    return _save_interactive_figure(fig, "03_review_harga_luas.html")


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

    flagged = int(floor.notna().sum() - floor.isin([1, 2, 3]).sum())
    percentages = [count / len(staging) * 100 if len(staging) else 0 for count in counts]
    fig = go.Figure(
        go.Bar(
            x=labels,
            y=counts,
            marker={"color": colors},
            text=[f"{count} · {percent:.1f}%" for count, percent in zip(counts, percentages)],
            textposition="outside",
            cliponaxis=False,
            customdata=percentages,
            hovertemplate="<b>%{x}</b><br>Jumlah respons: %{y}<br>Persentase: %{customdata:.1f}%<extra></extra>",
            name="Jumlah respons",
        )
    )
    _style_report_figure(
        fig,
        "Pemeriksaan nilai lantai kos",
        f"Nilai 1–3 ditampilkan sebagai rentang wajar; {flagged} nilai di luar rentang perlu dikonfirmasi (mis. lantai 9 dapat benar atau salah input). Flag ini belum otomatis mengeluarkan baris dari `model_ready`.",
        540,
        {"l": 85, "r": 35, "t": 90, "b": 125},
    )
    fig.update_xaxes(title_text="Jumlah lantai yang tercatat", showgrid=False)
    fig.update_yaxes(title_text="Jumlah respons", range=[0, max(max(counts, default=0) * 1.2, 1)], gridcolor=PALETTE["pale"])
    return _save_interactive_figure(fig, "04_review_lantai.html")


def _plot_ac_mapping(raw: pd.DataFrame, staging: pd.DataFrame) -> Path:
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
    unrecognized_count = int(source_flags.isna().sum())

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=categories,
            y=source_counts,
            name="Jawaban sumber",
            marker={"color": PALETTE["blue"]},
            text=source_counts,
            textposition="outside",
            hovertemplate="<b>%{x}</b><br>Jawaban sumber: %{y}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Bar(
            x=categories,
            y=canonical_counts,
            name="Flag kanonik",
            marker={"color": PALETTE["teal"]},
            text=canonical_counts,
            textposition="outside",
            hovertemplate="<b>%{x}</b><br>Flag kanonik: %{y}<extra></extra>",
        )
    )
    _style_report_figure(
        fig,
        "Audit parsing fasilitas AC: sumber vs staging",
        f"Jumlah respons sumber ({len(raw)}) dan staging ({len(staging)}) berbeda karena sebagian respons tidak masuk staging. Jawaban kosong/tidak dikenal: {unrecognized_count}. Jawaban “Tidak Ada” tidak boleh dihitung sebagai fasilitas tersedia.",
        540,
        {"l": 80, "r": 35, "t": 90, "b": 125},
    )
    fig.update_layout(barmode="group", legend={"orientation": "h", "x": 0.5, "xanchor": "center", "y": 1.02})
    fig.update_xaxes(title_text="Kategori AC", showgrid=False)
    fig.update_yaxes(title_text="Jumlah respons", range=[0, max(source_counts + canonical_counts, default=0) * 1.2], gridcolor=PALETTE["pale"])
    return _save_interactive_figure(fig, "05_audit_parsing_ac.html")


def run_quality_eda() -> dict:
    """Rebuild canonical survey data, generate interactive figures, and return audit metrics."""
    preferred_raw = PROJECT_ROOT / "data" / "raw" / "SurveyKosTobaNew.csv"
    legacy_raw = PROJECT_ROOT / "data" / "raw" / "data_fix.csv"
    raw_path = preferred_raw if preferred_raw.exists() else legacy_raw
    if not raw_path.exists():
        raise FileNotFoundError(f"Dataset survei tidak ditemukan: {raw_path}")

    raw = pd.read_csv(raw_path)
    staging, report = normalize_survey(raw_path)
    figures = [
        _plot_missingness(raw, staging, report),
        _plot_quality_funnel(raw, staging, report),
        _plot_price_area(staging, report),
        _plot_floor_review(staging),
    ]
    figures.append(_plot_ac_mapping(raw, staging))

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
        "figures": [str(path) for path in figures],
    }
    return metrics


if __name__ == "__main__":
    result = run_quality_eda()
    print(pd.Series(result).drop(labels=["figures"]).to_string())
    print("Interactive charts:")
    print("\n".join(result["figures"]))
