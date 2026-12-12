import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE_DIR / "etl"))

from normalize_survey import (
    RAW_PATH,
    STAGING_PATH,
    classify_distance_meters,
    clean_bedroom_facilities,
    kos_comparison_key,
    normalize_kos_name,
    normalize_security,
    numeric_value,
    parse_campus_distance,
    parse_distance_meters,
    parse_extra_cost,
    parse_floor,
    parse_rent_price,
    parse_room_area,
    unify_kos_names_by_kecamatan,
    normalize_survey,
)
import normalize_survey as normalize_survey_module
from models.mlr_hedonic import COEFFICIENTS_OUTPUT_PATH, fit_mlr_hedonic


class SurveyNormalizationTests(unittest.TestCase):
    def test_numeric_value_accepts_common_survey_formats(self):
        self.assertEqual(numeric_value("40.000"), 40000.0)
        self.assertEqual(numeric_value("550000"), 550000.0)
        self.assertTrue(pd.isna(numeric_value("tidak ada")))

    def test_parse_room_area_handles_multiplication_1d_shorthand_and_typo(self):
        self.assertEqual(parse_room_area("4×4"), 16.0)
        self.assertEqual(parse_room_area("4*3"), 12.0)
        self.assertEqual(parse_room_area("3,5x5"), 17.5)
        self.assertEqual(parse_room_area("3x6 m2"), 18.0)
        self.assertEqual(parse_room_area("3"), 9.0)
        self.assertEqual(parse_room_area("4 m"), 16.0)
        self.assertEqual(parse_room_area("2000"), 200.0)

    def test_parse_floor_maps_basement_and_high_floors(self):
        self.assertEqual(parse_floor("bawah tanah"), (1.0, "1"))
        self.assertEqual(parse_floor("9"), (4.0, "4"))
        self.assertEqual(parse_floor("4"), (4.0, "4"))
        self.assertEqual(parse_floor("2"), (2.0, "2"))

    def test_parse_rent_price_scales_shorthand_and_strips_dots(self):
        self.assertEqual(parse_rent_price("7", is_annual=1), 7_000_000.0)
        self.assertEqual(parse_rent_price("7", is_annual=0), 700_000.0)
        self.assertEqual(parse_rent_price("700", is_annual=0), 700_000.0)
        self.assertEqual(parse_rent_price("70000", is_annual=0), 700_000.0)
        self.assertEqual(parse_rent_price("60000", is_annual=0), 600_000.0)
        self.assertEqual(parse_rent_price("700.000", is_annual=0), 700_000.0)
        self.assertEqual(parse_rent_price("2.000.000", is_annual=1), 2_000_000.0)

    def test_parse_campus_and_facility_distance_in_meters(self):
        dest, meters = parse_campus_distance("1,5 km")
        self.assertEqual(meters, 1500.0)
        self.assertEqual(classify_distance_meters(meters), "Sedang (1001 - 3000 m)")
        dest2, meters2 = parse_campus_distance("Kampus IT Del 450")
        self.assertEqual(dest2, "Kampus IT Del")
        self.assertEqual(meters2, 450.0)
        self.assertEqual(classify_distance_meters(meters2), "Sangat Dekat (<= 500 m)")
        self.assertTrue(pd.isna(parse_distance_meters("0", allow_zero=False)))
        self.assertEqual(parse_distance_meters("0", allow_zero=True), 0.0)

    def test_normalize_security_merges_cctv_saja_into_cctv(self):
        self.assertEqual(normalize_security("CCTV Saja"), "CCTV")
        self.assertEqual(normalize_security("CCTV"), "CCTV")
        self.assertEqual(normalize_security("Penjaga & CCTV"), "Penjaga & CCTV")
        self.assertEqual(normalize_security("Penjaga/Satpam"), "Penjaga/Satpam")

    def test_parse_extra_cost_and_logical_facility_cleaning(self):
        self.assertEqual(parse_extra_cost("100rb uang token listrik ", "Ada"), 100_000.0)
        self.assertEqual(parse_extra_cost("40", "Ada"), 40_000.0)
        self.assertEqual(parse_extra_cost("8150000", "Tidak"), 0.0)
        self.assertEqual(normalize_kos_name("Kos  birong"), "Kos Birong")
        self.assertEqual(
            clean_bedroom_facilities(
                "Ventilasi Jendela, Gorden, Kamar Kosong (Jika tidak ada fasilitas dalam kamar yang tersedia)"
            ),
            "Ventilasi Jendela, Gorden",
        )

    def test_unify_kos_names_by_kecamatan_merges_spelling_variants(self):
        self.assertEqual(kos_comparison_key("Kost LH-13"), "lh 13")
        self.assertEqual(kos_comparison_key("Asrama LH 13"), "lh 13")
        self.assertEqual(kos_comparison_key("Kos Horatio"), "horatio")
        self.assertEqual(kos_comparison_key("Anugerah"), "anugrah")

        names = pd.Series(["Kos Horatio", "Horatio", "Kost Horatio", "Kos Horatio", "Kos Tanpa Nama"])
        kecs = pd.Series(["Laguboti", "Laguboti", "Laguboti", "Balige", "Laguboti"])
        unified, groups, renamed = unify_kos_names_by_kecamatan(names, kecs)
        self.assertEqual(groups, 1)
        self.assertEqual(renamed, 2)
        self.assertEqual(unified.iloc[:3].tolist(), ["Kos Horatio"] * 3)
        self.assertEqual(unified.iloc[4], "Kos Tanpa Nama")

    def test_real_survey_normalization_and_binary_expansion(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            with (
                patch.object(normalize_survey_module, "STAGING_DIR", root),
                patch.object(normalize_survey_module, "REPORT_DIR", root),
                patch.object(
                    normalize_survey_module,
                    "STAGING_PATH",
                    root / "survey_clean_v1.csv",
                ),
                patch.object(
                    normalize_survey_module,
                    "REPORT_PATH",
                    root / "survey_quality_v1.json",
                ),
            ):
                canonical, report = normalize_survey(RAW_PATH)

        self.assertEqual(report["raw_rows"], 594)
        self.assertEqual(report["staging_rows"], len(canonical))
        self.assertEqual(report["staging_rows"], 569)
        self.assertEqual(report["raw_columns"], 35)
        self.assertEqual(report["exact_duplicates"], 0)
        self.assertEqual(report["logical_duplicate_rows"], 0)
        self.assertGreaterEqual(report["accepted_for_analysis"], 500)
        self.assertGreaterEqual(report["model_ready"], 500)
        self.assertNotIn("timestamp_survei", canonical.columns)
        self.assertIn("harga_bulanan_norm", canonical.columns)
        self.assertIn("jumlah_fasilitas", canonical.columns)
        self.assertIn("jarak_jalan_raya_m", canonical.columns)
        self.assertIn("klasifikasi_jarak_kampus_sekolah_tempatkerja", canonical.columns)
        self.assertIn("kategori_lantai", canonical.columns)

        binary_cols = [
            "penghuni_putra", "penghuni_putri", "penghuni_campur",
            "penyewa_mahasiswa", "penyewa_pekerja", "penyewa_pelajar", "penyewa_keluarga",
            "tujuan_kampus_it_del", "tujuan_kampus", "tujuan_sekolah", "tujuan_kantor",
            "ada_penjaga", "ada_cctv", "parkir_mobil", "parkir_motor",
            "kapasitas_1_orang", "kapasitas_2_orang", "kapasitas_3_lebih",
            "air_pdam", "air_sumur_bor", "air_sumur_gali", "air_gunung",
            "dapur_pribadi", "dapur_bersama", "ada_kulkas",
            "ada_mesin_cuci", "ada_area_jemur", "ada_laundry_kos",
            "makan_sangat_dekat", "makan_cukup_dekat", "makan_jauh",
            "bebas_24_jam", "termasuk_air", "termasuk_kebersihan", "is_biaya_tambahan",
        ]
        for col in binary_cols:
            self.assertIn(col, canonical.columns)
            self.assertTrue(set(canonical[col].unique()).issubset({0, 1}), f"Kolom {col} bukan biner 0/1")

        # One-hot mutual exclusivity checks
        self.assertTrue((canonical[["penghuni_putra", "penghuni_putri", "penghuni_campur"]].sum(axis=1) == 1).all())
        self.assertTrue(
            (canonical[["penyewa_mahasiswa", "penyewa_pekerja", "penyewa_pelajar", "penyewa_keluarga"]].sum(axis=1) == 1).all()
        )
        self.assertEqual(int(canonical.isna().sum().sum()), 0)
        self.assertEqual(
            report["missing_cells_by_column"], {"rejection_reason": 557}
        )
        self.assertNotIn("CCTV Saja", canonical["keamanan_kos"].unique())
        self.assertNotIn("Tidak Disebutkan", canonical["tujuan_utama"].unique())
        self.assertNotIn("Tidak Disebutkan", canonical["status_penyewa"].unique())
        self.assertFalse(
            canonical["nama_kost"].str.contains("bukan kos", case=False, na=False).any()
        )
        self.assertEqual(int((canonical["jarak_laundry_m"] == 0).sum()), 0)
        self.assertTrue(STAGING_PATH.exists())

    def test_mlr_hedonic_exports_intercept_slopes_and_residuals(self):
        result = fit_mlr_hedonic()
        summary = result["summary"]
        self.assertGreaterEqual(summary["model_ready_rows"], 500)
        self.assertIn("intercept_ols_rp", summary)
        self.assertGreater(len(summary["coefficients"]), 15)
        self.assertEqual(len(result["residuals_test"]), summary["test_rows"])
        self.assertTrue(COEFFICIENTS_OUTPUT_PATH.exists())


if __name__ == "__main__":
    unittest.main()
