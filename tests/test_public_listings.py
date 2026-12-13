import json
import tempfile
import unittest
from pathlib import Path

from services.public_listings import read_public_listings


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

