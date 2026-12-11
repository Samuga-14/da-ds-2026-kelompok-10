import sys
import unittest
from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE_DIR / "models"))

import features_candidate as fc


def make_candidate_frame(row_count=20):
    rows = []
    for index in range(row_count):
        rows.append({
            "id_kost": f"KOST_{index + 1:04d}",
            "luas_kamar_m2": 10.0 + index,
            "jumlah_lantai": 1 + (index % 3),
            "jarak_ke_kampus_kantor_sekolah_terdekat_km": 1.0,
            "jarak_ke_pasar_km": 2.0,
            "jarak_krusial_km": 3.0,
            "jarak_laundry_m": 100.0,
            "jarak_ibadah_m": 200.0,
            "jarak_pusat_kota_m": 300.0,
            "jarak_ke_jalan_raya_m": 400.0,
            "is_ac": index % 2,
            "km_dalam": 1,
            "is_wifi": 1,
            "parkir_mobil": index % 2,
            "dapur_pribadi": 0,
            "dapur_bersama": 1,
            "keamanan_penjaga": 1,
            "keamanan_cctv": 0,
            "bebas_24jam": 1,
            "listrik_termasuk": 0,
            "ada_lemari": 1,
            "ada_kasur": 1,
            "ada_tv": index % 2,
            "ada_meja_belajar": 1,
            "kloset_duduk": 1,
            "ada_shower": 1,
            "ada_water_heater": 0,
            "kecamatan": "Balige" if index % 2 == 0 else "Laguboti",
            "kategori_penghuni": "Putra" if index % 2 == 0 else "Putri",
            "sumber_air_utama": "Air PDAM",
            "kapasitas_kamar": "1 orang",
            "area_tempat_makan": "Jauh (harus menggunakan kendaraan)",
            "is_tahunan": index % 2,
            "harga_bulanan_norm": 500_000.0 + index * 10_000,
            "model_ready": 1,
        })
    return pd.DataFrame(rows)


def make_security_source(categories):
    row_count = len(categories)
    return pd.DataFrame({
        "ac_non_ac": ["non-ac"] * row_count,
        "tipe_kamar_mandi": ["luar"] * row_count,
        "wifi_non_wifi": ["non-wifi"] * row_count,
        "lahan_parkir": ["Motor Saja"] * row_count,
        "dapur": ["tidak ada"] * row_count,
        "keamanan_kos": categories,
        "aturan_jam_malam_masuk": ["Ada Batas Jam Malam"] * row_count,
        "skema_biaya_listrik": ["token sendiri"] * row_count,
        "is_tahunan": [0] * row_count,
    })


class CandidateFeaturesTests(unittest.TestCase):
    def test_explicit_references_remove_baseline_columns(self):
        df = make_candidate_frame()
        X = fc.build_features(df)

        self.assertNotIn("kecamatan_Balige", X.columns)
        self.assertNotIn("kategori_penghuni_Putra", X.columns)
        self.assertNotIn("sumber_air_utama_Air PDAM", X.columns)
        self.assertNotIn("kapasitas_kamar_1 orang", X.columns)
        self.assertNotIn(
            "area_tempat_makan_Jauh (harus menggunakan kendaraan)",
            X.columns,
        )
        self.assertIn("kecamatan_Laguboti", X.columns)

    def test_model_ready_rejects_empty_target_and_features(self):
        df = make_candidate_frame(3)
        df.loc[1, "harga_bulanan_norm"] = 0
        df.loc[2, "luas_kamar_m2"] = None

        ready = fc.select_model_ready(df)

        self.assertEqual(ready["id_kost"].tolist(), ["KOST_0001"])

    def test_security_flags_match_all_warehouse_categories(self):
        source = make_security_source([
            "CCTV",
            "Penjaga & CCTV",
            "Penjaga/Satpam",
            "Tidak Ada",
        ])

        flagged = fc.add_binary_flags(source)

        self.assertEqual(flagged["keamanan_penjaga"].tolist(), [0, 1, 1, 0])
        self.assertEqual(flagged["keamanan_cctv"].tolist(), [1, 1, 0, 0])

    def test_encoding_aligns_batches_when_baseline_is_absent(self):
        training = make_candidate_frame()
        training.loc[1, "sumber_air_utama"] = "Air Sumur Bor"
        training.loc[1, "kapasitas_kamar"] = "2 orang"
        training.loc[1, "area_tempat_makan"] = "Cukup dekat (perlu kendaraan sebentar)"
        columns = list(fc.build_features(training).columns)

        prediction_batch = training.loc[[1]].copy()
        encoded = fc.build_features(prediction_batch, columns=columns)

        self.assertEqual(list(encoded.columns), columns)
        self.assertEqual(encoded.shape, (1, len(columns)))
        self.assertEqual(encoded.loc[1, "kecamatan_Laguboti"], 1)
        self.assertEqual(encoded.loc[1, "kategori_penghuni_Putri"], 1)
        self.assertEqual(encoded.loc[1, "sumber_air_utama_Air Sumur Bor"], 1)
        self.assertEqual(encoded.loc[1, "kapasitas_kamar_2 orang"], 1)

    def test_encoding_rejects_categories_unknown_to_training_schema(self):
        training = make_candidate_frame()
        training.loc[1, "sumber_air_utama"] = "Air Sumur Bor"
        columns = list(fc.build_features(training).columns)
        prediction = training.loc[[1]].copy()
        prediction["sumber_air_utama"] = "Air Hujan"

        with self.assertRaisesRegex(ValueError, "Kategori tidak dikenal.*Air Hujan"):
            fc.build_features(prediction, columns=columns)

    def test_split_is_reproducible_and_preserves_ids(self):
        df = make_candidate_frame(40)
        first = fc.make_split(df)
        second = fc.make_split(df)

        self.assertEqual(len(first["X_train"]), 32)
        self.assertEqual(len(first["X_test"]), 8)
        self.assertEqual(first["ids_train"], second["ids_train"])
        self.assertEqual(first["ids_test"], second["ids_test"])
        self.assertEqual(set(first["ids_train"]) & set(first["ids_test"]), set())

    def test_leakage_check_rejects_target_columns(self):
        with self.assertRaisesRegex(ValueError, "Kolom terlarang"):
            fc.check_no_leakage(["luas_kamar_m2", "harga_bulanan_norm"])

    def test_leakage_check_rejects_raw_rent_price(self):
        with self.assertRaisesRegex(ValueError, "harga_sewa"):
            fc.check_no_leakage(["luas_kamar_m2", "harga_sewa"])

    def test_leakage_check_rejects_quality_metadata(self):
        for column in ("rejection_reason", "accepted_for_analysis", "model_ready"):
            with self.subTest(column=column):
                with self.assertRaisesRegex(ValueError, column):
                    fc.check_no_leakage([column])


if __name__ == "__main__":
    unittest.main()
