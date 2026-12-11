import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd

from reports import analisis_jarak_meter, eda_survey_quality


ROOT = Path(__file__).resolve().parents[1]


class InteractiveReportChartTests(unittest.TestCase):
    def assert_interactive_html(self, paths):
        self.assertTrue(paths)
        for path in paths:
            path = Path(path)
            self.assertEqual(path.suffix, ".html")
            self.assertTrue(path.is_file(), path)
            self.assertIn("Plotly.newPlot", path.read_text(encoding="utf-8"))

    def test_report_documents_link_interactive_html_instead_of_image_figures(self):
        for relative_path in [
            "docs/analisis-jarak-aksesibilitas.md",
            "docs/data-quality-report.md",
        ]:
            markdown = (ROOT / relative_path).read_text(encoding="utf-8")
            self.assertNotIn("![", markdown, relative_path)
            self.assertIn(".html)", markdown, relative_path)
            self.assertNotIn(".png", markdown, relative_path)

    def test_quality_report_generates_five_interactive_charts(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            project = Path(temporary_directory)
            raw_path = project / "data" / "raw" / "data_fix.csv"
            raw_path.parent.mkdir(parents=True)
            raw = pd.DataFrame({
                "Ada pendingin ruangan (AC)": ["Ada", "Tidak Ada", "Ada", "Tidak Ada", "Ada"],
                "Kolom opsional": ["terisi", "", None, "terisi", "terisi"],
            })
            raw.to_csv(raw_path, index=False)
            staging = pd.DataFrame({
                "accepted_for_analysis": [1, 1, 1, 0],
                "model_ready": [1, 1, 0, 0],
                "exact_duplicate": [0, 0, 0, 0],
                "duplicate_logis": [0, 0, 1, 0],
                "price_anomaly_iqr": [0, 0, 1, 0],
                "luas_kamar_m2": [10, 12, 14, None],
                "harga_bulanan_norm": [500000, 700000, 1500000, None],
                "jumlah_lantai": [1, 2, 9, None],
                "rejection_reason": ["", "", "", "kos tidak beroperasi"],
                "ac": [1, 0, 1, 0],
            })
            report = {
                "missing_cells_by_column": {},
                "price_iqr_bounds": {"lower": 100000, "upper": 1300000},
                "logical_cleaning_actions": {"dropped_kos_duplicate_rows": 1},
                "exact_duplicates": 0,
            }
            figure_dir = project / "reports" / "figures" / "survey-quality"
            with (
                patch.object(eda_survey_quality, "PROJECT_ROOT", project),
                patch.object(eda_survey_quality, "FIGURE_DIR", figure_dir),
                patch.object(eda_survey_quality, "normalize_survey", return_value=(staging, report)),
            ):
                result = eda_survey_quality.run_quality_eda()

            self.assertEqual(len(result["figures"]), 5)
            self.assert_interactive_html(result["figures"])
            funnel = Path(result["figures"][1]).read_text(encoding="utf-8")
            self.assertIn("Respons sumber", funnel)
            self.assertIn("Lolos normalisasi", funnel)
            self.assertIn('"y":[5,4,3,2]', funnel)

    def test_distance_report_generates_two_interactive_charts_and_links(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            project = Path(temporary_directory)
            staging_path = project / "survey.csv"
            figure_dir = project / "figures"
            doc_path = project / "analysis.md"
            summary_path = project / "summary.json"
            rows = []
            distances = [100, 700, 2000, 4000]
            tiers = [
                analisis_jarak_meter.TIER_ORDER[0],
                analisis_jarak_meter.TIER_ORDER[1],
                analisis_jarak_meter.TIER_ORDER[2],
                analisis_jarak_meter.TIER_ORDER[3],
            ]
            for index in range(4):
                row = {
                    "accepted_for_analysis": 1,
                    "harga_bulanan_norm": 500000 + index * 100000,
                    "desa_kelurahan": "Sitoluama" if index == 0 else "Balige",
                }
                for distance_column, class_column, _ in analisis_jarak_meter.DISTANCE_SPECS:
                    row[distance_column] = distances[index]
                    row[class_column] = tiers[index]
                rows.append(row)
            pd.DataFrame(rows).to_csv(staging_path, index=False)

            with (
                patch.object(analisis_jarak_meter, "STAGING_PATH", staging_path),
                patch.object(analisis_jarak_meter, "FIG_DIR", figure_dir),
                patch.object(analisis_jarak_meter, "DOC_PATH", doc_path),
                patch.object(analisis_jarak_meter, "JSON_PATH", summary_path),
            ):
                analisis_jarak_meter.run_analysis()

            charts = [
                figure_dir / "01_korelasi_spearman_7_jarak_meter.html",
                figure_dir / "02_tarif_berdasarkan_klasifikasi_jarak.html",
            ]
            self.assert_interactive_html(charts)
            markdown = doc_path.read_text(encoding="utf-8")
            self.assertNotIn("![", markdown)
            self.assertIn("01_korelasi_spearman_7_jarak_meter.html", markdown)
            self.assertIn("02_tarif_berdasarkan_klasifikasi_jarak.html", markdown)
            self.assertIn("$\\rho = +1,0000$", markdown)


if __name__ == "__main__":
    unittest.main()
