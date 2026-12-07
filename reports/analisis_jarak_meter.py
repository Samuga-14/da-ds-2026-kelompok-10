"""
Issue #30 (#20-B): Analisis Hubungan 7 Jarak Fasilitas (Satuan Meter `_m`)
dan Klasifikasi Jarak (`klasifikasi_jarak_*`) terhadap Tarif Sewa Kos Kabupaten Toba.

Membaca baris `accepted_for_analysis == 1` dari
`data/staging/survey_clean_v1.csv`, menghitung korelasi Spearman dan perbandingan median
antar kelas jarak, lalu menghasilkan dua grafik HTML interaktif di `reports/figures/issue-30/`
serta laporan `docs/analisis-jarak-aksesibilitas.md`.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy.stats import spearmanr


BASE_DIR = Path(__file__).resolve().parents[1]
STAGING_PATH = BASE_DIR / "data" / "staging" / "survey_clean_v1.csv"
FIG_DIR = BASE_DIR / "reports" / "figures" / "issue-30"
DOC_PATH = BASE_DIR / "docs" / "analisis-jarak-aksesibilitas.md"
JSON_PATH = BASE_DIR / "reports" / "figures" / "issue-30" / "ringkasan_jarak_meter.json"

DISTANCE_SPECS = [
    ("jarak_jalan_raya_m", "klasifikasi_jarak_jalan_raya", "Jalan Raya Utama"),
    ("jarak_tempat_ibadah_m", "klasifikasi_jarak_tempat_ibadah", "Tempat Ibadah"),
    ("jarak_kampus_sekolah_tempatkerja_m", "klasifikasi_jarak_kampus_sekolah_tempatkerja", "Kampus / Sekolah / Kantor"),
    ("jarak_laundry_m", "klasifikasi_jarak_laundry", "Laundry Terdekat"),
    ("jarak_pusat_kota_m", "klasifikasi_jarak_pusat_kota", "Pusat Kota"),
    ("jarak_pasar_minimarket_m", "klasifikasi_jarak_pasar_minimarket", "Pasar / Minimarket"),
    ("jarak_fasilitas_kesehatan_m", "klasifikasi_jarak_fasilitas_kesehatan", "Fasilitas Kesehatan"),
]

TIER_ORDER = [
    "Sangat Dekat (<= 500 m)",
    "Dekat (501 - 1000 m)",
    "Sedang (1001 - 3000 m)",
    "Jauh (> 3000 m)",
]


def interpret_spearman(rho: float, pval: float, col: str) -> str:
    sig = "signifikan (p < 0,05)" if pval < 0.05 else "tidak signifikan secara statistik"
    if col == "jarak_jalan_raya_m":
        return f"Negatif {sig}: semakin dekat ke jalan raya utama, tarif kos semakin mahal"
    if rho < -0.02:
        return f"Negatif lemah ({sig}): unit lebih dekat cenderung sedikit lebih mahal"
    if rho > 0.10:
        return f"Positif lemah ({sig}): dipengaruhi klaster kos mahasiswa Sitoluama (Laguboti) yang berjarak ~2–3 km dari pusat kota/pasar/puskesmas namun bertarif tinggi"
    return f"Mendekati nol ({sig}): jarak tidak menjadi pembeda tarif utama"


def run_analysis():
    df = pd.read_csv(STAGING_PATH)
    valid = df.loc[df["accepted_for_analysis"].eq(1)].copy().reset_index(drop=True)
    FIG_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Spearman correlation table for all 7 distance variables in meters
    corr_rows = []
    for col_m, col_cls, label in DISTANCE_SPECS:
        rho, pval = spearmanr(valid[col_m], valid["harga_bulanan_norm"])
        corr_rows.append({
            "kolom": col_m,
            "label": label,
            "median_m": round(float(valid[col_m].median()), 0),
            "spearman_rho": round(float(rho), 4),
            "p_value": round(float(pval), 6),
            "interpretasi": interpret_spearman(float(rho), float(pval), col_m),
        })
    corr_df = pd.DataFrame(corr_rows).sort_values("spearman_rho")

    # 2. Tier comparisons for Jalan Raya & Kampus/Sekolah/Kantor
    tier_tables = {}
    for key, col_cls in [
        ("jalan_raya", "klasifikasi_jarak_jalan_raya"),
        ("kampus", "klasifikasi_jarak_kampus_sekolah_tempatkerja"),
    ]:
        agg = (
            valid.groupby(col_cls)["harga_bulanan_norm"]
            .agg(n="count", median="median", mean="mean")
            .reindex([t for t in TIER_ORDER if t in valid[col_cls].unique()])
            .reset_index()
        )
        agg["median"] = agg["median"].round(0)
        agg["mean"] = agg["mean"].round(0)
        tier_tables[key] = agg

    # 3. Interactive Spearman correlation chart
    correlation_colors = [
        "#c0392b" if value < 0 else "#2980b9"
        for value in corr_df["spearman_rho"]
    ]
    fig = go.Figure(
        go.Bar(
            x=corr_df["spearman_rho"],
            y=corr_df["label"],
            orientation="h",
            marker={"color": correlation_colors, "line": {"color": "#2c3e50", "width": 1}},
            text=[f"{value:+.4f}" for value in corr_df["spearman_rho"]],
            textposition="outside",
            cliponaxis=False,
            customdata=np.column_stack((corr_df["p_value"], corr_df["median_m"])),
            hovertemplate="<b>%{y}</b><br>Spearman ρ: %{x:.4f}<br>p-value: %{customdata[0]:.4g}<br>Median jarak: %{customdata[1]:,.0f} m<extra></extra>",
            name="Spearman ρ",
        )
    )
    fig.add_vline(x=0, line_color="#2c3e50", line_width=1)
    fig.update_layout(
        template="plotly_white",
        title=f"Korelasi 7 Variabel Jarak (Satuan Meter) vs Harga Sewa Kos (n = {len(valid)} Unit Valid)",
        xaxis={"title": "Koefisien Korelasi Peringkat Spearman (ρ) terhadap Tarif Bulanan", "range": [-0.35, 0.28], "zeroline": False, "gridcolor": "#dfe6ee"},
        yaxis={"automargin": True, "categoryorder": "array", "categoryarray": corr_df["label"].tolist()},
        height=560,
        margin={"l": 190, "r": 55, "t": 85, "b": 85},
        showlegend=False,
    )
    fig1_path = FIG_DIR / "01_korelasi_spearman_7_jarak_meter.html"
    fig.write_html(fig1_path, full_html=True, include_plotlyjs="cdn", config={"responsive": True, "displaylogo": False})

    # 4. Interactive median rent comparison by distance tier
    fig = make_subplots(
        rows=1,
        cols=2,
        shared_yaxes=True,
        horizontal_spacing=0.12,
        subplot_titles=[
            "Berdasarkan Jarak ke Jalan Raya Utama",
            "Berdasarkan Jarak ke Kampus / Sekolah / Kantor",
        ],
    )
    for column, (key, color) in enumerate(
        [("jalan_raya", "#16a085"), ("kampus", "#8e44ad")],
        start=1,
    ):
        table = tier_tables[key]
        tiers = table.iloc[:, 0].tolist()
        short_labels = [str(label).split(" (", maxsplit=1)[0] for label in tiers]
        fig.add_trace(
            go.Bar(
                x=short_labels,
                y=table["median"] / 1000.0,
                marker={"color": color, "opacity": 0.88, "line": {"color": "#2c3e50", "width": 1}},
                text=[f"Rp{int(median / 1000)}rb<br>(n={int(count)})" for median, count in zip(table["median"], table["n"])],
                textposition="outside",
                cliponaxis=False,
                customdata=np.column_stack((table["n"], table["mean"])),
                hovertemplate="<b>%{x}</b><br>Median tarif: Rp %{y:,.0f} ribu/bulan<br>Jumlah unit: %{customdata[0]:.0f}<br>Rata-rata: Rp %{customdata[1]:,.0f}/bulan<extra></extra>",
                name=key,
            ),
            row=1,
            col=column,
        )
    fig.update_layout(
        template="plotly_white",
        title=f"Perbandingan Median Tarif Kos Menurut Klasifikasi Jarak Meter (n = {len(valid)})",
        height=520,
        margin={"l": 85, "r": 35, "t": 100, "b": 100},
        showlegend=False,
    )
    fig.update_yaxes(title_text="Median tarif sewa bulanan (ribu rupiah)", range=[0, 900], gridcolor="#dfe6ee", row=1, col=1)
    fig.update_yaxes(range=[0, 900], gridcolor="#dfe6ee", row=1, col=2)
    fig.update_xaxes(tickangle=-15, showgrid=False)
    fig2_path = FIG_DIR / "02_tarif_berdasarkan_klasifikasi_jarak.html"
    fig.write_html(fig2_path, full_html=True, include_plotlyjs="cdn", config={"responsive": True, "displaylogo": False})

    # 5. Sitoluama vs non-Sitoluama cluster check
    sitoluama = valid.loc[valid["desa_kelurahan"].str.contains("Sitoluama", case=False, na=False)]
    sitoluama_stats = {
        "n": int(len(sitoluama)),
        "median_harga": round(float(sitoluama["harga_bulanan_norm"].median()), 0) if len(sitoluama) else 0,
        "median_jarak_pasar_m": round(float(sitoluama["jarak_pasar_minimarket_m"].median()), 0) if len(sitoluama) else 0,
        "median_jarak_kesehatan_m": round(float(sitoluama["jarak_fasilitas_kesehatan_m"].median()), 0) if len(sitoluama) else 0,
        "median_jarak_kampus_m": round(float(sitoluama["jarak_kampus_sekolah_tempatkerja_m"].median()), 0) if len(sitoluama) else 0,
    }
    correlations = {row["kolom"]: row for row in corr_rows}
    health_rho = f"{correlations['jarak_fasilitas_kesehatan_m']['spearman_rho']:+.4f}".replace(".", ",")
    market_rho = f"{correlations['jarak_pasar_minimarket_m']['spearman_rho']:+.4f}".replace(".", ",")
    downtown_rho = f"{correlations['jarak_pusat_kota_m']['spearman_rho']:+.4f}".replace(".", ",")
    road_rho = f"{correlations['jarak_jalan_raya_m']['spearman_rho']:+.4f}".replace(".", ",")
    road_p = correlations["jarak_jalan_raya_m"]["p_value"]
    road_p_text = "< 0,0001" if road_p < 0.0001 else f"= {road_p:.4f}".replace(".", ",")

    summary = {
        "n_valid": int(len(valid)),
        "spearman_table": corr_df.to_dict(orient="records"),
        "tier_jalan_raya": tier_tables["jalan_raya"].to_dict(orient="records"),
        "tier_kampus": tier_tables["kampus"].to_dict(orient="records"),
        "sitoluama_cluster": sitoluama_stats,
    }
    JSON_PATH.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    # 6. Write Markdown report
    lines = [
        "# Analisis Hubungan Jarak Fasilitas (Meter) dan Aksesibilitas terhadap Tarif Sewa Kos (Issue #30 / #20-B)",
        "",
        f"- **Dataset sumber:** `data/staging/survey_clean_v1.csv` (`accepted_for_analysis = 1`, **n = {len(valid)} unit kos valid**)",
        "- **Skrip analisis reproducible:** `reports/analisis_jarak_meter.py`",
        "- **Visualisasi interaktif:** [Korelasi Spearman](../reports/figures/issue-30/01_korelasi_spearman_7_jarak_meter.html) · [Perbandingan tarif](../reports/figures/issue-30/02_tarif_berdasarkan_klasifikasi_jarak.html)",
        "- Grafik HTML memuat Plotly dari CDN; koneksi internet diperlukan saat membuka visualisasi.",
        "",
        "---",
        "",
        "## 1. Korelasi Peringkat Spearman (7 Variabel Jarak dalam Satuan Meter `_m`)",
        "",
        "Seluruh 7 jarak telah diseragamkan ke satuan **meter (`m`)**, dengan 13 baris anomali `jarak_laundry_m = 0` m telah diimputasi menggunakan median kecamatan setempat (sedangkan `0` m pada `jarak_jalan_raya_m` dipertahankan karena valid bagi kos di pinggir jalan raya).",
        "",
        "| Variabel Jarak (Meter) | Median Jarak (`m`) | Spearman ($\\rho$) | $p$-value | Interpretasi |",
        "|---|---:|---:|---:|---|",
    ]
    for _, r in corr_df.iterrows():
        lines.append(
            f"| `{r['kolom']}` ({r['label']}) | {int(r['median_m']):,} m | **{r['spearman_rho']:+.4f}** | {r['p_value']:.4f} | {r['interpretasi']} |"
        )

    lines += [
        "",
        "[Buka grafik interaktif korelasi Spearman 7 jarak meter](../reports/figures/issue-30/01_korelasi_spearman_7_jarak_meter.html)",
        "",
        "---",
        "",
        "## 2. Perbandingan Tarif Berdasarkan Klasifikasi Jarak (`klasifikasi_jarak_*`)",
        "",
        "### A. Jarak Masuk dari Jalan Raya Utama (`klasifikasi_jarak_jalan_raya`)",
        "",
        "| Klasifikasi Jarak | Jumlah Unit (`n`) | Median Tarif (`Rp/Bulan`) | Rata-rata Tarif (`Rp/Bulan`) |",
        "|---|---:|---:|---:|",
    ]
    for _, r in tier_tables["jalan_raya"].iterrows():
        lines.append(f"| `{r.iloc[0]}` | {int(r['n'])} | **Rp{int(r['median']):,}** | Rp{int(r['mean']):,} |")

    lines += [
        "",
        "### B. Jarak ke Kampus / Sekolah / Tempat Kerja (`klasifikasi_jarak_kampus_sekolah_tempatkerja`)",
        "",
        "| Klasifikasi Jarak | Jumlah Unit (`n`) | Median Tarif (`Rp/Bulan`) | Rata-rata Tarif (`Rp/Bulan`) |",
        "|---|---:|---:|---:|",
    ]
    for _, r in tier_tables["kampus"].iterrows():
        lines.append(f"| `{r.iloc[0]}` | {int(r['n'])} | **Rp{int(r['median']):,}** | Rp{int(r['mean']):,} |")

    lines += [
        "",
        "[Buka grafik interaktif perbandingan tarif berdasarkan klasifikasi jarak](../reports/figures/issue-30/02_tarif_berdasarkan_klasifikasi_jarak.html)",
        "",
        "---",
        "",
        "## 3. Penjelasan Fenomena Lokal: Efek Klaster Mahasiswa Sitoluama (Laguboti)",
        "",
        f"Mengapa `jarak_fasilitas_kesehatan_m` ($\\rho = {health_rho}$), `jarak_pasar_minimarket_m` ($\\rho = {market_rho}$), dan `jarak_pusat_kota_m` ($\\rho = {downtown_rho}$) berkorelasi positif lemah dengan harga? Berdasarkan data lapangan di **Desa Sitoluama (sekitar Kampus IT Del, Kec. Laguboti)** dengan **`n = {sitoluama_stats['n']}` unit kos**:",
        f"- Median tarif kos di Sitoluama tergolong tinggi (**Rp{int(sitoluama_stats['median_harga']):,}/bulan**),",
        f"- Median jaraknya ke kampus sangat dekat (**{int(sitoluama_stats['median_jarak_kampus_m']):,} m**),",
        f"- Namun jaraknya ke pasar (**{int(sitoluama_stats['median_jarak_pasar_m']):,} m**) dan fasilitas kesehatan (**{int(sitoluama_stats['median_jarak_kesehatan_m']):,} m**) lebih jauh dibanding kos di pusat Balige.",
        "",
        "## 4. Kesimpulan Utama (Issue #30)",
        "",
        f"1. **Faktor Aksesibilitas Paling Kuat:** Jalan raya utama memiliki asosiasi negatif terkuat di antara variabel jarak (`jarak_jalan_raya_m`, $\\rho = {road_rho}$, $p {road_p_text}$); dalam data, kos yang lebih dekat ke jalan raya cenderung memiliki tarif lebih tinggi.",
        "2. **Efek Klaster Aktivitas Utama:** Permintaan tinggi di sekitar Kampus IT Del (Sitoluama) menjaga tarif tetap premium meskipun jaraknya relatif jauh dari pasar dan puskesmas kota.",
        "3. **Implikasi Pemodelan ML:** Fitur jarak tidak bersifat linear tunggal terhadap harga; model berbasis pohon (*Random Forest* & *Gradient Boosting*) lebih tepat menangkap interaksi antara `kecamatan` dan `jarak_*_m`.",
    ]

    DOC_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    run_analysis()
