"""
Issue #30 (#20-B): Reproducible analysis of meter-based accessibility (`jarak_*_m`)
and distance classifications (`klasifikasi_jarak_*`) against monthly kos prices.

Generates:
- Interactive Plotly HTML charts (`01_korelasi_spearman_7_jarak_meter.html`,
  `02_tarif_berdasarkan_klasifikasi_jarak.html`) linked from `docs/analisis-jarak-aksesibilitas.md`
- Static PNG snapshots (`01_korelasi_spearman_7_jarak_meter.png`,
  `02_tarif_berdasarkan_klasifikasi_jarak.png`) for dashboard & scientific manuscript assets
- Structured summary `reports/figures/issue-30/ringkasan_jarak_meter.json`
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from matplotlib.ticker import FuncFormatter
from plotly.subplots import make_subplots
from scipy.stats import spearmanr


BASE_DIR = Path(__file__).resolve().parents[1]
STAGING_PATH = BASE_DIR / "data" / "staging" / "survey_clean_v1.csv"
QUALITY_PATH = BASE_DIR / "data" / "quality" / "survey_quality_v1.json"
FIG_DIR = BASE_DIR / "reports" / "figures" / "issue-30"
DOC_PATH = BASE_DIR / "docs" / "analisis-jarak-aksesibilitas.md"
JSON_PATH = FIG_DIR / "ringkasan_jarak_meter.json"
TARGET = "harga_bulanan_norm"
EXPECTED_COUNT_IN_EXISTING_REPORT = 581

DISTANCE_SPECS = [
    ("jarak_jalan_raya_m", "klasifikasi_jarak_jalan_raya", "Jalan raya utama"),
    ("jarak_tempat_ibadah_m", "klasifikasi_jarak_tempat_ibadah", "Tempat ibadah"),
    (
        "jarak_kampus_sekolah_tempatkerja_m",
        "klasifikasi_jarak_kampus_sekolah_tempatkerja",
        "Kampus / sekolah / tempat kerja",
    ),
    ("jarak_laundry_m", "klasifikasi_jarak_laundry", "Laundry"),
    ("jarak_pusat_kota_m", "klasifikasi_jarak_pusat_kota", "Pusat kota"),
    ("jarak_pasar_minimarket_m", "klasifikasi_jarak_pasar_minimarket", "Pasar / minimarket"),
    (
        "jarak_fasilitas_kesehatan_m",
        "klasifikasi_jarak_fasilitas_kesehatan",
        "Fasilitas kesehatan",
    ),
]

TIER_ORDER = [
    "Sangat Dekat (<= 500 m)",
    "Dekat (501 - 1000 m)",
    "Sedang (1001 - 3000 m)",
    "Jauh (> 3000 m)",
]
TIER_SHORT_LABELS = {
    "Sangat Dekat (<= 500 m)": "Sangat dekat",
    "Dekat (501 - 1000 m)": "Dekat",
    "Sedang (1001 - 3000 m)": "Sedang",
    "Jauh (> 3000 m)": "Jauh",
}
COLORS = ["#245A81", "#2A9D8F", "#E9A23B", "#8E6C9F", "#D66B5D", "#5C7C4F", "#64748B"]


def _round_or_none(value: object, digits: int = 2) -> float | None:
    if value is None or pd.isna(value) or not np.isfinite(float(value)):
        return None
    return round(float(value), digits)


def _clean_numeric(
    values: pd.Series, *, minimum: float, include_minimum: bool
) -> tuple[pd.Series, dict[str, int]]:
    numeric = pd.to_numeric(values, errors="coerce").astype(float)
    finite = pd.Series(
        np.isfinite(numeric.to_numpy(dtype=float)), index=values.index
    )
    blank = values.isna() | values.astype("string").str.strip().eq("").fillna(False)
    outside_domain = numeric.lt(minimum) if include_minimum else numeric.le(minimum)
    valid = finite & ~outside_domain
    invalid = ~blank & ~valid
    return numeric.where(valid), {
        "missing_n": int(blank.sum()),
        "invalid_n": int(invalid.sum()),
        "valid_n": int(valid.sum()),
    }


def _describe(values: pd.Series) -> dict[str, int | float | None]:
    finite = values.dropna()
    if finite.empty:
        return {
            "n": 0,
            "median": None,
            "mean": None,
            "std": None,
            "q1": None,
            "q3": None,
            "min": None,
            "max": None,
        }
    return {
        "n": int(finite.count()),
        "median": _round_or_none(finite.median()),
        "mean": _round_or_none(finite.mean()),
        "std": _round_or_none(finite.std()),
        "q1": _round_or_none(finite.quantile(0.25)),
        "q3": _round_or_none(finite.quantile(0.75)),
        "min": _round_or_none(finite.min()),
        "max": _round_or_none(finite.max()),
    }


def interpret_spearman(rho: float | None, p_value: float | None) -> str:
    if rho is None:
        return "Korelasi tidak dapat dihitung dari pasangan data yang tersedia."
    magnitude = abs(rho)
    if magnitude < 0.10:
        strength = "sangat lemah"
    elif magnitude < 0.30:
        strength = "lemah"
    elif magnitude < 0.50:
        strength = "sedang"
    else:
        strength = "kuat"

    if magnitude < 0.05:
        direction = "tidak menunjukkan pola monotonik yang berarti"
    elif rho < 0:
        direction = (
            "jarak yang lebih jauh cenderung terkait dengan tarif lebih rendah "
            "(atau jarak lebih dekat dengan tarif lebih tinggi)"
        )
    else:
        direction = "jarak yang lebih jauh cenderung terkait dengan tarif lebih tinggi"
    significance = (
        "signifikan secara statistik pada ambang 0,05 (p belum dikoreksi)"
        if p_value is not None and p_value < 0.05
        else "tidak signifikan pada ambang 0,05"
    )
    return f"Korelasi {strength}; {direction}; {significance}."


def _correlation_record(
    frame: pd.DataFrame,
    distance_column: str,
    label: str,
) -> dict[str, int | float | str | bool | None]:
    pairs = frame[[distance_column, TARGET]].dropna()
    if len(pairs) < 2 or pairs[distance_column].nunique() < 2 or pairs[TARGET].nunique() < 2:
        rho = p_value = raw_rho = None
    else:
        result = spearmanr(pairs[distance_column], pairs[TARGET])
        raw_rho = float(result.statistic)
        p_value = float(result.pvalue)
        rho = _round_or_none(raw_rho, 4)
    return {
        "distance_column": distance_column,
        "label": label,
        "n": int(len(pairs)),
        "distance_median_m": _round_or_none(pairs[distance_column].median()),
        "spearman_rho": rho,
        "p_value": p_value,
        "p_value_significant_0_05_unadjusted": (
            bool(p_value < 0.05) if p_value is not None else None
        ),
        "interpretation": interpret_spearman(raw_rho, p_value),
    }


def _tier_table(frame: pd.DataFrame, class_column: str) -> list[dict[str, object]]:
    grouped = frame.loc[
        frame[class_column].isin(TIER_ORDER) & frame[TARGET].notna(),
        [class_column, TARGET],
    ]
    rows = []
    for tier in TIER_ORDER:
        values = grouped.loc[grouped[class_column].eq(tier), TARGET]
        rows.append({"classification": tier, **_describe(values)})
    return rows


def _render_correlation_figures(correlations: list[dict[str, object]], n_valid: int) -> tuple[Path, Path]:
    plot_rows = [row for row in correlations if row["spearman_rho"] is not None]
    plot_rows.sort(key=lambda row: float(row["spearman_rho"]))
    labels = [str(row["label"]) for row in plot_rows]
    values = [float(row["spearman_rho"]) for row in plot_rows]
    p_values = [float(row["p_value"] or 1.0) for row in plot_rows]
    medians = [float(row["distance_median_m"] or 0.0) for row in plot_rows]

    # 1. Static PNG figure
    colors_png = ["#C65353" if value < 0 else "#2D779E" for value in values]
    fig_png, ax = plt.subplots(figsize=(10.5, 6.2))
    bars = ax.barh(labels, values, color=colors_png, height=0.64, edgecolor="#263746")
    ax.axvline(0, color="#263746", linewidth=1)
    limit = max(0.15, max((abs(value) for value in values), default=0) + 0.10)
    ax.set_xlim(-limit, limit)
    ax.set_xlabel("Korelasi peringkat Spearman (ρ) dengan tarif bulanan")
    ax.set_title(
        f"Hubungan tujuh jarak (meter) dengan tarif sewa kos (n valid = {n_valid})",
        fontweight="bold",
        pad=14,
    )
    ax.grid(axis="x", linestyle="--", alpha=0.35)
    ax.set_axisbelow(True)
    for bar, value in zip(bars, values):
        offset = 0.012 if value >= 0 else -0.012
        ax.text(
            value + offset,
            bar.get_y() + bar.get_height() / 2,
            f"{value:+.3f}",
            va="center",
            ha="left" if value >= 0 else "right",
            fontsize=9,
            fontweight="bold",
        )
    fig_png.tight_layout()
    png_path = FIG_DIR / "01_korelasi_spearman_7_jarak_meter.png"
    fig_png.savefig(png_path, dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig_png)

    # 2. Interactive Plotly HTML figure
    colors_html = ["#c0392b" if value < 0 else "#2980b9" for value in values]
    fig_html = go.Figure(
        go.Bar(
            x=values,
            y=labels,
            orientation="h",
            marker={"color": colors_html, "line": {"color": "#2c3e50", "width": 1}},
            text=[f"{value:+.4f}" for value in values],
            textposition="outside",
            cliponaxis=False,
            customdata=np.column_stack((p_values, medians)) if plot_rows else None,
            hovertemplate="<b>%{y}</b><br>Spearman ρ: %{x:.4f}<br>p-value: %{customdata[0]:.4g}<br>Median jarak: %{customdata[1]:,.0f} m<extra></extra>",
            name="Spearman ρ",
        )
    )
    fig_html.add_vline(x=0, line_color="#2c3e50", line_width=1)
    fig_html.update_layout(
        template="plotly_white",
        title=f"Korelasi 7 Variabel Jarak (Satuan Meter) vs Harga Sewa Kos (n = {n_valid} Unit Valid)",
        xaxis={
            "title": "Koefisien Korelasi Peringkat Spearman (ρ) terhadap Tarif Bulanan",
            "range": [-limit, limit],
            "zeroline": False,
            "gridcolor": "#dfe6ee",
        },
        yaxis={"automargin": True, "categoryorder": "array", "categoryarray": labels},
        height=560,
        margin={"l": 190, "r": 55, "t": 85, "b": 85},
        showlegend=False,
    )
    html_path = FIG_DIR / "01_korelasi_spearman_7_jarak_meter.html"
    fig_html.write_html(
        html_path,
        full_html=True,
        include_plotlyjs="cdn",
        config={"responsive": True, "displaylogo": False},
    )
    return png_path, html_path


def _render_tier_figures(
    valid: pd.DataFrame, n_valid: int
) -> tuple[Path, Path, dict[str, list[dict[str, object]]]]:
    tier_tables = {}
    for _, class_column, _ in DISTANCE_SPECS:
        tier_tables[class_column] = _tier_table(valid, class_column)

    # 1. Static PNG figure (all 7 destinations)
    fig_png, axes = plt.subplots(4, 2, figsize=(15, 13), sharey=True)
    flat_axes = axes.ravel()
    max_price = float(valid[TARGET].max()) if valid[TARGET].notna().any() else 1.0
    for index, (_, class_column, label) in enumerate(DISTANCE_SPECS):
        ax = flat_axes[index]
        table = tier_tables[class_column]
        populated = [row for row in table if row["n"] > 0]
        positions = np.arange(len(populated))
        medians = np.array([float(row["median"]) for row in populated])
        lower = np.array([float(row["q1"]) for row in populated])
        upper = np.array([float(row["q3"]) for row in populated])
        if populated:
            ax.bar(
                positions,
                medians,
                color=COLORS[index],
                alpha=0.9,
                edgecolor="#263746",
                yerr=np.vstack((medians - lower, upper - medians)),
                capsize=3,
                error_kw={"elinewidth": 1, "ecolor": "#263746"},
            )
            for x, row in zip(positions, populated):
                ax.annotate(
                    f"Rp{int(round(float(row['median']) / 1000)):,} rb\nn={row['n']}",
                    (x, float(row["median"])),
                    xytext=(0, 7),
                    textcoords="offset points",
                    ha="center",
                    fontsize=7.5,
                    fontweight="bold",
                )
        ax.set_xticks(positions)
        ax.set_xticklabels(
            [TIER_SHORT_LABELS[str(row["classification"])] for row in populated],
            rotation=18,
            ha="right",
            fontsize=8,
        )
        ax.set_title(label, loc="left", fontsize=10, fontweight="bold")
        ax.grid(axis="y", linestyle="--", alpha=0.35)
        ax.set_axisbelow(True)
        ax.set_ylim(0, max_price * 1.27)

    flat_axes[-1].set_visible(False)
    for ax in flat_axes[::2]:
        ax.set_ylabel("Tarif median bulanan (Rp)")
        ax.yaxis.set_major_formatter(
            FuncFormatter(lambda value, _: f"{value / 1000:,.0f}".replace(",", "."))
        )
    fig_png.suptitle(
        f"Tarif bulanan menurut klasifikasi jarak ke tujuh tujuan (n valid = {n_valid})\n"
        "Batang menunjukkan median; garis menunjukkan rentang kuartil 1–3",
        fontsize=14,
        fontweight="bold",
        y=0.995,
    )
    fig_png.tight_layout(rect=(0, 0, 1, 0.96))
    png_path = FIG_DIR / "02_tarif_berdasarkan_klasifikasi_jarak.png"
    fig_png.savefig(png_path, dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig_png)

    # 2. Interactive Plotly HTML figure
    fig_html = make_subplots(
        rows=4,
        cols=2,
        shared_yaxes=True,
        horizontal_spacing=0.08,
        vertical_spacing=0.10,
        subplot_titles=[label for _, _, label in DISTANCE_SPECS],
    )
    for index, (_, class_column, label) in enumerate(DISTANCE_SPECS):
        row_idx = index // 2 + 1
        col_idx = index % 2 + 1
        populated = [row for row in tier_tables[class_column] if row["n"] > 0]
        short_labels = [TIER_SHORT_LABELS[str(row["classification"])] for row in populated]
        med_k = [float(row["median"]) / 1000.0 for row in populated]
        counts = [int(row["n"]) for row in populated]
        means = [float(row["mean"]) for row in populated]
        fig_html.add_trace(
            go.Bar(
                x=short_labels,
                y=med_k,
                marker={"color": COLORS[index], "opacity": 0.9, "line": {"color": "#263746", "width": 1}},
                text=[f"Rp{int(round(m))}rb (n={c})" for m, c in zip(med_k, counts)],
                textposition="outside",
                cliponaxis=False,
                customdata=np.column_stack((counts, means)) if populated else None,
                hovertemplate="<b>%{x}</b><br>Median: Rp %{y:,.0f} ribu/bulan<br>n: %{customdata[0]:.0f}<br>Rata-rata: Rp %{customdata[1]:,.0f}/bulan<extra></extra>",
                name=label,
            ),
            row=row_idx,
            col=col_idx,
        )
    fig_html.update_layout(
        template="plotly_white",
        title=f"Perbandingan Median Tarif Kos Menurut Klasifikasi Jarak Meter (n = {n_valid})",
        height=1050,
        margin={"l": 80, "r": 35, "t": 95, "b": 70},
        showlegend=False,
    )
    fig_html.update_yaxes(range=[0, max(900.0, (max_price / 1000.0) * 1.25)], gridcolor="#dfe6ee")
    fig_html.update_yaxes(title_text="Median tarif (ribu Rp)", col=1)
    html_path = FIG_DIR / "02_tarif_berdasarkan_klasifikasi_jarak.html"
    fig_html.write_html(
        html_path,
        full_html=True,
        include_plotlyjs="cdn",
        config={"responsive": True, "displaylogo": False},
    )
    return png_path, html_path, tier_tables


def _currency(value: object) -> str:
    if value is None or pd.isna(value):
        return "—"
    return f"Rp{int(round(float(value))):,}".replace(",", ".")


def _fmt_number(value: object) -> str:
    return "—" if value is None or pd.isna(value) else f"{float(value):,.0f}".replace(",", ".")


def _fmt_rho_comma(value: object) -> str:
    if value is None or pd.isna(value):
        return "—"
    return f"{float(value):+.4f}".replace(".", ",")


def _markdown_report(summary: dict[str, object]) -> str:
    valid_n = int(summary["accepted_n"])
    correlations = summary["spearman_correlations"]
    corr_map = {row["distance_column"]: row for row in correlations}
    lines = [
        "# Analisis Hubungan Jarak dan Aksesibilitas terhadap Tarif Kos",
        "",
        "Issue #30 / #20-B — analisis eksploratif; korelasi tidak membuktikan sebab-akibat.",
        "",
        "- **Visualisasi interaktif:** [Korelasi Spearman](../reports/figures/issue-30/01_korelasi_spearman_7_jarak_meter.html) · [Perbandingan tarif](../reports/figures/issue-30/02_tarif_berdasarkan_klasifikasi_jarak.html)",
        "- Grafik HTML memuat Plotly dari CDN; koneksi internet diperlukan saat membuka visualisasi.",
        "",
        "## Data dan metode",
        "",
        "- **Sumber:** `data/staging/survey_clean_v1.csv` (keluaran normalisasi proyek).",
        f"- **Populasi analisis:** tepat baris dengan `accepted_for_analysis = 1`, sebanyak **{valid_n}** dari {summary['staging_n']} baris staging.",
        f"- **Target bulanan:** `{TARGET}` (Rupiah per bulan).",
        "- **Fitur jarak:** seluruh tujuh kolom `jarak_*_m` yang ada pada staging; satuan meter.",
        "- Nilai target dikonversi numerik dan harus finite serta > 0; jarak harus finite serta >= 0. Nilai kosong, nonnumerik, tak hingga, dan di luar domain dikeluarkan hanya dari pasangan/perhitungan terkait, bukan mengganti flag valid.",
        "- Spearman mengukur arah dan kekuatan hubungan monotonik. Nilai p adalah p nominal (belum dikoreksi untuk tujuh pengujian). Klasifikasi kekuatan bersifat deskriptif.",
        f"- **Pemeriksaan hitungan:** dokumen analisis sebelumnya menyebut {EXPECTED_COUNT_IN_EXISTING_REPORT} record; data staging dan quality JSON saat ini mengonfirmasi {valid_n} accepted record ({valid_n - EXPECTED_COUNT_IN_EXISTING_REPORT:+d} dari angka terdahulu).",
        "",
        "### Kualitas nilai numerik pada baris accepted",
        "",
        "| Kolom | Valid numerik | Kosong | Tidak valid / di luar domain | Median | Rata-rata | SD | Min | Maks |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    price_stats = summary["numeric_quality"][TARGET]
    lines.append(
        f"| `{TARGET}` | {price_stats['valid_n']} | {price_stats['missing_n']} | {price_stats['invalid_n']} | "
        f"{_currency(price_stats['median'])} | {_currency(price_stats['mean'])} | {_currency(price_stats['std'])} | "
        f"{_currency(price_stats['min'])} | {_currency(price_stats['max'])} |"
    )
    for distance_column, _, label in DISTANCE_SPECS:
        stats = summary["numeric_quality"][distance_column]
        lines.append(
            f"| `{distance_column}` ({label}) | {stats['valid_n']} | {stats['missing_n']} | {stats['invalid_n']} | "
            f"{stats['median']} m | {stats['mean']} m | {stats['std']} m | {stats['min']} m | {stats['max']} m |"
        )

    lines += [
        "",
        "## Korelasi Spearman",
        "",
        "| Jarak | n pasangan | Median jarak (m) | ρ Spearman | p-value | Interpretasi arah dan signifikansi |",
        "|---|---:|---:|---:|---:|---|",
    ]
    for row in correlations:
        rho = "—" if row["spearman_rho"] is None else f"{row['spearman_rho']:+.4f}"
        p_value = "—" if row["p_value"] is None else f"{row['p_value']:.6g}"
        distance_median = "—" if row["distance_median_m"] is None else f"{row['distance_median_m']:,.0f}"
        lines.append(
            f"| `{row['distance_column']}` ({row['label']}) | {row['n']} | {distance_median} | "
            f"{rho} | {p_value} | {row['interpretation']} |"
        )

    lines += [
        "",
        "[Buka grafik interaktif korelasi Spearman tujuh jarak dalam meter](../reports/figures/issue-30/01_korelasi_spearman_7_jarak_meter.html)",
        "",
        "Korelasi negatif berarti jarak yang lebih jauh cenderung berpasangan dengan tarif lebih rendah; korelasi positif berarti jarak lebih jauh cenderung berpasangan dengan tarif lebih tinggi. Hubungan ini tidak mengisolasi pengaruh jarak dari lokasi, fasilitas, tipe penyewa, maupun faktor lain.",
        "",
        "## Tarif menurut klasifikasi jarak",
        "",
        "Setiap tabel menyajikan jumlah unit, median, rata-rata, dan rentang kuartil tarif pada empat klasifikasi. Kategori dengan nol sampel tetap dicantumkan sebagai `n=0`; data tanpa klasifikasi valid tidak masuk ke perbandingan kategori.",
        "",
        "[Buka grafik interaktif perbandingan tarif menurut klasifikasi jarak untuk tujuh tujuan](../reports/figures/issue-30/02_tarif_berdasarkan_klasifikasi_jarak.html)",
    ]
    for _, class_column, label in DISTANCE_SPECS:
        lines += [
            "",
            f"### {label} (`{class_column}`)",
            "",
            "| Klasifikasi | n | Median tarif | Rata-rata | Q1 | Q3 | Min | Maks |",
            "|---|---:|---:|---:|---:|---:|---:|---:|",
        ]
        for row in summary["tier_statistics"][class_column]:
            lines.append(
                f"| {row['classification']} | {row['n']} | {_currency(row['median'])} | {_currency(row['mean'])} | "
                f"{_currency(row['q1'])} | {_currency(row['q3'])} | {_currency(row['min'])} | {_currency(row['max'])} |"
            )
        missing_n = summary["classification_quality"][class_column]["unclassified_n"]
        lines.append(f"\nRecord accepted tanpa klasifikasi yang cocok: **{missing_n}**.")

    cluster = summary["sitoluama_comparison"]
    health_rho = _fmt_rho_comma(corr_map["jarak_fasilitas_kesehatan_m"]["spearman_rho"])
    market_rho = _fmt_rho_comma(corr_map["jarak_pasar_minimarket_m"]["spearman_rho"])
    downtown_rho = _fmt_rho_comma(corr_map["jarak_pusat_kota_m"]["spearman_rho"])
    lines += [
        "",
        "## Pemeriksaan klaster Sitoluama",
        "",
        f"Sebanyak **{cluster['sitoluama']['n']}** baris accepted berlokasi di desa/kelurahan yang memuat nama Sitoluama; sisanya **{cluster['other_locations']['n']}**. "
        f"Pemeriksaan ini menelaah pola pada `jarak_fasilitas_kesehatan_m` ($\\rho = {health_rho}$), `jarak_pasar_minimarket_m` ($\\rho = {market_rho}$), dan `jarak_pusat_kota_m` ($\\rho = {downtown_rho}$). "
        "Statistik ini adalah pemeriksaan deskriptif, bukan bukti bahwa klaster menyebabkan pola korelasi.",
        "",
        "| Kelompok | n | Median tarif/bulan | Median jarak kampus (m) | Median jarak pasar (m) | Median jarak kesehatan (m) |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for group_name, group_label in [
        ("sitoluama", "Sitoluama"),
        ("other_locations", "Lokasi lainnya"),
    ]:
        group = cluster[group_name]
        lines.append(
            f"| {group_label} | {group['n']} | {_currency(group['median_rent'])} | "
            f"{_fmt_number(group['median_distance_m']['jarak_kampus_sekolah_tempatkerja_m'])} | "
            f"{_fmt_number(group['median_distance_m']['jarak_pasar_minimarket_m'])} | "
            f"{_fmt_number(group['median_distance_m']['jarak_fasilitas_kesehatan_m'])} |"
        )
    lines += [
        "",
        "### Perbandingan korelasi setelah mengecualikan Sitoluama",
        "",
        "| Jarak | ρ seluruh accepted | ρ tanpa Sitoluama |",
        "|---|---:|---:|",
    ]
    for row in cluster["correlation_sensitivity"]:
        full_rho = "—" if row["rho_full"] is None else f"{row['rho_full']:+.4f}"
        other_rho = "—" if row["rho_excluding_sitoluama"] is None else f"{row['rho_excluding_sitoluama']:+.4f}"
        lines.append(f"| `{row['distance_column']}` | {full_rho} | {other_rho} |")

    lines += [
        "",
        "Perubahan koefisien setelah subset Sitoluama dikeluarkan dapat menunjukkan sensitivitas pola terhadap komposisi lokasi, tetapi tidak menguji sebab-akibat dan tidak mengontrol faktor perancu. Hasilnya sebaiknya dibaca sebagai eksplorasi untuk analisis lanjutan.",
        "",
        "## Kesimpulan",
        "",
    ]
    strongest = max(
        (row for row in correlations if row["spearman_rho"] is not None),
        key=lambda row: abs(float(row["spearman_rho"])),
        default=None,
    )
    if strongest is None:
        lines.append("Tidak ada korelasi yang dapat dihitung dari pasangan numerik yang tersedia.")
    else:
        strongest_rho = _fmt_rho_comma(strongest["spearman_rho"])
        lines.append(
            f"Korelasi absolut terbesar pada data ini adalah `{strongest['distance_column']}` "
            f"($\\rho = {strongest_rho}$, n={strongest['n']}, p={strongest['p_value']:.3g}). "
            f"Interpretasi arah: {strongest['interpretation']} "
            "Temuan ini bersifat asosiasional dan tidak menunjukkan bahwa jarak menyebabkan perubahan tarif."
        )
    lines += [
        "",
        "Ringkasan ini tidak menetapkan efek kausal. Kesimpulan dibatasi pada data accepted yang tersedia; perbedaan komposisi kecamatan, kualitas fasilitas, tujuan penyewa, dan variabel lain dapat berhubungan dengan jarak sekaligus tarif.",
        "",
        "## Artefak reproducible",
        "",
        "- Skrip: `reports/analisis_jarak_meter.py`",
        "- Ringkasan terstruktur: `reports/figures/issue-30/ringkasan_jarak_meter.json`",
        "- Visualisasi interaktif: `reports/figures/issue-30/`",
        "",
    ]
    return "\n".join(lines)


def run_analysis() -> dict[str, object]:
    if not STAGING_PATH.exists():
        raise FileNotFoundError(f"Dataset staging tidak ditemukan: {STAGING_PATH}")
    source = pd.read_csv(STAGING_PATH)
    required_columns = {"accepted_for_analysis", TARGET, "desa_kelurahan"}
    missing_columns = required_columns.difference(source.columns)
    if missing_columns:
        raise KeyError(f"Kolom wajib tidak ditemukan pada staging: {sorted(missing_columns)}")

    accepted = source.loc[source["accepted_for_analysis"].eq(1)].copy().reset_index(drop=True)
    distance_columns = [column for column in accepted.columns if column.endswith("_m")]
    expected_distance_columns = {item[0] for item in DISTANCE_SPECS}
    if len(distance_columns) != 7 or set(distance_columns) != expected_distance_columns:
        raise ValueError(
            "Kolom jarak `_m` tidak sesuai skema yang telah diverifikasi. "
            f"Ditemukan: {distance_columns}"
        )
    for _, class_column, _ in DISTANCE_SPECS:
        if class_column not in accepted.columns:
            raise KeyError(f"Kolom klasifikasi jarak tidak ditemukan: {class_column}")

    FIG_DIR.mkdir(parents=True, exist_ok=True)
    cleaned = accepted.copy()
    numeric_quality = {}
    cleaned[TARGET], numeric_quality[TARGET] = _clean_numeric(
        accepted[TARGET], minimum=0, include_minimum=False
    )
    for distance_column, _, _ in DISTANCE_SPECS:
        cleaned[distance_column], numeric_quality[distance_column] = _clean_numeric(
            accepted[distance_column], minimum=0, include_minimum=True
        )
    price_stats = _describe(cleaned[TARGET])
    numeric_quality[TARGET].update(price_stats)
    for distance_column, _, _ in DISTANCE_SPECS:
        numeric_quality[distance_column].update(_describe(cleaned[distance_column]))

    correlations = [
        _correlation_record(cleaned, distance_column, label)
        for distance_column, _, label in DISTANCE_SPECS
    ]
    correlation_by_column = {row["distance_column"]: row for row in correlations}
    sitoluama_mask = accepted["desa_kelurahan"].astype("string").str.contains(
        "Sitoluama", case=False, na=False
    )
    sitoluama_frame = cleaned.loc[sitoluama_mask].copy()
    other_frame = cleaned.loc[~sitoluama_mask].copy()

    def location_stats(frame: pd.DataFrame) -> dict[str, object]:
        return {
            "n": int(len(frame)),
            "median_rent": _round_or_none(frame[TARGET].median()),
            "median_distance_m": {
                column: _round_or_none(frame[column].median())
                for column in (
                    "jarak_kampus_sekolah_tempatkerja_m",
                    "jarak_pasar_minimarket_m",
                    "jarak_fasilitas_kesehatan_m",
                )
            },
        }

    sensitivity = []
    for distance_column, _, _ in DISTANCE_SPECS:
        record = _correlation_record(
            other_frame,
            distance_column,
            next(label for col, _, label in DISTANCE_SPECS if col == distance_column),
        )
        sensitivity.append(
            {
                "distance_column": distance_column,
                "rho_full": correlation_by_column[distance_column]["spearman_rho"],
                "rho_excluding_sitoluama": record["spearman_rho"],
                "n_excluding_sitoluama": record["n"],
            }
        )

    tier_statistics = {}
    classification_quality = {}
    for _, class_column, _ in DISTANCE_SPECS:
        tier_statistics[class_column] = _tier_table(cleaned, class_column)
        classification_quality[class_column] = {
            "unclassified_n": int(
                (
                    ~cleaned[class_column].isin(TIER_ORDER)
                    & cleaned[TARGET].notna()
                ).sum()
            )
        }

    summary = {
        "source": (
            str(STAGING_PATH.relative_to(BASE_DIR))
            if STAGING_PATH.is_relative_to(BASE_DIR)
            else str(STAGING_PATH)
        ),
        "quality_reference": (
            str(QUALITY_PATH.relative_to(BASE_DIR)) if QUALITY_PATH.exists() else None
        ),
        "staging_n": int(len(source)),
        "accepted_n": int(len(accepted)),
        "previously_documented_expected_n": EXPECTED_COUNT_IN_EXISTING_REPORT,
        "difference_from_previously_documented_n": int(
            len(accepted) - EXPECTED_COUNT_IN_EXISTING_REPORT
        ),
        "target_column": TARGET,
        "numeric_quality": numeric_quality,
        "spearman_correlations": correlations,
        "tier_statistics": tier_statistics,
        "classification_quality": classification_quality,
        "sitoluama_comparison": {
            "sitoluama": location_stats(sitoluama_frame),
            "other_locations": location_stats(other_frame),
            "correlation_sensitivity": sensitivity,
        },
    }

    _render_correlation_figures(correlations, len(accepted))
    _, _, summary["tier_statistics"] = _render_tier_figures(cleaned, len(accepted))
    JSON_PATH.write_text(
        json.dumps(summary, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    DOC_PATH.write_text(_markdown_report(summary), encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False, allow_nan=False))
    return summary


if __name__ == "__main__":
    run_analysis()
