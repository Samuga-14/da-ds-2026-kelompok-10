"""Statistical analysis for Issue #26: room facilities and monthly kos rent."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import FuncFormatter
from scipy.stats import mannwhitneyu, spearmanr


PROJECT_ROOT = Path(__file__).resolve().parents[1]
STAGING_PATH = PROJECT_ROOT / "data" / "staging" / "survey_clean_v1.csv"
OUTPUT_DIR = PROJECT_ROOT / "reports" / "figures" / "why-happened"
FIGURE_PATH = OUTPUT_DIR / "01_pengaruh_fasilitas_kamar.png"
SUMMARY_PATH = OUTPUT_DIR / "01_pengaruh_fasilitas_kamar.json"

TARGET = "harga_bulanan_norm"
FACILITY_COUNT = "jumlah_fasilitas"
COHORT_FLAG = "accepted_for_analysis"
ALPHA = 0.05

COUNTED_FACILITIES = [
    ("ac", "AC"),
    ("ada_dipan", "Dipan"),
    ("ada_kasur", "Kasur"),
    ("ada_lemari", "Lemari"),
    ("ada_meja_belajar", "Meja belajar"),
    ("ada_tv", "Televisi"),
    ("ada_cermin", "Cermin"),
    ("ada_kulkas_pribadi", "Kulkas pribadi"),
    ("ada_ventilasi", "Ventilasi"),
    ("ada_gorden", "Gorden"),
    ("ada_rak_sepatu", "Rak sepatu"),
    ("ada_gantungan_baju", "Gantungan baju"),
    ("km_dalam", "Kamar mandi dalam"),
    ("kloset_duduk", "Kloset duduk"),
    ("kloset_jongkok", "Kloset jongkok"),
    ("ada_shower", "Shower"),
    ("ada_water_heater", "Pemanas air"),
    ("ada_bak_mandi", "Bak mandi"),
    ("ada_gayung", "Gayung"),
]
FACILITIES = [*COUNTED_FACILITIES, ("is_wifi", "Wi-Fi")]

COLORS = {
    "blue": "#2563eb",
    "teal": "#0f766e",
    "slate": "#64748b",
    "pale": "#e2e8f0",
    "navy": "#16324f",
    "coral": "#c65353",
}


def _is_blank(series: pd.Series) -> pd.Series:
    return series.isna() | series.astype("string").str.strip().eq("").fillna(False)


def _benjamini_hochberg(p_values: list[float]) -> list[float]:
    """Return BH-adjusted p-values in their original order."""
    p_array = np.asarray(p_values, dtype=float)
    if p_array.size == 0:
        return []

    order = np.argsort(p_array)
    ranked = p_array[order] * len(p_array) / np.arange(1, len(p_array) + 1)
    adjusted_sorted = np.minimum.accumulate(ranked[::-1])[::-1]
    adjusted = np.empty_like(adjusted_sorted)
    adjusted[order] = np.minimum(adjusted_sorted, 1.0)
    return adjusted.tolist()


def _price_format(value: float, _position: float) -> str:
    millions = value / 1_000_000
    return f"Rp{millions:.1f}".replace(".", ",") + " jt"


def _p_format(value: float) -> str:
    if value < 0.001:
        return "<0,001"
    return f"{value:.3f}".replace(".", ",")


def _validate_cohort(frame: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, object]]:
    required = [TARGET, FACILITY_COUNT, *(column for column, _ in FACILITIES)]
    missing_columns = [column for column in [COHORT_FLAG, *required] if column not in frame]
    if missing_columns:
        raise ValueError(f"Kolom wajib tidak tersedia pada dataset: {missing_columns}")

    accepted_values = pd.to_numeric(frame[COHORT_FLAG], errors="coerce")
    cohort = frame.loc[accepted_values.eq(1)].copy()
    if cohort.empty:
        raise ValueError("Tidak ada baris accepted_for_analysis = 1.")

    required_data = cohort[required]
    blank_cells = required_data.apply(_is_blank)
    numeric = required_data.apply(pd.to_numeric, errors="coerce")
    finite = pd.DataFrame(
        np.isfinite(numeric.to_numpy(dtype=float)),
        index=numeric.index,
        columns=numeric.columns,
    )
    facility_columns = [column for column, _ in FACILITIES]
    counted_facility_columns = [column for column, _ in COUNTED_FACILITIES]
    target_valid = finite[TARGET] & numeric[TARGET].between(150_000, 5_000_000)
    count_values = numeric[FACILITY_COUNT]
    count_valid = (
        finite[FACILITY_COUNT]
        & count_values.between(0, len(COUNTED_FACILITIES))
        & np.isclose(count_values, np.round(count_values))
    )
    binary_valid = numeric[facility_columns].isin([0, 1]).all(axis=1)
    facilities_sum = numeric[counted_facility_columns].sum(axis=1)
    count_consistent = count_values.eq(facilities_sum)
    valid_rows = (
        ~blank_cells.any(axis=1)
        & finite.all(axis=1)
        & target_valid
        & count_valid
        & binary_valid
        & count_consistent
    )

    missing_row_mask = blank_cells.any(axis=1)
    invalid_row_mask = ~missing_row_mask & ~valid_rows
    valid = numeric.loc[valid_rows].copy()
    if valid.empty:
        raise ValueError("Tidak ada baris accepted yang lolos pemeriksaan data.")

    audit = {
        "accepted_rows": int(len(cohort)),
        "valid_rows_used": int(len(valid)),
        "excluded_rows": int((~valid_rows).sum()),
        "rows_with_missing_values": int(missing_row_mask.sum()),
        "rows_with_invalid_values": int(invalid_row_mask.sum()),
        "missing_cells_by_column": {
            column: int(count)
            for column, count in blank_cells.sum().items()
            if count
        },
        "rows_with_inconsistent_facility_count": int((~count_consistent).sum()),
    }
    return valid, audit


def _interpret_spearman(rho: float, p_value: float) -> str:
    magnitude = abs(rho)
    strength = (
        "sangat lemah" if magnitude < 0.10
        else "lemah" if magnitude < 0.30
        else "sedang" if magnitude < 0.50
        else "kuat"
    )
    direction = "positif" if rho > 0 else "negatif" if rho < 0 else "netral"
    significance = (
        "signifikan secara statistik pada alpha=0,05"
        if p_value < ALPHA
        else "tidak signifikan secara statistik pada alpha=0,05"
    )
    return (
        f"Hubungan monotonik {strength} dan {direction}; {significance}. "
        "Hasil ini menunjukkan asosiasi, bukan sebab-akibat."
    )


def _analyze(valid: pd.DataFrame, audit: dict[str, object]) -> dict[str, object]:
    correlation = spearmanr(valid[FACILITY_COUNT], valid[TARGET])
    rho = float(correlation.statistic)
    spearman_p = float(correlation.pvalue)

    tests: list[dict[str, object]] = []
    for column, label in FACILITIES:
        present = valid.loc[valid[column].eq(1), TARGET]
        absent = valid.loc[valid[column].eq(0), TARGET]
        if present.empty or absent.empty:
            continue

        result = mannwhitneyu(
            present,
            absent,
            alternative="two-sided",
            method="auto",
        )
        u_statistic = float(result.statistic)
        p_value = float(result.pvalue)
        rank_biserial = 2 * u_statistic / (len(present) * len(absent)) - 1
        median_present = float(present.median())
        median_absent = float(absent.median())
        tests.append(
            {
                "column": column,
                "facility": label,
                "n_present": int(len(present)),
                "n_absent": int(len(absent)),
                "median_present_rp_per_bulan": median_present,
                "median_absent_rp_per_bulan": median_absent,
                "median_difference_rp_per_bulan": median_present - median_absent,
                "q1_present_rp_per_bulan": float(present.quantile(0.25)),
                "q3_present_rp_per_bulan": float(present.quantile(0.75)),
                "q1_absent_rp_per_bulan": float(absent.quantile(0.25)),
                "q3_absent_rp_per_bulan": float(absent.quantile(0.75)),
                "mann_whitney_u": u_statistic,
                "p_value": p_value,
                "rank_biserial_effect": float(rank_biserial),
            }
        )

    if not tests:
        raise ValueError("Tidak ada fasilitas dengan dua kelompok yang dapat diuji.")
    adjusted_p = _benjamini_hochberg([float(test["p_value"]) for test in tests])
    for test, q_value in zip(tests, adjusted_p):
        test["p_value_bh"] = float(q_value)
        difference = float(test["median_difference_rp_per_bulan"])
        direction = (
            "median kelompok dengan fasilitas lebih tinggi"
            if difference > 0
            else "median kelompok dengan fasilitas lebih rendah"
            if difference < 0
            else "median kedua kelompok sama"
        )
        if q_value < ALPHA:
            significance = "distribusi harga berbeda signifikan setelah koreksi Benjamini-Hochberg"
        else:
            significance = "perbedaan distribusi harga tidak signifikan setelah koreksi Benjamini-Hochberg"
        test["interpretation"] = (
            f"{significance} pada alpha=0,05; {direction} secara deskriptif."
        )

    tests.sort(
        key=lambda test: abs(float(test["rank_biserial_effect"])),
        reverse=True,
    )
    significant = [test for test in tests if float(test["p_value_bh"]) < ALPHA]
    strongest = tests[0]
    largest_median_difference = max(
        tests,
        key=lambda test: abs(float(test["median_difference_rp_per_bulan"])),
    )

    return {
        "dataset": str(STAGING_PATH.relative_to(PROJECT_ROOT)),
        "cohort": f"{COHORT_FLAG} = 1",
        "target": TARGET,
        "facility_count_column": FACILITY_COUNT,
        "facility_count_components": len(COUNTED_FACILITIES),
        "additional_facilities_tested_outside_count": ["Wi-Fi"],
        "alpha": ALPHA,
        "multiple_testing_correction": "Benjamini-Hochberg (BH), 19 uji Mann-Whitney U",
        "audit": audit,
        "spearman": {
            "rho": rho,
            "p_value": spearman_p,
            "n": int(len(valid)),
            "interpretation": _interpret_spearman(rho, spearman_p),
        },
        "mann_whitney_tests": tests,
        "significant_facility_tests_after_bh": len(significant),
        "total_facility_tests": len(tests),
        "strongest_rank_biserial_effect": {
            "facility": strongest["facility"],
            "effect": strongest["rank_biserial_effect"],
            "median_difference_rp_per_bulan": strongest["median_difference_rp_per_bulan"],
        },
        "largest_absolute_median_difference": {
            "facility": largest_median_difference["facility"],
            "median_difference_rp_per_bulan": largest_median_difference[
                "median_difference_rp_per_bulan"
            ],
        },
        "limitations": [
            "Uji satu per satu tidak mengendalikan luas kamar, lokasi, atau fasilitas lain.",
            "Hasil adalah asosiasi/perbedaan kelompok, bukan bukti sebab-akibat.",
            "Interpretasi kelompok dengan jumlah observasi kecil perlu kehati-hatian.",
        ],
    }


def _create_figure(summary: dict[str, object]) -> None:
    tests = summary["mann_whitney_tests"]
    n_facilities = len(tests)
    y = np.arange(n_facilities)
    labels = [
        f"{test['facility']} (ada={test['n_present']}; tidak={test['n_absent']})"
        for test in tests
    ]

    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "axes.edgecolor": "#cbd5e1",
            "axes.labelcolor": COLORS["navy"],
            "text.color": COLORS["navy"],
            "xtick.color": COLORS["navy"],
            "ytick.color": COLORS["navy"],
        }
    )
    figure = plt.figure(figsize=(20, 16))
    grid = figure.add_gridspec(
        2,
        2,
        height_ratios=(0.8, 2.2),
        width_ratios=(1.25, 1.0),
        hspace=0.34,
        wspace=0.28,
    )
    correlation_axis = figure.add_subplot(grid[0, :])
    comparison_axis = figure.add_subplot(grid[1, 0])
    test_axis = figure.add_subplot(grid[1, 1], sharey=comparison_axis)

    valid_n = int(summary["spearman"]["n"])
    # A fixed jitter seed makes overlapping integer facility counts legible and reproducible.
    rng = np.random.default_rng(42)
    x_values = summary["_valid_facility_counts"]
    prices = summary["_valid_prices"]
    jittered_x = x_values + rng.uniform(-0.08, 0.08, size=len(x_values))
    correlation_axis.scatter(
        jittered_x,
        prices,
        s=23,
        color=COLORS["blue"],
        alpha=0.30,
        edgecolors="none",
        label="Observasi kos",
        rasterized=True,
    )
    median_by_count = (
        pd.DataFrame({"count": x_values, "price": prices})
        .groupby("count", sort=True)["price"]
        .median()
    )
    correlation_axis.plot(
        median_by_count.index,
        median_by_count.values,
        color=COLORS["coral"],
        marker="o",
        linewidth=2.2,
        markersize=5,
        label="Median tarif per jumlah fasilitas",
    )
    correlation_axis.set_title(
        "Panel 1. Jumlah fasilitas dan harga sewa bulanan",
        loc="left",
        fontweight="bold",
        pad=10,
    )
    correlation_axis.set_xlabel("Jumlah fasilitas kamar dan kamar mandi (item)")
    correlation_axis.set_ylabel("Harga sewa bulanan (Rp/bulan)")
    correlation_axis.yaxis.set_major_formatter(FuncFormatter(_price_format))
    correlation_axis.set_xticks(
        range(int(np.min(x_values)), int(np.max(x_values)) + 1)
    )
    correlation_axis.grid(axis="y", alpha=0.25)
    correlation_axis.set_axisbelow(True)
    correlation_axis.legend(loc="upper right", frameon=True, fontsize=9)
    spearman = summary["spearman"]
    correlation_axis.text(
        0.015,
        0.96,
        (
            f"N={valid_n}   Spearman ρ={spearman['rho']:.3f}   "
            f"p{'<' if float(spearman['p_value']) < 0.001 else '='}"
            f"{_p_format(float(spearman['p_value'])).lstrip('<')}\n"
            f"{spearman['interpretation']}"
        ),
        transform=correlation_axis.transAxes,
        ha="left",
        va="top",
        fontsize=10,
        bbox={"boxstyle": "round,pad=0.45", "facecolor": "white", "alpha": 0.94},
    )

    comparison_axis.set_title(
        "Panel 2. Median dan rentang antarkuartil menurut fasilitas",
        loc="left",
        fontweight="bold",
        pad=10,
    )
    comparison_axis.set_yticks(y)
    comparison_axis.set_yticklabels(labels, fontsize=8.5)
    comparison_axis.invert_yaxis()
    comparison_axis.set_xlabel(
        "Harga sewa bulanan (Rp/bulan); titik = median, garis = Q1–Q3"
    )
    comparison_axis.xaxis.set_major_formatter(FuncFormatter(_price_format))
    comparison_axis.grid(axis="x", alpha=0.25)
    comparison_axis.set_axisbelow(True)
    for index, test in enumerate(tests):
        for offset, prefix, color in [
            (0.16, "absent", COLORS["slate"]),
            (-0.16, "present", COLORS["teal"]),
        ]:
            median = float(test[f"median_{prefix}_rp_per_bulan"])
            q1 = float(test[f"q1_{prefix}_rp_per_bulan"])
            q3 = float(test[f"q3_{prefix}_rp_per_bulan"])
            comparison_axis.hlines(
                index + offset,
                q1,
                q3,
                color=color,
                linewidth=2.2,
                alpha=0.88,
            )
            comparison_axis.plot(
                median,
                index + offset,
                marker="o",
                color=color,
                markersize=5,
            )
    comparison_axis.scatter([], [], color=COLORS["teal"], label="Ada")
    comparison_axis.scatter([], [], color=COLORS["slate"], label="Tidak ada")
    comparison_axis.legend(loc="lower right", fontsize=8, title="Fasilitas")

    test_axis.set_title(
        "Panel 3. Mann-Whitney U dan ukuran efek",
        loc="left",
        fontweight="bold",
        pad=10,
    )
    test_axis.axvline(0, color=COLORS["navy"], linewidth=1)
    for index, test in enumerate(tests):
        effect = float(test["rank_biserial_effect"])
        q_value = float(test["p_value_bh"])
        significant = q_value < ALPHA
        test_axis.barh(
            index,
            effect,
            height=0.58,
            color=COLORS["teal"] if significant else COLORS["pale"],
            edgecolor=COLORS["navy"] if significant else COLORS["slate"],
            linewidth=0.5,
        )
        q_label = (
            f"qBH<{_p_format(q_value).lstrip('<')}"
            if q_value < 0.001
            else f"qBH={_p_format(q_value)}"
        )
        test_axis.text(
            1.04,
            index,
            (
                f"U={float(test['mann_whitney_u']):,.0f}; "
                f"{q_label}{' *' if significant else ''}"
            ),
            va="center",
            ha="left",
            fontsize=8,
        )
    test_axis.set_xlim(-0.45, 1.95)
    test_axis.set_xlabel(
        "Efek rank-biserial (positif: kelompok ada cenderung lebih tinggi)"
    )
    test_axis.tick_params(axis="y", labelleft=False)
    test_axis.grid(axis="x", alpha=0.25)
    test_axis.set_axisbelow(True)
    test_axis.text(
        1.04,
        -0.9,
        "qBH",
        ha="left",
        va="bottom",
        fontsize=8,
        fontweight="bold",
    )

    figure.suptitle(
        "Hubungan Jumlah dan Jenis Fasilitas Kamar dengan Harga Sewa Kos",
        fontsize=16,
        fontweight="bold",
        color=COLORS["navy"],
        y=0.985,
    )
    figure.text(
        0.5,
        0.012,
        (
            "Sumber: survey_clean_v1.csv; accepted_for_analysis = 1. "
            "Uji Mann-Whitney dua sisi; qBH = p-value terkoreksi Benjamini-Hochberg "
            f"({len(tests)} pengujian); * signifikan pada α=0,05. "
            "Perbedaan/korelasi menunjukkan asosiasi, bukan sebab-akibat."
        ),
        ha="center",
        fontsize=8.5,
        color=COLORS["slate"],
    )
    figure.subplots_adjust(top=0.94, bottom=0.055, left=0.24, right=0.97)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    figure.savefig(FIGURE_PATH, dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(figure)
    if not FIGURE_PATH.is_file() or FIGURE_PATH.stat().st_size < 10_000:
        raise RuntimeError(f"Gambar tidak berhasil dihasilkan: {FIGURE_PATH}")


def run_analysis() -> dict[str, object]:
    if not STAGING_PATH.is_file():
        raise FileNotFoundError(f"Dataset staging tidak ditemukan: {STAGING_PATH}")

    frame = pd.read_csv(STAGING_PATH, low_memory=False)
    valid, audit = _validate_cohort(frame)
    summary = _analyze(valid, audit)
    summary["_valid_facility_counts"] = valid[FACILITY_COUNT].to_numpy(dtype=float)
    summary["_valid_prices"] = valid[TARGET].to_numpy(dtype=float)
    _create_figure(summary)
    summary.pop("_valid_facility_counts")
    summary.pop("_valid_prices")

    SUMMARY_PATH.write_text(
        json.dumps(summary, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    return summary


def _print_summary(summary: dict[str, object]) -> None:
    audit = summary["audit"]
    spearman = summary["spearman"]
    print(f"Dataset: {summary['dataset']}")
    print(
        f"Kohort accepted: {audit['accepted_rows']}; valid digunakan: "
        f"{audit['valid_rows_used']}; dikeluarkan: {audit['excluded_rows']} "
        f"(missing={audit['rows_with_missing_values']}, "
        f"invalid={audit['rows_with_invalid_values']})"
    )
    print(
        f"Spearman jumlah fasilitas vs harga: rho={spearman['rho']:.4f}, "
        f"p={spearman['p_value']:.4g}, n={spearman['n']}"
    )
    print(f"Interpretasi: {spearman['interpretation']}")
    print(
        f"Fasilitas signifikan setelah koreksi BH: "
        f"{summary['significant_facility_tests_after_bh']}/"
        f"{summary['total_facility_tests']} (alpha={ALPHA})"
    )
    print("\nFasilitas dengan efek rank-biserial terbesar:")
    print("Fasilitas | n ada/tidak | Median ada | Median tidak | Selisih median | efek | p | qBH")
    for test in summary["mann_whitney_tests"]:
        print(
            f"{test['facility']} | {test['n_present']}/{test['n_absent']} | "
            f"Rp{test['median_present_rp_per_bulan']:,.0f} | "
            f"Rp{test['median_absent_rp_per_bulan']:,.0f} | "
            f"Rp{test['median_difference_rp_per_bulan']:+,.0f} | "
            f"{test['rank_biserial_effect']:+.3f} | "
            f"{test['p_value']:.3g} | {test['p_value_bh']:.3g}"
        )
    strongest = summary["strongest_rank_biserial_effect"]
    largest_diff = summary["largest_absolute_median_difference"]
    print(
        f"\nEfek relatif terkuat: {strongest['facility']} "
        f"(rank-biserial={strongest['effect']:+.3f})."
    )
    print(
        f"Selisih median absolut terbesar: {largest_diff['facility']} "
        f"(Rp{largest_diff['median_difference_rp_per_bulan']:+,.0f}/bulan)."
    )
    print(f"Gambar: {FIGURE_PATH.relative_to(PROJECT_ROOT)}")
    print(f"Ringkasan statistik: {SUMMARY_PATH.relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    _print_summary(run_analysis())
