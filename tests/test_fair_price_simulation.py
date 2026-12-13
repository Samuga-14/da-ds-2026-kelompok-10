import math
import unittest
from unittest import mock

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression

from backend.api import http as server
from models.features import FEATURE_COLS
from services.analytics_service import (
    classify_fair_price,
    enrich_price_analysis,
    get_storytelling_insights,
    simulate_facility_upgrades,
)


class _ConstantModel:
    def __init__(self, value):
        self.value = float(value)

    def predict(self, df):
        return np.full(len(df), self.value, dtype=float)


class FairPriceAndSimulationTests(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(42)
        X = pd.DataFrame(rng.random((30, len(FEATURE_COLS))), columns=FEATURE_COLS)
        y = 550000 + X["is_ac"] * 350000 + X["km_dalam"] * 150000 + X["is_wifi"] * 100000
        self.model = LinearRegression().fit(X, y)
        self.models = {
            "Linear Regression (Baseline)": self.model,
            "Ridge Regression (L2 Tuned)": _ConstantModel(600000),
            "Random Forest Regressor (Tuned)": _ConstantModel(650000),
            "Gradient Boosting (Tuned)": _ConstantModel(700000),
        }

    def test_classify_fair_price_categories_and_inclusive_boundaries(self):
        # Exact inclusive boundaries: -6.00% and +6.00% are Wajar
        exact_low = classify_fair_price(94000, 100000, reference_model="Gradient Boosting (Tuned)")
        self.assertEqual(exact_low["selisih_persen"], -6.0)
        self.assertEqual(exact_low["kategori_harga"], "wajar")
        self.assertEqual(exact_low["warna_indikator"], "blue")
        self.assertEqual(exact_low["reference_model"], "Gradient Boosting (Tuned)")

        exact_high = classify_fair_price(106000, 100000, reference_model="Gradient Boosting (Tuned)")
        self.assertEqual(exact_high["selisih_persen"], 6.0)
        self.assertEqual(exact_high["kategori_harga"], "wajar")
        self.assertEqual(exact_high["warna_indikator"], "blue")

        # Just outside after 2-decimal rounding
        under = classify_fair_price(93990, 100000)
        self.assertEqual(under["selisih_persen"], -6.01)
        self.assertEqual(under["kategori_harga"], "murah")
        self.assertEqual(under["warna_indikator"], "emerald")
        self.assertIn("Underpriced", under["status_kewajaran"])

        over = classify_fair_price(106010, 100000)
        self.assertEqual(over["selisih_persen"], 6.01)
        self.assertEqual(over["kategori_harga"], "mahal")
        self.assertEqual(over["warna_indikator"], "rose")
        self.assertIn("Overpriced", over["status_kewajaran"])

        # Rounding boundary: 106004 / 100000 -> +6.004% rounds to +6.00% -> Wajar
        rounded_fair = classify_fair_price(106004, 100000)
        self.assertEqual(rounded_fair["selisih_persen"], 6.0)
        self.assertEqual(rounded_fair["kategori_harga"], "wajar")

    def test_classify_fair_price_rejects_invalid_or_nonpositive_inputs(self):
        for actual, ref in [
            (0, 700000),
            (-50000, 700000),
            (700000, 0),
            (700000, -1000),
            (math.nan, 700000),
            (700000, math.inf),
            ("abc", 700000),
            (True, 700000),
        ]:
            with self.assertRaises(ValueError):
                classify_fair_price(actual, ref)

    def test_enrich_price_analysis_uses_manifest_reference_model_not_pred_rf(self):
        row = {col: 1.0 for col in FEATURE_COLS}
        row["harga_bulanan_norm"] = 700000.0
        df = pd.DataFrame([row])

        enriched = enrich_price_analysis(
            df,
            self.models,
            reference_algorithm="Gradient Boosting (Tuned)",
        )
        # Actual 700k vs GB 700k -> 0.0% Wajar (whereas vs RF 650k would be +7.69% Mahal)
        self.assertEqual(int(enriched.loc[0, "pred_reference"]), 700000)
        self.assertEqual(enriched.loc[0, "reference_model"], "Gradient Boosting (Tuned)")
        self.assertEqual(enriched.loc[0, "kategori_harga"], "wajar")
        self.assertEqual(enriched.loc[0, "warna_indikator"], "blue")
        self.assertEqual(float(enriched.loc[0, "selisih_persen"]), 0.0)

    def test_simulate_facility_upgrades_same_estimator_empty_and_already_active(self):
        base = {"is_ac": 0, "km_dalam": 1, "is_wifi": 0}
        result = simulate_facility_upgrades(
            base,
            self.model,
            candidate_upgrades=["is_ac", "km_dalam", "is_wifi"],
            model_name="Gradient Boosting (Tuned)",
        )
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["simulation_algorithm"], "Gradient Boosting (Tuned)")
        self.assertEqual(len(result["simulations"]), 3)
        self.assertGreater(result["combined_upgrade_monthly_rp"], result["baseline_monthly_rp"])
        km_sim = next(s for s in result["simulations"] if s["feature"] == "km_dalam")
        self.assertTrue(km_sim["previously_active"])
        self.assertEqual(km_sim["delta_monthly_rp"], 0)
        self.assertIn("limitations", result)

        # Empty upgrade list keeps baseline unchanged
        empty_res = simulate_facility_upgrades(base, self.model, candidate_upgrades=[])
        self.assertEqual(empty_res["simulations"], [])
        self.assertEqual(empty_res["combined_upgrade_monthly_rp"], empty_res["baseline_monthly_rp"])
        self.assertEqual(empty_res["combined_delta_rp"], 0)

    def test_predict_and_simulate_separate_selected_algorithm_from_manifest_reference(self):
        bundle = {
            "all_models": self.models,
            "best_algorithm": "Gradient Boosting (Tuned)",
            "metrics": {name: {"MAE": 75000} for name in self.models},
            "sklearn_version": "1.9.1",
        }
        with mock.patch.object(server, "load_model_bundle", return_value=bundle):
            # User selects Ridge (600k), manifest reference is GB (700k), actual is 700k -> Wajar!
            pred_res = server.predict_single_kos(
                {"algorithm": "Ridge Regression (L2 Tuned)", "actual_monthly_rp": 700000}
            )
            self.assertEqual(pred_res["selected_algorithm"], "Ridge Regression (L2 Tuned)")
            self.assertEqual(pred_res["predicted_monthly_rp"], 600000)
            self.assertEqual(pred_res["reference_algorithm"], "Gradient Boosting (Tuned)")
            self.assertEqual(pred_res["reference_monthly_rp"], 700000)
            self.assertEqual(pred_res["fair_price_evaluation"]["kategori_harga"], "wajar")
            self.assertEqual(
                pred_res["fair_price_evaluation"]["reference_model"],
                "Gradient Boosting (Tuned)",
            )

            sim_res = server.simulate_kos_facilities(
                {
                    "algorithm": "Ridge Regression (L2 Tuned)",
                    "actual_monthly_rp": 700000,
                    "upgrades": ["is_ac"],
                }
            )
            self.assertEqual(sim_res["selected_algorithm"], "Ridge Regression (L2 Tuned)")
            self.assertEqual(sim_res["baseline_monthly_rp"], 600000)
            self.assertEqual(sim_res["reference_algorithm"], "Gradient Boosting (Tuned)")
            self.assertEqual(sim_res["reference_monthly_rp"], 700000)
            self.assertEqual(sim_res["fair_price_evaluation"]["kategori_harga"], "wajar")

            # Invalid actual_monthly_rp rejected with RequestValidationError
            with self.assertRaises(server.RequestValidationError):
                server.simulate_kos_facilities({"actual_monthly_rp": 0})

    def test_storytelling_insights_contains_required_sections(self):
        small_df = pd.DataFrame({
            "kecamatan": ["Balige", "Laguboti", "Porsea", "Balige"],
            "harga_bulanan_norm": [700000, 725000, 725000, 650000],
            "status_kewajaran": [
                "Fair Price (Harga Wajar)",
                "Fair Price (Harga Wajar)",
                "Underpriced (Sangat Hemat)",
                "Overpriced (Kemahalan)",
            ],
        })
        small_story = get_storytelling_insights(small_df)
        self.assertEqual(small_story["status"], "ok")
        # Policy #42: cohort below MIN_PUBLIC_GROUP (10) suppresses findings
        self.assertEqual(small_story["key_findings"], [])

        df = pd.DataFrame({
            "kecamatan": ["Balige"] * 12 + ["Laguboti"] * 12,
            "harga_bulanan_norm": [600000] * 12 + [800000] * 12,
            "luas_kamar_m2": [9.0] * 12 + [15.0] * 12,
            "jumlah_lantai": [1] * 12 + [2] * 12,
            "is_ac": [0] * 12 + [1] * 12,
            "km_dalam": [0] * 12 + [1] * 12,
            "is_wifi": [0] * 12 + [1] * 12,
            "jumlah_fasilitas": [3] * 12 + [8] * 12,
            "keamanan_kos": ["Tidak Ada"] * 12 + ["CCTV"] * 12,
            "lahan_parkir": ["Motor Saja"] * 12 + ["Mobil & Motor"] * 12,
            "aturan_jam_malam_masuk": ["Ada Batas Jam Malam"] * 12 + ["Bebas 24 Jam"] * 12,
            "jarak_jalan_raya_m": [400] * 12 + [100] * 12,
            "status_kewajaran": ["Fair Price (Harga Wajar)"] * 24,
        })
        story = get_storytelling_insights(df)
        self.assertEqual(story["status"], "ok")
        self.assertGreaterEqual(len(story["key_findings"]), 4)
        self.assertIn("untuk_penyewa", story["recommendations"])
        self.assertIn("untuk_pemilik_kos", story["recommendations"])


if __name__ == "__main__":
    unittest.main()
