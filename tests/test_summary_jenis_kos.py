import sqlite3
import unittest
from contextlib import contextmanager
from unittest import mock

from backend.api import http as server
from services import analytics_service


class SummaryJenisKosTests(unittest.TestCase):
    def setUp(self):
        self.conn = sqlite3.connect(":memory:")
        self.addCleanup(self.conn.close)
        self.conn.executescript(
            """
            CREATE TABLE dim_lokasi (id_lokasi TEXT, kecamatan TEXT);
            CREATE TABLE dim_spesifikasi_kamar (id_spesifikasi TEXT, jenis_kos TEXT);
            CREATE TABLE dim_fasilitas_aturan (
                id_aturan TEXT, kategori_penghuni TEXT, status_penyewa TEXT
            );
            CREATE TABLE dim_kontrak_sewa (
                id_kontrak TEXT,
                sewa_tahunan_bulanan TEXT,
                tahun_mulai_sewa TEXT
            );
            CREATE TABLE fact_sewa_kos (
                id_lokasi TEXT,
                id_spesifikasi TEXT,
                id_aturan TEXT,
                id_kontrak TEXT,
                kode_unit_kos TEXT,
                harga_bulanan_norm REAL,
                accepted_for_analysis INTEGER NOT NULL DEFAULT 1
            );
            INSERT INTO dim_lokasi VALUES ('L1', 'Balige');
            INSERT INTO dim_spesifikasi_kamar VALUES
                ('S1', 'ekonomi'),
                ('S2', 'eksekutif');
            INSERT INTO dim_fasilitas_aturan VALUES ('A1', 'putri', 'Mahasiswa');
            INSERT INTO dim_kontrak_sewa VALUES ('K1', 'bulanan', '2026');
            INSERT INTO fact_sewa_kos
                (id_lokasi, id_spesifikasi, id_aturan, id_kontrak, kode_unit_kos, harga_bulanan_norm)
            VALUES
                ('L1', 'S1', 'A1', 'K1', 'UNIT_1', 700000),
                ('L1', 'S2', 'A1', 'K1', 'UNIT_2', 900000);
            """
        )

    @contextmanager
    def _connection(self):
        yield self.conn

    def test_summary_filter_parser_accepts_case_insensitive_kos_type(self):
        with mock.patch.object(server, "connection", self._connection):
            filters = server._read_summary_filters({"jenis_kos": ["EKONOMI"]})

        self.assertEqual(filters["jenis_kos"], "ekonomi")

    def test_summary_filter_parser_rejects_unknown_kos_type(self):
        with mock.patch.object(server, "connection", self._connection):
            with self.assertRaises(server.RequestValidationError):
                server._read_summary_filters({"jenis_kos": ["luxury"]})

    def test_price_summary_filters_by_kos_type(self):
        with mock.patch.object(analytics_service, "connection", self._connection):
            summary = analytics_service.get_price_summary({"jenis_kos": "eksekutif"})

        self.assertEqual(summary["total_data"], 1)
        self.assertEqual(summary["total_kos"], 1)
        self.assertEqual(summary["price_statistics"]["mean"], 900000)


if __name__ == "__main__":
    unittest.main()
