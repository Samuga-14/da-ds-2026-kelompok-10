import json
import tempfile
import unittest
from pathlib import Path

from services.public_listings import read_public_listings, summarize_public_listings


class PublicListingCatalogTests(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.TemporaryDirectory()
        self.addCleanup(self.root.cleanup)
        self.path = Path(self.root.name) / "approved_listings.json"

    def save(self, listings):
        self.path.write_text(json.dumps({
            "schema": "tobakost-public-listings-v1",
            "listings": listings,
        }), encoding="utf-8")

    def test_catalog_fails_closed_without_explicit_source_or_valid_schema(self):
        self.assertEqual(read_public_listings(None), {"status": "not_configured", "listings": []})
        self.path.write_text('{"surveys": []}', encoding="utf-8")
        self.assertEqual(read_public_listings(self.path), {"status": "unavailable", "listings": []})

    def test_only_approved_listing_values_on_the_allowlist_can_be_returned(self):
        approved = {
            "id": "LST-DEMO1", "title": "  Contoh QA  ", "kecamatan": "Balige",
            "monthly_rp": 650_000, "area_m2": 14.5,
            "facilities": ["wifi", "ac", "private note"],
            "approved_for_publication": True,
            "nama_responden": "Private name", "contact": "Private number",
            "survey_id": "KOST_0001", "latitude": 1.23,
        }
        self.save([
            approved,
            dict(approved, id="LST-DEMO2", approved_for_publication=False),
            dict(approved, id="KOST_0003"),
            dict(approved, id="LST-DEMO4", monthly_rp=True),
            dict(approved, title="Duplicate ID"),
        ])
        self.assertEqual(read_public_listings(self.path), {
            "status": "ok",
            "listings": [{
                "id": "LST-DEMO1", "title": "Contoh QA", "kecamatan": "Balige",
                "monthly_rp": 650_000, "area_m2": 14.5, "facilities": ["ac", "wifi"],
            }],
        })

    def test_no_approved_entries_never_uses_research_records(self):
        self.save([{"id": "LST-DEMO1", "title": "Draft", "approved_for_publication": False}])
        self.assertEqual(read_public_listings(self.path), {"status": "no_approved_listings", "listings": []})


    def test_summary_combines_only_public_fields_and_uses_rounded_aggregates(self):
        entries = [
            {
                "id": f"LST-TEST{i:02d}", "title": "Listing fixture", "kecamatan": "Balige" if i < 12 else "Porsea",
                "monthly_rp": 603_000 if i < 12 else 750_000, "area_m2": 14.5,
                "facilities": ["wifi"] if i < 12 else [], "approved_for_publication": True,
                "status_penyewa": "hidden",
            }
            for i in range(24)
        ]
        self.save(entries + [dict(entries[0], id="LST-DRAFT", approved_for_publication=False)])
        summary = summarize_public_listings(self.path, {
            "kecamatan": ["Balige"], "harga_min": ["600000"], "harga_max": ["610000"],
            "luas_min": ["14.5"], "fasilitas": ["wifi"],
        })
        self.assertEqual((summary["count"], summary["total_listings"]), (12, 24))
        self.assertEqual((summary["mean"], summary["median"]), (605_000, 605_000))
        self.assertEqual(summary["districts"], [{
            "label": "Balige", "count": 12, "mean": 605_000, "median": 605_000,
            "q1": 605_000, "q3": 605_000,
        }])
        self.assertEqual(summary["facility_groups"], {})
        self.assertNotIn("Listing fixture", json.dumps(summary))
        for query in ({"status_penyewa": ["Mahasiswa"]}, {"harga_max": ["700000", "800000"]},
                      {"harga_min": ["800000"], "harga_max": ["700000"]}):
            with self.subTest(query=query), self.assertRaises(ValueError):
                summarize_public_listings(self.path, query)

    def test_summary_hides_both_a_small_selection_and_a_small_complement(self):
        self.save([
            {
                "id": f"LST-TEST{i:02d}", "title": "Listing fixture",
                "kecamatan": "Balige" if i < 21 else "Porsea",
                "monthly_rp": 600_000, "area_m2": 12, "facilities": [],
                "approved_for_publication": True,
            }
            for i in range(24)
        ])
        common = summarize_public_listings(self.path, {"kecamatan": ["Balige"]})
        for district in ("Porsea", "Unknown"):
            self.assertEqual(summarize_public_listings(self.path, {"kecamatan": [district]}), common)
        self.assertTrue(common["suppressed"])
        self.assertIsNone(common["count"])
        self.assertIsNone(common["median"])
        self.assertEqual(common["districts"], [])
