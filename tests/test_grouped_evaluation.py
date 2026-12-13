import unittest

import numpy as np
import pandas as pd

from models.grouped_evaluation import DISTANCE_UNITS, build_grouped_split, impute_fold_distances


class GroupedEvaluationTests(unittest.TestCase):
    def test_property_stays_together_in_holdout_and_validation_folds(self):
        values = [
            (f"KOST_{key:02d}_{room}", f"Kos {key}" if room == 0 else f" KOS  {key} ", "Balige", "Desa A")
            for key in range(18)
            for room in range(2)
        ]
        rows = pd.DataFrame(values, columns=["id_kost", "nama_kost", "kecamatan", "desa_kelurahan"])
        split = build_grouped_split(rows)
        pd.testing.assert_frame_equal(split, build_grouped_split(rows.iloc[::-1]))
        self.assertEqual(split["grup_kos"].nunique(), 18)
        self.assertTrue(split.groupby("grup_kos")["bagian"].nunique().eq(1).all())
        fitted = split[split["bagian"].eq("train")]
        self.assertTrue(fitted.groupby("grup_kos")["fold_cv"].nunique().eq(1).all())
        self.assertEqual(set(fitted["fold_cv"]), {1, 2, 3, 4, 5})
        self.assertTrue(split.loc[split["bagian"].eq("test"), "fold_cv"].isna().all())

    def test_imputation_uses_training_district_and_global_statistics(self):
        training = pd.DataFrame({
            "kecamatan": ["Balige", "Balige", "Laguboti", "Laguboti"],
            **{name: [100.0, 300.0, 800.0, np.nan] for name in DISTANCE_UNITS},
        })
        validation = pd.DataFrame({
            "kecamatan": ["Balige", "Porsea", "Porsea"],
            **{name: [np.nan, np.nan, 90_000.0] for name in DISTANCE_UNITS},
        })
        prepared, evaluated = impute_fold_distances(training, validation)
        for meters, (feature, divisor) in DISTANCE_UNITS.items():
            self.assertEqual(prepared[meters].tolist(), [100.0, 300.0, 800.0, 800.0])
            self.assertEqual(evaluated[meters].tolist(), [200.0, 300.0, 90_000.0])
            self.assertEqual(evaluated[feature].tolist(), [200 / divisor, 300 / divisor, 90_000 / divisor])
            self.assertTrue(training[meters].isna().iloc[-1])
            self.assertTrue(validation[meters].isna().iloc[0])


if __name__ == "__main__":
    unittest.main()
