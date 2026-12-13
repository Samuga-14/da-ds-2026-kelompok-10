"""Serve only explicitly approved listings from a separate publishing source."""

import json
import math
import re
from pathlib import Path


_MAX_SOURCE_BYTES = 2 * 1024 * 1024
_LISTING_ID = re.compile(r"LST-[A-Z0-9]{4,24}")
_FACILITIES = ("ac", "wifi", "km_dalam")


def read_public_listings(source):
    """Fail closed without a curated catalog. Never query the research warehouse."""
    if not source:
        return {"status": "not_configured", "listings": []}

    try:
        with Path(source).open("rb") as handle:
            raw = handle.read(_MAX_SOURCE_BYTES + 1)
        if len(raw) > _MAX_SOURCE_BYTES:
            raise ValueError("Catalog too large")
        catalog = json.loads(raw)
        if (not isinstance(catalog, dict) or catalog.get("schema") != "tobakost-public-listings-v1"
                or not isinstance(catalog.get("listings"), list)):
            raise ValueError("Unsupported catalog")
    except (OSError, UnicodeError, ValueError, RecursionError):
        return {"status": "unavailable", "listings": []}

    result = []
    seen = set()
    for entry in catalog["listings"]:
        if not isinstance(entry, dict) or entry.get("approved_for_publication") is not True:
            continue
        identifier, name, district = (entry.get(key) for key in ("id", "title", "kecamatan"))
        price, area, facilities = (entry.get(key) for key in ("monthly_rp", "area_m2", "facilities"))
        if (not isinstance(identifier, str) or not _LISTING_ID.fullmatch(identifier) or identifier in seen
                or not isinstance(name, str) or not 1 <= len(name.strip()) <= 100
                or not isinstance(district, str) or not 1 <= len(district.strip()) <= 48
                or type(price) is not int or not 0 < price <= 100_000_000
                or type(area) not in (int, float) or not 0 < area <= 1000 or not math.isfinite(area)
                or not isinstance(facilities, list) or not all(isinstance(value, str) for value in facilities)):
            continue
        seen.add(identifier)
        result.append({
            "id": identifier,
            "title": name.strip(),
            "kecamatan": district.strip(),
            "monthly_rp": price,
            "area_m2": area,
            "facilities": [facility for facility in _FACILITIES if facility in facilities],
        })
    return {"status": "ok" if result else "no_approved_listings", "listings": result}
