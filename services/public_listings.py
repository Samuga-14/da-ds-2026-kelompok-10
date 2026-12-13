"""Serve only explicitly approved listings from a separate publishing source."""

import json
import math
import re
from pathlib import Path

import pandas as pd

from services.public_disclosure import MIN_PUBLIC_GROUP, public_dashboard_price_groups, rounded_price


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


def summarize_public_listings(source, query):
    """Summarize only already published listing fields, without joining research data."""
    allowed = {"kecamatan", "harga_min", "harga_max", "luas_min", "fasilitas"}
    if set(query) - allowed or any(len(values) != 1 for values in query.values()):
        raise ValueError("Gunakan satu nilai per filter katalog.")
    district = query.get("kecamatan", [""])[0].strip()
    facility = query.get("fasilitas", [""])[0]
    if len(district) > 48 or (facility and facility not in (
        "ac", "non_ac", "wifi", "non_wifi", "km_dalam", "km_luar"
    )):
        raise ValueError("Filter kecamatan atau fasilitas tidak valid.")

    price_min, price_max = (query.get(key, [default])[0] for key, default in (
        ("harga_min", "0"), ("harga_max", "100000000")
    ))
    area_min = query.get("luas_min", ["0"])[0]
    if not all(re.fullmatch(r"[0-9]{1,9}", value) for value in (price_min, price_max)):
        raise ValueError("Masukkan tarif bulanan dalam Rupiah utuh.")
    if not re.fullmatch(r"[0-9]{1,4}(?:\.[0-9]{1,2})?", area_min):
        raise ValueError("Masukkan luas minimum yang valid.")
    price_min, price_max, area_min = int(price_min), int(price_max), float(area_min)
    if price_min > price_max or price_max > 100_000_000 or area_min > 1000:
        raise ValueError("Periksa batas minimum dan maksimum filter.")

    catalog = read_public_listings(source)
    published = catalog["listings"]
    negative = {"non_ac": "ac", "non_wifi": "wifi", "km_luar": "km_dalam"}
    facility_key = negative.get(facility, facility)
    needs_facility = facility not in negative
    matches = [
        listing for listing in published
        if (not district or listing["kecamatan"] == district)
        and price_min <= listing["monthly_rp"] <= price_max
        and listing["area_m2"] >= area_min
        and (not facility or (facility_key in listing["facilities"]) == needs_facility)
    ]
    count = len(matches)
    if count < MIN_PUBLIC_GROUP or 0 < len(published) - count < MIN_PUBLIC_GROUP:
        return {
            "status": catalog["status"],
            "suppressed": True,
            "total_listings": len(published),
            "count": None,
            "mean": None,
            "median": None,
            "districts": [],
            "facility_groups": {},
        }

    population = pd.DataFrame({
        "kecamatan": [listing["kecamatan"] for listing in matches],
        "harga_bulanan_norm": [listing["monthly_rp"] for listing in matches],
    })
    prices = population["harga_bulanan_norm"]
    facility_groups = {}
    for flag, label in (("ac", "AC"), ("wifi", "Wi-Fi"), ("km_dalam", "Kamar mandi")):
        present = sum(flag in listing["facilities"] for listing in matches)
        absent = count - present
        if min(present, absent) >= MIN_PUBLIC_GROUP:
            facility_groups[label] = {"yes": {"count": present}, "no": {"count": absent}}

    return {
        "status": "ok",
        "suppressed": False,
        "total_listings": len(published),
        "count": count,
        "mean": rounded_price(prices.mean()),
        "median": rounded_price(prices.median()),
        "districts": public_dashboard_price_groups(population)["district"],
        "facility_groups": facility_groups,
    }
