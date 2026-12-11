
"""Unit tests for MLR residual analysis (Issue #38)."""

import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import matplotlib
matplotlib.use("Agg")

import numpy as np
import pandas as pd

# Ensure project root can be imported.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from reports.plot_mlr_residual import (
    build_residual_frame,
    select_extreme_residuals,
    run_analysis,
)


class MLRResidualTests(unittest.TestCase):

    def test_residual_is_actual_minus_predicted(self):
        """Residual must equal actual price minus predicted price."""

        actual = [100_000, 150_000, 200_000]
        predicted = [90_000, 160_000, 180_000]

        result = build_residual_frame(actual, predicted)

        expected = np.array([10_000, -10_000, 20_000])

        np.testing.assert_allclose(
            result["residual"].to_numpy(),
            expected,
        )

    def test_identifier_columns_are_preserved(self):
        """Kos identifiers must remain attached to their residuals."""

        identifiers = pd.DataFrame({
            "nama_kost": ["Kos A", "Kos B"],
            "kecamatan": ["Balige", "Laguboti"],
        })

        result = build_residual_frame(
            [300_000, 400_000],
            [250_000, 450_000],
            identifiers,
        )

        self.assertEqual(result.loc[0, "nama_kost"], "Kos A")
        self.assertEqual(result.loc[1, "nama_kost"], "Kos B")
        self.assertEqual(result.loc[0, "residual"], 50_000)

    def test_mismatched_actual_and_prediction_lengths_rejected(self):
        """Actual and prediction arrays must have equal lengths."""

        with self.assertRaises(ValueError):
            build_residual_frame(
                [100_000, 200_000],
                [90_000],
            )

    def test_empty_residual_data_rejected(self):
        """Empty input must not produce a residual table."""

        with self.assertRaises(ValueError):
            build_residual_frame([], [])

    def test_non_finite_values_rejected(self):
        """NaN and infinite values must be rejected."""

        with self.assertRaises(ValueError):
            build_residual_frame(
                [100_000, np.nan],
                [90_000, 80_000],
            )

    def test_extreme_positive_and_negative_residuals(self):
        """Largest positive and negative errors must be selected correctly."""

        data = pd.DataFrame({
            "nama_kost": ["A", "B", "C", "D"],
            "harga_aktual": [110, 80, 130, 90],
            "harga_prediksi": [100, 100, 100, 100],
            "residual": [10, -20, 30, -10],
        })

        positive, negative = select_extreme_residuals(
            data,
            top_n=1,
        )

        self.assertEqual(positive.iloc[0]["nama_kost"], "C")
        self.assertEqual(positive.iloc[0]["residual"], 30)

        self.assertEqual(negative.iloc[0]["nama_kost"], "B")
        self.assertEqual(negative.iloc[0]["residual"], -20)

    def test_invalid_top_n_rejected(self):
        """The requested number of extreme cases must be positive."""

        data = pd.DataFrame({"residual": [10, -10]})

        with self.assertRaises(ValueError):
            select_extreme_residuals(data, top_n=0)

    def test_real_mlr_analysis_generates_outputs(self):
        """Full MLR residual workflow must run on the project dataset."""

        with TemporaryDirectory() as temp_dir:
            result = run_analysis(
                output_dir=Path(temp_dir),
                top_n=5,
            )

            residuals = result["residual_df"]["residual"]

            # Verify the complete test dataset was evaluated.
            self.assertEqual(
                len(residuals),
                result["summary"]["test_rows"],
            )

            self.assertEqual(
                result["summary"]["model_ready_rows"],
                523,
            )

            self.assertEqual(
                result["summary"]["test_rows"],
                105,
            )

            # Every residual must be a valid finite number.
            self.assertTrue(np.isfinite(residuals).all())

            # The test residual mean should be small relative
            # to the spread of residual errors.
            mean_error = abs(float(residuals.mean()))
            residual_std = float(residuals.std(ddof=0))

            self.assertLess(
                mean_error,
                max(10_000, residual_std * 0.25),
            )

            # Both plot files must be generated.
            self.assertTrue(result["scatter_path"].is_file())
            self.assertTrue(result["residual_path"].is_file())

            self.assertGreater(result["scatter_path"].stat().st_size, 0)
            self.assertGreater(result["residual_path"].stat().st_size, 0)

            # The CSV must contain five positive and five negative cases.
            self.assertEqual(len(result["overpriced"]), 5)
            self.assertEqual(len(result["worth_it"]), 5)
            self.assertEqual(len(pd.read_csv(result["csv_path"])), 10)


if __name__ == "__main__":
    unittest.main()
