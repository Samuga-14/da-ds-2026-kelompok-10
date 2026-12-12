import unittest

import pandas as pd

from models.grouped_evaluation import DISTANCE_UNITS
from models.mlr_grouped_candidate import DEFAULT_CORE_FEATURES, design_pair


class GroupedHedonicDesignTest(unittest.TestCase):
    def test_missing_status_and_distances_use_training_only(self):
        def make_frame(districts, statuses, distances):
            frame = pd.DataFrame(0, index=range(len(districts)), columns=DEFAULT_CORE_FEATURES)
            frame["kecamatan"] = districts
            frame["status_penyewa_observed"] = statuses
            for column in DISTANCE_UNITS:
                frame[column] = distances
            return frame

        training = make_frame(
            ["Balige", "Balige", "Porsea"],
            ["Mahasiswa", "Mahasiswa", "Pekerja"],
            [100, 200, 1_000],
        )
        evaluation = make_frame(
            ["Balige", "Porsea", "Kecamatan baru", "Kecamatan baru"],
            [None, None, None, "Keluarga"],
            [None, None, None, 90_000],
        )
        fit, scored = design_pair(training, evaluation)

        self.assertEqual(list(fit.columns), list(scored.columns))
        self.assertIn("kec_Porsea", scored.columns)
        self.assertNotIn("kec_Kecamatan baru", scored.columns)
        self.assertEqual(scored["jarak_jalan_raya_m"].tolist(), [150, 1_000, 200, 90_000])
        self.assertEqual(scored["penyewa_mahasiswa"].tolist(), [1, 0, 1, 0])
        self.assertEqual(scored["penyewa_keluarga"].tolist(), [0, 0, 0, 1])


if __name__ == "__main__":
    unittest.main()
