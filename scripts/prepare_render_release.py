"""Verify and install a prebuilt TobaKost release during the Render build."""

import argparse
import json
import os
import re
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.error import URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, build_opener
from zipfile import BadZipFile, ZipFile

from models.grouped_evaluation import load_evaluation_rows
from models.grouped_release import RELEASE_ARTIFACTS, ROOT, publish, sha256, validate_candidate
from server_config import ALLOW_PUBLIC_ROW_DATA, DB_PATH
from services.database import validate


MAX_ARCHIVE_BYTES = 64 * 1024 * 1024
EXPECTED_FILES = {"model_manifest.json", *(name for name, _, _ in RELEASE_ARTIFACTS)}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def sha256_setting(name):
    value = os.environ.get(name, "").strip().lower()
    if not re.fullmatch(r"[a-f0-9]{64}", value):
        raise ValueError(f"{name} harus berisi SHA-256 yang sudah diverifikasi.")
    return value


def fetch_archive(destination):
    url = os.environ.get("TOBAKOST_RELEASE_URL", "")
    parts = urlsplit(url)
    if parts.scheme != "https" or not parts.hostname or parts.username is not None or parts.fragment:
        raise ValueError("Gunakan URL HTTPS langsung ke paket rilis privat.")
    try:
        with build_opener(NoRedirect).open(url, timeout=30) as response:
            content = response.read(MAX_ARCHIVE_BYTES + 1)
    except (URLError, TimeoutError):
        raise ValueError("Unduhan paket rilis privat gagal.") from None
    if len(content) > MAX_ARCHIVE_BYTES:
        raise ValueError("Paket rilis melebihi batas ukuran.")
    destination.write_bytes(content)


def unpack(archive, directory, expected_hash):
    if archive.stat().st_size > MAX_ARCHIVE_BYTES or sha256(archive) != expected_hash:
        raise ValueError("Ukuran atau hash paket rilis tidak sesuai.")
    with ZipFile(archive) as package:
        members = package.infolist()
        if {entry.filename for entry in members} != EXPECTED_FILES or len(members) != len(EXPECTED_FILES):
            raise ValueError("Paket harus memuat satu manifest dan empat artefak bernama tetap.")
        if sum(entry.file_size for entry in members) > MAX_ARCHIVE_BYTES:
            raise ValueError("Isi paket rilis melebihi batas ukuran.")
        for entry in members:
            (directory / entry.filename).write_bytes(package.read(entry))


def install(local_archive=None):
    release_id = os.environ.get("TOBAKOST_RELEASE_ID", "")
    if not re.fullmatch(r"grouped-523-[a-f0-9]{12}", release_id) or ALLOW_PUBLIC_ROW_DATA:
        raise ValueError("Tetapkan ID grouped 523 yang disetujui dan matikan mode baris publik.")
    archive_hash = sha256_setting("TOBAKOST_RELEASE_ZIP_SHA256")
    bundle_hash = sha256_setting("TOBAKOST_RELEASE_MODEL_SHA256")
    if release_id != f"grouped-523-{bundle_hash[:12]}":
        raise ValueError("ID rilis tidak cocok dengan hash bundle yang disetujui.")
    warehouse = Path(DB_PATH)
    if not warehouse.is_file() or validate() != 557 or len(load_evaluation_rows(warehouse_path=warehouse)) != 523:
        raise ValueError("Warehouse yang dipakai aplikasi harus cocok dengan snapshot canonical 557/523.")

    with TemporaryDirectory() as temp:
        root = Path(temp)
        archive = local_archive
        if archive is None:
            archive = root / "release.zip"
            fetch_archive(archive)
        candidate = root / "candidate"
        candidate.mkdir()
        unpack(archive, candidate, archive_hash)
        manifest = validate_candidate(candidate)
        if manifest.get("release_id") != release_id or manifest["artifact_sha256"] != bundle_hash:
            raise ValueError("Manifest tidak cocok dengan rilis yang disetujui.")

        destination = ROOT / "models/artifacts/releases" / release_id
        active_manifest = ROOT / "models/registry/model_manifest.json"
        if destination.exists():
            if json.loads(active_manifest.read_text(encoding="utf-8")) != manifest or any(
                sha256(destination / name) != manifest[hash_key]
                for name, hash_key, _ in RELEASE_ARTIFACTS
            ):
                raise ValueError("Direktori rilis sudah ada dengan isi berbeda; gunakan build bersih.")
        else:
            publish(candidate, release_id=release_id)
    print(f"Rilis siap digunakan: {release_id}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, help="ZIP lokal untuk pengujian tanpa unduhan")
    args = parser.parse_args()
    try:
        install(args.archive)
    except (BadZipFile, OSError, KeyError, ValueError) as error:
        parser.exit(1, f"Build ditolak: {error}\n")


if __name__ == "__main__":
    main()
