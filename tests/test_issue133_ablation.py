import tempfile
import unittest
from argparse import Namespace
from pathlib import Path
from unittest.mock import patch

import pandas as pd

from models.grouped_evaluation import build_grouped_split
from reports import ablation_issue133 as ablation


class Issue133AblationTests(unittest.TestCase):
    def setUp(self):
        self.rows = pd.DataFrame(
            [
                (f"K_{i:02d}_{room}", f"Kos {i}", f"Kecamatan {i % 4}", "Desa", 500_000 + i)
                for i in range(16)
                for room in range(2)
            ],
            columns=["id_kost", "nama_kost", "kecamatan", "desa_kelurahan", "harga_bulanan_norm"],
        )
        self.manifest = build_grouped_split(self.rows)

    def test_rejects_split_whose_group_ids_do_not_match_property_keys(self):
        manifest = self.manifest.copy()
        group = manifest.loc[0, "grup_kos"]
        manifest.loc[manifest["grup_kos"].eq(group), "grup_kos"] = "GRP_altered"
        with self.assertRaisesRegex(ValueError, "does not match the property groups"):
            ablation.verify_split(self.rows, manifest)

    def test_cross_validation_and_district_validation_reserve_test_rows(self):
        test_ids = set(self.manifest.loc[self.manifest["bagian"].eq("test"), "id_kost"])
        validations = []

        def evaluate(fit, validation, builder, columns):
            self.assertTrue(test_ids.isdisjoint(fit["id_kost"]))
            self.assertTrue(test_ids.isdisjoint(validation["id_kost"]))
            self.assertTrue(set(fit["grup_kos"]).isdisjoint(validation["grup_kos"]))
            self.assertIs(builder, ablation.build_fold_features)
            validations.append((set(fit["kecamatan"]), set(validation["kecamatan"]), len(columns)))
            return 10_000.0

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            split_path = path / "split.csv"
            self.manifest.to_csv(split_path, index=False)
            output = path / "results"
            with (
                patch.object(ablation, "load_evaluation_rows", return_value=self.rows),
                patch.object(ablation, "evaluate", side_effect=evaluate),
            ):
                ablation.run(Namespace(split=split_path, output=output, include_price_outliers=False))
            self.assertTrue((output / "protocol.json").is_file())

        self.assertEqual([n for _, _, n in validations[:15]], [21, 8, 16] * 5)
        district_scopes = validations[15:]
        expected_districts = set(
            self.rows.loc[~self.rows["id_kost"].isin(test_ids), "kecamatan"]
        )
        self.assertEqual(len(district_scopes), len(expected_districts))
        self.assertEqual(set().union(*(held for _, held, _ in district_scopes)), expected_districts)
        for train, held, n_columns in district_scopes:
            self.assertEqual(len(held), 1)
            self.assertTrue(train.isdisjoint(held))
            self.assertEqual(n_columns, 21)
