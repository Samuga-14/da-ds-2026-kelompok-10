import json
import re
import sqlite3
import subprocess
import unittest
from contextlib import contextmanager
from pathlib import Path
from unittest import mock

from backend.api import http as server
from services import analytics_service


HTML_PATH = Path(__file__).resolve().parents[1] / "frontend" / "index.html"

FACILITY_CASES = {
    "dipan": ("spec", "ada_dipan", 1, 0),
    "kasur": ("spec", "ada_kasur", 1, 0),
    "lemari": ("spec", "ada_lemari", 1, 0),
    "meja_belajar": ("spec", "ada_meja_belajar", 1, 0),
    "tv": ("spec", "ada_tv", 1, 0),
    "cermin": ("spec", "ada_cermin", 1, 0),
    "kulkas_mini": ("spec", "ada_kulkas_pribadi", 1, 0),
    "ventilasi": ("spec", "fasilitas_kamar_detail", "Ventilasi Jendela", "Ventilasi Jendela tambahan"),
    "gorden": ("spec", "fasilitas_kamar_detail", "Gorden", "Gorden tambahan"),
    "rak_sepatu": ("spec", "fasilitas_kamar_detail", "Rak Sepatu", "Rak Sepatu tambahan"),
    "gantungan_baju": ("spec", "fasilitas_kamar_detail", "Gantungan Baju", "Gantungan Baju tambahan"),
    "kamar_kosong": ("spec", "fasilitas", "Kamar Kosong (Tanpa Furnitur)", "Dasar (Kasur & Lemari)"),
    "ac": ("spec", "ac_non_ac", " AC ", "non-ac"),
    "non_ac": ("spec", "ac_non_ac", " NON-AC ", "ac"),
    "km_dalam": ("spec", "tipe_kamar_mandi", " DALAM ", "luar"),
    "km_luar": ("spec", "tipe_kamar_mandi", "luar", "dalam"),
    "kloset_duduk": ("spec", "kloset_duduk", 1, 0),
    "kloset_jongkok": ("spec", "kloset_jongkok", 1, 0),
    "shower": ("spec", "ada_shower", 1, 0),
    "water_heater": ("spec", "ada_water_heater", 1, 0),
    "bak_mandi": ("spec", "kelengkapan_kamar_mandi", "Bak Mandi", "Bak Mandi tambahan"),
    "air_pdam": ("rules", "sumber_air_utama", " AIR PDAM ", "Air Sumur Bor"),
    "air_sumur_bor": ("rules", "sumber_air_utama", "Air Sumur Bor", "Air Sumur Gali"),
    "air_sumur_gali": ("rules", "sumber_air_utama", "Air Sumur Gali", "Air Gunung"),
    "air_gunung": ("rules", "sumber_air_utama", "Air Gunung", "Air PDAM"),
    "wifi": ("rules", "wifi_non_wifi", " WIFI ", "non-wifi"),
    "non_wifi": ("rules", "wifi_non_wifi", "non-wifi", "wifi"),
    "dapur_pribadi": ("rules", "fasilitas_dapur_kulkas", "Dapur Pribadi dan kulkas pribadi dikamar", "Dapur Bersama dengan Kulkas"),
    "dapur_bersama_kulkas": ("rules", "fasilitas_dapur_kulkas", "Dapur Bersama dengan Kulkas", "Dapur Bersama tanpa Kulkas"),
    "dapur_bersama_tanpa_kulkas": ("rules", "fasilitas_dapur_kulkas", "Dapur Bersama tanpa Kulkas", "Hanya Kulkas Bersama"),
    "kulkas_bersama": ("rules", "fasilitas_dapur_kulkas", "Hanya Kulkas Bersama", "Dapur Bersama dengan Kulkas"),
    "tanpa_dapur": ("rules", "fasilitas_dapur_kulkas", "Tidak Ada Fasilitas Dapur dan Kulkas", "Tidak Ada Fasilitas Dapur dan Kulkas Bersama"),
    "laundry_kos": ("rules", "fasilitas_cuci_jemur", "Tersedia Layanan Laundry Kos (Gratis/Berbayar)", "Layanan Laundry Tidak Tersedia"),
    "mesin_cuci_jemur": ("rules", "fasilitas_cuci_jemur", "Tersedia Mesin Cuci Bersama dan Area Jemuran", "Tersedia Mesin Cuci Bersama"),
    "mesin_cuci_saja": ("rules", "fasilitas_cuci_jemur", "Hanya Mesin Cuci Bersama", "Hanya Mesin Cuci Pribadi"),
    "jemuran_saja": ("rules", "fasilitas_cuci_jemur", "Hanya area penjemuran tanpa mesin cuci", "Area penjemuran bersama mesin cuci"),
    "tanpa_cuci_jemur": ("rules", "fasilitas_cuci_jemur", "Tidak Ada Area Jemuran & Mesin Cuci", "Tidak Ada Area Jemuran"),
    "penjaga_cctv": ("rules", "keamanan_kos", "Penjaga & CCTV", "Penjaga/Satpam"),
    "cctv_saja": ("rules", "keamanan_kos", "CCTV", "Penjaga & CCTV"),
    "tanpa_keamanan": ("rules", "keamanan_kos", "Tidak Ada", "Tidak Ada Keamanan Khusus"),
    "parkir_mobil_motor": ("rules", "lahan_parkir", "Mobil & Motor", "Motor Saja"),
    "parkir_motor": ("rules", "lahan_parkir", "Motor Saja", "Mobil & Motor"),
    "tanpa_parkir": ("rules", "lahan_parkir", "Tidak Ada", "Tidak Ada Parkir"),
    "bebas_24jam": ("rules", "aturan_jam_malam_masuk", "Bebas 24 Jam", "Ada Batas Jam Malam"),
    "jam_malam": ("rules", "aturan_jam_malam_masuk", "Ada Batas Jam Malam", "Bebas 24 Jam"),
    "listrik_termasuk": ("rules", "skema_biaya_listrik", " Termasuk Sewa ", "token sendiri"),
    "listrik_token": ("rules", "skema_biaya_listrik", "token sendiri", "termasuk sewa"),
    "cctv": ("rules", "keamanan_kos", "CCTV Saja", "Penjaga & CCTV"),
    "penjaga_satpam": ("rules", "keamanan_kos", "Penjaga/Satpam", "CCTV"),
}


class SummaryFacilityFilterTests(unittest.TestCase):
    def setUp(self):
        self.conn = sqlite3.connect(":memory:")
        self.conn.row_factory = sqlite3.Row
        self.addCleanup(self.conn.close)
        self.conn.executescript(
            """
            CREATE TABLE dim_lokasi (id_lokasi TEXT, kecamatan TEXT);
            CREATE TABLE dim_spesifikasi_kamar (
                id_spesifikasi TEXT, jenis_kos TEXT, fasilitas TEXT,
                fasilitas_kamar_detail TEXT, ada_dipan INTEGER, ada_kasur INTEGER,
                ada_lemari INTEGER, ada_meja_belajar INTEGER, ada_tv INTEGER,
                ada_cermin INTEGER, ada_kulkas_pribadi INTEGER, ac_non_ac TEXT,
                tipe_kamar_mandi TEXT, kelengkapan_kamar_mandi TEXT,
                kloset_duduk INTEGER, kloset_jongkok INTEGER, ada_shower INTEGER,
                ada_water_heater INTEGER
            );
            CREATE TABLE dim_fasilitas_aturan (
                id_aturan TEXT, kategori_penghuni TEXT, status_penyewa TEXT, sumber_air_utama TEXT,
                wifi_non_wifi TEXT, dapur TEXT, fasilitas_dapur_kulkas TEXT,
                fasilitas_cuci_jemur TEXT, keamanan_kos TEXT, lahan_parkir TEXT,
                aturan_jam_malam_masuk TEXT, skema_biaya_listrik TEXT
            );
            CREATE TABLE dim_kontrak_sewa (
                id_kontrak TEXT, sewa_tahunan_bulanan TEXT, tahun_mulai_sewa TEXT
            );
            CREATE TABLE fact_sewa_kos (
                id_lokasi TEXT, id_spesifikasi TEXT, id_aturan TEXT, id_kontrak TEXT,
                kode_unit_kos TEXT, harga_bulanan_norm REAL,
                accepted_for_analysis INTEGER NOT NULL DEFAULT 1
            );
            INSERT INTO dim_lokasi VALUES ('L1', 'Balige'), ('L2', 'Laguboti');
            INSERT INTO dim_kontrak_sewa VALUES
                ('K1', 'Bulanan', '2026'), ('K2', 'Tahunan', '2025');
            INSERT INTO fact_sewa_kos
                (id_lokasi, id_spesifikasi, id_aturan, id_kontrak, kode_unit_kos, harga_bulanan_norm)
            VALUES
                ('L1', 'S1', 'A1', 'K1', 'UNIT_1', 700000),
                ('L2', 'S2', 'A2', 'K2', 'UNIT_2', 900000);
            """
        )
        self._reset_dimensions()

    @contextmanager
    def _connection(self):
        yield self.conn

    def _reset_dimensions(self):
        self.conn.execute("DELETE FROM dim_spesifikasi_kamar")
        self.conn.execute("DELETE FROM dim_fasilitas_aturan")
        spec_columns = [
            "jenis_kos", "fasilitas", "fasilitas_kamar_detail", "ada_dipan",
            "ada_kasur", "ada_lemari", "ada_meja_belajar", "ada_tv",
            "ada_cermin", "ada_kulkas_pribadi", "ac_non_ac", "tipe_kamar_mandi",
            "kelengkapan_kamar_mandi", "kloset_duduk", "kloset_jongkok",
            "ada_shower", "ada_water_heater",
        ]
        rule_columns = [
            "kategori_penghuni", "status_penyewa", "sumber_air_utama", "wifi_non_wifi", "dapur",
            "fasilitas_dapur_kulkas", "fasilitas_cuci_jemur", "keamanan_kos",
            "lahan_parkir", "aturan_jam_malam_masuk", "skema_biaya_listrik",
        ]
        for prefix, columns in (("S", spec_columns), ("A", rule_columns)):
            table = "dim_spesifikasi_kamar" if prefix == "S" else "dim_fasilitas_aturan"
            for suffix in ("1", "2"):
                names = [f"id_{'spesifikasi' if prefix == 'S' else 'aturan'}", *columns]
                placeholders = ", ".join("?" for _ in names)
                self.conn.execute(
                    f"INSERT INTO {table} ({', '.join(names)}) VALUES ({placeholders})",
                    [prefix + suffix, *([None] * len(columns))],
                )
        self.conn.commit()

    def _set_candidate(self, table, column, match, near):
        ids = ("S1", "S2") if table == "spec" else ("A1", "A2")
        target = "dim_spesifikasi_kamar" if table == "spec" else "dim_fasilitas_aturan"
        for row_id, value in zip(ids, (match, near)):
            self.conn.execute(
                f"UPDATE {target} SET {column} = ? WHERE id_{'spesifikasi' if table == 'spec' else 'aturan'} = ?",
                (value, row_id),
            )
        self.conn.commit()

    def test_html_facility_choices_are_supported_by_summary_api(self):
        html = HTML_PATH.read_text(encoding="utf-8")
        selector = re.search(
            r'<select id="filterFasilitas"[^>]*>(.*?)</select>', html, re.DOTALL
        )
        self.assertIsNotNone(selector)
        choices = set(re.findall(r'<option value="([^"]+)"', selector.group(1)))
        choices.discard("ALL")
        self.assertEqual(choices, set(FACILITY_CASES) - {"cctv", "penjaga_satpam"})
        self.assertTrue(choices.issubset(analytics_service.FACILITY_FILTERS))

    def test_every_facility_filter_matches_exactly_its_canonical_candidate(self):
        frontend_cases = []
        expected_counts = []
        with mock.patch.object(analytics_service, "connection", self._connection):
            for facility, (table, column, match, near) in FACILITY_CASES.items():
                with self.subTest(facility=facility):
                    self._reset_dimensions()
                    self._set_candidate(table, column, match, near)
                    summary = analytics_service.get_price_summary({"fasilitas": facility})
                    self.assertEqual(summary["total_data"], 1)
                    rows = [
                        dict(row)
                        for row in self.conn.execute(
                            """
                            SELECT f.kode_unit_kos, f.harga_bulanan_norm, l.kecamatan,
                                   s.*, a.*, k.*
                            FROM fact_sewa_kos AS f
                            JOIN dim_lokasi AS l ON f.id_lokasi = l.id_lokasi
                            JOIN dim_spesifikasi_kamar AS s ON f.id_spesifikasi = s.id_spesifikasi
                            JOIN dim_fasilitas_aturan AS a ON f.id_aturan = a.id_aturan
                            JOIN dim_kontrak_sewa AS k ON f.id_kontrak = k.id_kontrak
                            ORDER BY f.kode_unit_kos
                            """
                        ).fetchall()
                    ]
                    frontend_cases.append({"facility": facility, "rows": rows})
                    expected_counts.append(summary["total_data"])

        node_script = """
            const fs = require('node:fs');
            const vm = require('node:vm');
            const input = JSON.parse(fs.readFileSync(0, 'utf8'));
            const context = { window: { addEventListener() {} }, document: {}, console };
            vm.createContext(context);
            vm.runInContext(fs.readFileSync(input.appPath, 'utf8'), context);
            const counts = input.cases.map(item =>
                item.rows.filter(row => context.matchesFacilityFilter(row, item.facility)).length
            );
            process.stdout.write(JSON.stringify(counts));
        """
        result = subprocess.run(
            ["node", "-e", node_script],
            input=json.dumps(
                {
                    "appPath": str(
                        Path(__file__).resolve().parents[1]
                        / "frontend"
                        / "js"
                        / "app.js"
                    ),
                    "cases": frontend_cases,
                }
            ),
            check=True,
            capture_output=True,
            text=True,
        )
        frontend_counts = json.loads(result.stdout)
        self.assertEqual(frontend_counts, expected_counts)

    def test_token_match_is_case_insensitive_but_not_substring_based(self):
        with mock.patch.object(analytics_service, "connection", self._connection):
            self._set_candidate(
                "spec",
                "fasilitas_kamar_detail",
                "Kasur,  MeJa SaJa  , Gorden",
                "Kasur, Meja belajar tidak tersedia",
            )
            summary = analytics_service.get_price_summary({"fasilitas": " MEJA_BELAJAR "})
        self.assertEqual(summary["total_data"], 1)

    def test_combined_filters_and_empty_result(self):
        with mock.patch.object(analytics_service, "connection", self._connection):
            self._reset_dimensions()
            self._set_candidate("rules", "lahan_parkir", "  mOtOr SaJa ", "Mobil & Motor")
            self.conn.execute("UPDATE dim_spesifikasi_kamar SET jenis_kos = 'ekonomi' WHERE id_spesifikasi = 'S1'")
            self.conn.execute("UPDATE dim_spesifikasi_kamar SET jenis_kos = 'eksekutif' WHERE id_spesifikasi = 'S2'")
            self.conn.execute("UPDATE dim_fasilitas_aturan SET kategori_penghuni = 'Putri' WHERE id_aturan = 'A1'")
            self.conn.execute("UPDATE dim_fasilitas_aturan SET kategori_penghuni = 'Putra' WHERE id_aturan = 'A2'")
            self.conn.commit()
            filters = {
                "fasilitas": "PARKIR_MOTOR",
                "kecamatan": "Balige",
                "jenis_kos": "EKONOMI",
                "kategori_penghuni": "putri",
                "sewa_tahunan_bulanan": "bulanan",
                "tahun_mulai_sewa": "2026",
                "harga_min": "600000",
                "harga_max": "800000",
            }
            summary = analytics_service.get_price_summary(filters)
            empty_summary = analytics_service.get_price_summary(
                {**filters, "fasilitas": "tanpa_keamanan"}
            )
        self.assertEqual(summary["total_data"], 1)
        self.assertEqual(empty_summary["total_data"], 0)
        self.assertIsNone(empty_summary["price_statistics"]["mean"])

    def test_status_filter_uses_accepted_rows_and_combines_with_other_filters(self):
        self.conn.execute(
            "UPDATE dim_fasilitas_aturan SET status_penyewa = 'Mahasiswa', kategori_penghuni = 'Putri' "
            "WHERE id_aturan = 'A1'"
        )
        self.conn.execute(
            "UPDATE dim_fasilitas_aturan SET status_penyewa = 'Pekerja', kategori_penghuni = 'Putra' "
            "WHERE id_aturan = 'A2'"
        )
        self.conn.execute(
            """
            INSERT INTO fact_sewa_kos
                (id_lokasi, id_spesifikasi, id_aturan, id_kontrak, kode_unit_kos,
                 harga_bulanan_norm, accepted_for_analysis)
            VALUES ('L1', 'S1', 'A1', 'K1', 'UNIT_REJECTED', 1100000, 0)
            """
        )
        self.conn.commit()

        filters = {
            "kecamatan": "Balige",
            "kategori_penghuni": "putri",
            "status_penyewa": "mahasiswa",
        }
        with mock.patch.object(analytics_service, "connection", self._connection):
            all_summary = analytics_service.get_price_summary()
            student_summary = analytics_service.get_price_summary({"status_penyewa": "Mahasiswa"})
            combined = analytics_service.get_price_summary(filters)
            empty = analytics_service.get_price_summary({
                **filters,
                "status_penyewa": "Pekerja",
            })

        self.assertEqual(all_summary["total_data"], 2)
        self.assertEqual(student_summary["total_data"], 1)
        self.assertEqual(student_summary["price_statistics"]["median"], 700000)
        self.assertEqual(combined["total_data"], 1)
        self.assertEqual(empty["total_data"], 0)
        self.assertEqual(empty["price_statistics"]["mean"], None)
        self.assertEqual(empty["message"], "Tidak ada data yang cocok dengan filter.")

    def test_summary_status_validation_uses_categories_in_accepted_cohort(self):
        self.conn.execute(
            "UPDATE dim_fasilitas_aturan SET status_penyewa = 'Pekerja' WHERE id_aturan = 'A1'"
        )
        self.conn.execute(
            "UPDATE dim_fasilitas_aturan SET status_penyewa = 'Mahasiswa' WHERE id_aturan = 'A2'"
        )
        self.conn.execute(
            """
            INSERT INTO fact_sewa_kos
                (id_lokasi, id_spesifikasi, id_aturan, id_kontrak, kode_unit_kos,
                 harga_bulanan_norm, accepted_for_analysis)
            VALUES ('L1', 'S1', 'A1', 'K1', 'UNIT_REJECTED', 1100000, 0)
            """
        )
        self.conn.commit()

        with mock.patch.object(server, "connection", self._connection):
            filters = server._read_summary_filters({"status_penyewa": [" mahasiswa "]})
            with self.assertRaises(server.RequestValidationError):
                server._read_summary_filters({"status_penyewa": ["Pelajar"]})

        self.assertEqual(filters["status_penyewa"], "Mahasiswa")

    def test_summary_statistics_count_observations_and_unique_unit_codes(self):
        self.conn.execute("DELETE FROM fact_sewa_kos")
        self.conn.executemany(
            """
            INSERT INTO fact_sewa_kos
                (id_lokasi, id_spesifikasi, id_aturan, id_kontrak, kode_unit_kos, harga_bulanan_norm)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            [
                ("L1", "S1", "A1", "K1", "UNIT_A", 100000),
                ("L2", "S2", "A2", "K2", "UNIT_A", 200000),
                ("L1", "S1", "A1", "K1", "UNIT_B", 0),
                ("L1", "S1", "A1", "K1", "UNIT_C", -50000),
                ("L2", "S2", "A2", "K2", "UNIT_D", float("inf")),
                ("L1", "S1", "A1", "K1", None, 600000),
                ("L2", "S2", "A2", "K2", "UNIT_E", "invalid"),
            ],
        )
        self.conn.commit()

        with mock.patch.object(analytics_service, "connection", self._connection):
            summary = analytics_service.get_price_summary()
            filtered = analytics_service.get_price_summary({"kecamatan": "Balige"})
            empty = analytics_service.get_price_summary({"kecamatan": "Ajibata"})

        self.assertEqual(summary["total_data"], 7)
        self.assertEqual(summary["total_kos"], 5)
        self.assertEqual(summary["valid_price_count"], 3)
        self.assertEqual(summary["price_statistics"], {
            "mean": 300000,
            "median": 200000,
            "minimum": 100000,
            "maximum": 600000,
        })

        self.assertEqual(filtered["total_data"], 4)
        self.assertEqual(filtered["total_kos"], 3)
        self.assertEqual(filtered["valid_price_count"], 2)
        self.assertEqual(filtered["price_statistics"], {
            "mean": 350000,
            "median": 350000,
            "minimum": 100000,
            "maximum": 600000,
        })

        self.assertEqual(empty["total_data"], 0)
        self.assertEqual(empty["total_kos"], 0)
        self.assertEqual(empty["valid_price_count"], 0)
        self.assertEqual(empty["price_statistics"], {
            "mean": None,
            "median": None,
            "minimum": None,
            "maximum": None,
        })
        self.assertIsNotNone(empty["message"])

    def test_no_valid_prices_returns_null_price_statistics(self):
        self.conn.execute("DELETE FROM fact_sewa_kos")
        self.conn.executemany(
            """
            INSERT INTO fact_sewa_kos
                (id_lokasi, id_spesifikasi, id_aturan, id_kontrak, kode_unit_kos, harga_bulanan_norm)
            VALUES ('L1', 'S1', 'A1', 'K1', ?, ?)
            """,
            [
                ("UNIT_A", 0),
                ("UNIT_B", -1),
                ("UNIT_C", float("inf")),
                ("UNIT_D", "invalid"),
                (None, None),
            ],
        )
        self.conn.commit()

        with mock.patch.object(analytics_service, "connection", self._connection):
            summary = analytics_service.get_price_summary()

        self.assertEqual(summary["total_data"], 5)
        self.assertEqual(summary["total_kos"], 4)
        self.assertEqual(summary["valid_price_count"], 0)
        self.assertEqual(summary["price_statistics"], {
            "mean": None,
            "median": None,
            "minimum": None,
            "maximum": None,
        })
        self.assertEqual(summary["message"], "Tidak ada harga bulanan valid untuk dihitung.")

    def test_get_summary_endpoint_returns_filtered_response_contract(self):
        with mock.patch.object(server, "connection", self._connection), \
                mock.patch.object(analytics_service, "connection", self._connection), \
                mock.patch.object(server, "ADMIN_API_KEY", "test-admin"):
            handler = server.PaketARequestHandler.__new__(server.PaketARequestHandler)
            handler.path = "/api/summary?kecamatan=Balige"
            handler.headers = {"X-API-Key": "test-admin"}
            responses = []
            handler._send_json = lambda payload, status=200: responses.append((payload, status))
            handler._send_api_exception = lambda error: self.fail(f"summary endpoint failed: {error}")
            handler.do_GET()

        self.assertEqual(len(responses), 1)
        payload, status = responses[0]
        self.assertEqual(status, 200)
        self.assertEqual(payload["status"], "ok")
        self.assertEqual(payload["total_data"], 1)
        self.assertEqual(payload["total_kos"], 1)
        self.assertEqual(payload["valid_price_count"], 1)
        self.assertEqual(payload["price_statistics"], {
            "mean": 700000,
            "median": 700000,
            "minimum": 700000,
            "maximum": 700000,
        })

    def test_public_summary_never_queries_overlapping_filter_sets(self):
        cohort = {
            "total_data": 52,
            "total_kos": 52,
            "valid_price_count": 52,
            "price_statistics": {
                "mean": 650_512,
                "median": 601_234,
                "minimum": 125_001,
                "maximum": 897_621,
            },
        }
        responses = []
        handler = server.PaketARequestHandler.__new__(server.PaketARequestHandler)
        handler.headers = {"X-API-Key": "invalid"}
        handler._send_json = lambda payload: responses.append(payload)
        with mock.patch.object(server, "ADMIN_API_KEY", "test-admin"), \
                mock.patch.object(server, "get_price_summary", return_value=cohort) as read, \
                mock.patch.object(server, "_read_summary_filters") as parse:
            handler.path = "/api/summary"
            handler.do_GET()
            for query in ("harga_min=100000", "harga_min=100001",
                          "kecamatan=Balige&harga_min=100000", "kecamatan=unknown"):
                handler.path = "/api/summary?" + query
                handler.do_GET()
            read.assert_called_once_with()
            parse.assert_not_called()
        self.assertEqual(responses[0]["price_statistics"], {
            "mean": 650_000, "median": 600_000, "minimum": None, "maximum": None,
        })
        self.assertTrue(all(response == responses[1] for response in responses[1:]))
        self.assertTrue(responses[1]["suppressed"])
        self.assertEqual(responses[1]["total_data"], 0)

    def test_small_public_snapshot_uses_same_suppressed_response(self):
        with mock.patch.object(server, "get_price_summary", return_value={
            "total_kos": 9, "valid_price_count": 9,
        }):
            self.assertEqual(server._public_price_summary(""), server._public_price_summary("harga_min=1"))

    def test_unknown_facility_filter_fails_closed(self):
        with mock.patch.object(analytics_service, "connection", self._connection):
            with self.assertRaises(ValueError):
                analytics_service.get_price_summary({"fasilitas": "parkir-motor-extra"})
        with mock.patch.object(server, "connection", self._connection):
            with self.assertRaises(server.RequestValidationError):
                server._read_summary_filters({"fasilitas": ["parkir-motor-extra"]})

    def test_summary_filter_parser_normalizes_selector_case_and_spacing(self):
        with mock.patch.object(server, "connection", self._connection):
            filters = server._read_summary_filters({"fasilitas": ["  PARKIR_MOTOR  "]})
        self.assertEqual(filters["fasilitas"], "parkir_motor")


if __name__ == "__main__":
    unittest.main()
