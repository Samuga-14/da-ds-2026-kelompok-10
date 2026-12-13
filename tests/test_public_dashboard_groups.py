import unittest

import pandas as pd

from services.public_disclosure import (
    public_area_finder_profiles,
    public_dashboard_crosstabs,
    public_dashboard_distance_correlations,
    public_dashboard_price_groups,
    public_descriptive_stats,
)


class PublicDashboardPriceGroupsTests(unittest.TestCase):
    def test_suppresses_a_large_group_to_protect_a_small_complement(self):
        frame = pd.DataFrame({
            "harga_bulanan_norm": [501_000] * 12 + [599_900] * 14 + [900_000] * 3,
            "kategori_penghuni": ["Putra"] * 12 + ["Putri"] * 14 + ["Campur"] * 3,
        })
        output = public_dashboard_price_groups(frame)
        self.assertEqual(output["occupant"], [
            {"label": "Putri", "count": 14, "mean": 600_000, "median": 600_000},
        ])

    def test_protects_missing_prices_and_releases_only_rounded_quartiles(self):
        frame = pd.DataFrame({
            "harga_bulanan_norm": [508_000] * 11 + [698_000] * 12 + [None],
            "kecamatan": ["Balige"] * 11 + ["Laguboti"] * 13,
        })
        output = public_dashboard_price_groups(frame)
        self.assertEqual(output["district"], [
            {"label": "Laguboti", "count": 12, "mean": 700_000, "median": 700_000,
             "q1": 700_000, "q3": 700_000},
        ])

    def test_combines_upper_floors_and_does_not_publish_unrecognized_labels(self):
        frame = pd.DataFrame({
            "harga_bulanan_norm": [630_000] * 30,
            "kategori_lantai": ["1"] * 15 + ["2"] * 12 + ["3"] * 2 + ["4"],
            "status_penyewa": ["Mahasiswa"] * 17 + ["private free text"] * 13,
        })
        output = public_dashboard_price_groups(frame)
        self.assertEqual(
            [(row["label"], row["count"]) for row in output["floor"]],
            [("Lantai 1", 15), ("Lantai 2 ke atas", 15)],
        )
        self.assertEqual([row["label"] for row in output["tenant"]], ["Mahasiswa"])

    def test_capacity_facility_count_and_crosstabs_respect_minimum_group_threshold(self):
        frame = pd.DataFrame({
            "harga_bulanan_norm": [500_000] * 12 + [750_000] * 14 + [900_000] * 12 + [650_000] * 12,
            "kapasitas_kamar": ["1 orang"] * 24 + ["2 orang"] * 14 + ["3 orang atau lebih"] * 12,
            "jumlah_fasilitas": [4] * 12 + [7] * 14 + [10] * 12 + [14] * 12,
            "sumber_air_utama": ["Air PDAM"] * 26 + ["Air Sumur Bor"] * 24,
            "wifi_non_wifi": ["non-wifi"] * 12 + ["wifi"] * 14 + ["non-wifi"] * 12 + ["wifi"] * 12,
            "skema_biaya_listrik": ["termasuk sewa"] * 12 + ["token sendiri"] * 14 + ["termasuk sewa"] * 12 + ["token sendiri"] * 12,
        })
        groups = public_dashboard_price_groups(frame)
        self.assertEqual([r["label"] for r in groups["capacity"]], ["1 orang", "2 orang", "3 orang atau lebih"])
        self.assertIn("q1", groups["capacity"][0])
        self.assertEqual(len(groups["facility_count"]), 4)

        crosstabs = public_dashboard_crosstabs(frame)
        water = crosstabs["water_utilities"]
        self.assertEqual(water["y"], ["Air PDAM", "Air Sumur Bor"])
        self.assertEqual(len(water["x"]), 4)
        self.assertTrue(all(val is not None for row in water["z"] for val in row))

    def test_public_area_finder_protects_small_districts_and_small_facility_complements(self):
        frame = pd.DataFrame({
            "kecamatan": ["Balige"] * 25 + ["Laguboti"] * 25 + ["Borbor"] * 3,
            "harga_bulanan_norm": [720_000] * 25 + [700_000] * 25 + [425_000] * 3,
            "luas_kamar_m2": [12.0] * 53,
            "tipe_kamar_mandi": ["dalam"] * 20 + ["luar"] * 5 + ["dalam"] * 13 + ["luar"] * 12 + ["dalam"] * 3,
            "wifi_non_wifi": ["wifi"] * 15 + ["non-wifi"] * 10 + ["wifi"] * 12 + ["non-wifi"] * 13 + ["wifi"] * 3,
            "ac_non_ac": ["ac"] * 2 + ["non-ac"] * 23 + ["ac"] * 0 + ["non-ac"] * 25 + ["non-ac"] * 3,
        })
        profiles = public_area_finder_profiles(frame)
        # Borbor (3) is suppressed + one large district suppressed to protect complement (3 < 10)
        self.assertEqual(len(profiles), 1)
        by_kec = {p["kecamatan"]: p for p in profiles}
        if "Balige" in by_kec:
            self.assertIsNone(by_kec["Balige"]["facilities"]["ac"]["pct"])
            self.assertEqual(by_kec["Balige"]["facilities"]["ac"]["label"], "Terbatas (<10)")
            self.assertEqual(by_kec["Balige"]["facilities"]["wifi"]["pct"], 60)

    def test_distance_correlations_return_pearson_spearman_and_median_meters(self):
        frame = pd.DataFrame({
            "harga_bulanan_norm": [500_000 + i * 20_000 for i in range(20)],
            "jarak_jalan_raya_m": [500 - i * 20 for i in range(20)],
            "jarak_kampus_sekolah_tempatkerja_m": [200 + i * 50 for i in range(20)],
        })
        corrs = public_dashboard_distance_correlations(frame)
        self.assertEqual(len(corrs), 2)
        self.assertEqual(corrs[0]["label"], "Jalan raya utama")
        self.assertLess(corrs[0]["spearman_rho"], 0)
        self.assertIn("median_distance_m", corrs[0])

    def test_public_descriptive_stats_returns_quartiles_without_raw_extrema(self):
        frame = pd.DataFrame({
            "harga_bulanan_norm": [350_000 + i * 25_000 for i in range(20)],
            "luas_kamar_m2": [8.0 + (i % 5) * 2.0 for i in range(20)],
            "jumlah_fasilitas": [5 + (i % 8) for i in range(20)],
            "jarak_ke_jalan_raya_m": [20 + i * 15 for i in range(20)],
        })
        stats = public_descriptive_stats(frame)
        self.assertEqual(len(stats), 4)
        price_row = stats[0]
        self.assertEqual(price_row["unit"], "rp")
        self.assertEqual(price_row["median"] % 5_000, 0)
        self.assertNotIn("min", price_row)
        self.assertNotIn("max", price_row)
        self.assertGreater(price_row["q3"], price_row["q1"])


