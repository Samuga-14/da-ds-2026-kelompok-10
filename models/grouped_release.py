"""Reviewed production bridge for #112. Install only after API labels/tests are migrated.
Explicit --publish required. Stop local server first. Preserve historical CSV split.
No network, no git operations; writes each release into an immutable versioned folder
under models/artifacts/releases/<release_id>/ and switches models/registry/model_manifest.json
atomically last so any failed publish keeps the previously active model intact.
"""
import argparse
import json
import os
import shutil
import tempfile
import warnings
from pathlib import Path

import pandas as pd
import sklearn

from models.features import FEATURE_COLS
from models.holdout_payload import load_holdout_payload
from models.train_grouped_candidate import GB, OLS, RF, RIDGE, ROOT, metrics, run, sha256

RELEASE_ARTIFACTS = (
    ("best_rf_model.pkl", "artifact_sha256", "model_artifact"),
    ("metrics_summary.json", "metrics_sha256", "metrics_artifact"),
    ("tuning_report.json", "tuning_sha256", "tuning_artifact"),
    ("holdout_predictions.csv", "holdout_sha256", "holdout_artifact"),
)


def _write_json_atomic(dest, payload):
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=".manifest-", suffix=".tmp", dir=dest.parent)
    temp_path = Path(temp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2, allow_nan=False)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_path, dest)
    finally:
        temp_path.unlink(missing_ok=True)


def _copy_file_atomic(src, dest):
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=".artifact-", suffix=".tmp", dir=dest.parent)
    temp_path = Path(temp_name)
    try:
        with os.fdopen(fd, "wb") as handle:
            with Path(src).open("rb") as source:
                shutil.copyfileobj(source, handle)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_path, dest)
    finally:
        temp_path.unlink(missing_ok=True)


def _build_release_id(manifest, releases_root):
    rows = manifest.get("model_ready_rows", "unknown")
    short_hash = str(manifest["artifact_sha256"])[:12]
    base_id = f"grouped-{rows}-{short_hash}"
    candidate_id = base_id
    suffix = 2
    while (Path(releases_root) / candidate_id).exists():
        candidate_id = f"{base_id}-v{suffix}"
        suffix += 1
    return candidate_id


def _copy_release_artifact(src, dest, expected_sha256):
    shutil.copyfile(src, dest)
    if sha256(dest) != expected_sha256:
        raise IOError(f"Copied artifact hash mismatch: {dest.name}")


def validate_candidate(candidate):
    candidate = Path(candidate)
    manifest = json.loads((candidate / "model_manifest.json").read_text(encoding="utf-8"))
    protocol = manifest["evaluation_protocol"]
    split = ROOT / "data/split_ids_ablation.csv"
    if (
        protocol.get("quick_only") is not False
        or protocol.get("cohort") != "historical_iqr_filtered"
        or protocol.get("split_unit") != "property_group"
    ):
        raise ValueError("Require approved full primary grouped run")
    if (
        [manifest[k] for k in ("model_ready_rows", "train_rows", "test_rows")]
        != [523, 418, 105]
        or manifest["features"] != list(FEATURE_COLS)
        or manifest["sklearn_version"] != sklearn.__version__
    ):
        raise ValueError("Manifest not compatible")
    for file_name, key, _ in RELEASE_ARTIFACTS:
        if sha256(candidate / file_name) != manifest.get(key):
            raise ValueError(f"Hash mismatch: {file_name}")
    from etl.normalize_survey import RAW_PATH

    if sha256(RAW_PATH) != protocol["raw_sha256"]:
        raise ValueError("Raw snapshot changed")
    m = json.loads((candidate / "metrics_summary.json").read_text(encoding="utf-8"))
    expected = {OLS, RIDGE, RF, GB}
    if set(m) != expected or manifest["best_algorithm"] != min(
        m, key=lambda name: (m[name]["CV_MAE_5Fold"], name)
    ):
        raise ValueError("Invalid selection")
    payload = load_holdout_payload(
        candidate / "holdout_predictions.csv",
        split,
        manifest,
        include_individual=True,
    )
    if set(payload["by_model"]) != expected:
        raise ValueError("Holdout model names differ")
    for name, rows in payload["by_model"].items():
        d = pd.DataFrame(rows)
        actual = metrics(d.actual_rp, d.predicted_rp)
        for key, value in actual.items():
            recorded = m[name][key]
            if (
                value is None
                or recorded is None
                or abs(value - recorded) > max(1e-6, abs(value) * 1e-10)
            ):
                raise ValueError(f"Metric differs: {name}/{key}")
    return manifest


def publish(candidate, *, root=ROOT, release_id=None):
    candidate = Path(candidate)
    root = Path(root)
    manifest = validate_candidate(candidate)

    releases_root = root / "models" / "artifacts" / "releases"
    releases_root.mkdir(parents=True, exist_ok=True)
    version_id = release_id or _build_release_id(manifest, releases_root)
    if (
        not version_id
        or "/" in version_id
        or "\\" in version_id
        or version_id in {".", ".."}
    ):
        raise ValueError("Invalid release_id")
    release_dir = releases_root / version_id
    if release_dir.exists():
        raise FileExistsError(f"Release folder already exists: {release_dir}")

    staging_dir = Path(
        tempfile.mkdtemp(prefix=f".staging-{version_id}-", dir=releases_root)
    )
    manifest_dest = root / "models" / "registry" / "model_manifest.json"
    promoted = False
    activated = False
    try:
        published_manifest = dict(manifest)
        published_manifest["release_id"] = version_id
        for file_name, hash_key, manifest_key in RELEASE_ARTIFACTS:
            _copy_release_artifact(
                candidate / file_name,
                staging_dir / file_name,
                manifest[hash_key],
            )
            published_manifest[manifest_key] = (
                f"models/artifacts/releases/{version_id}/{file_name}"
            )

        os.replace(staging_dir, release_dir)
        promoted = True

        # Single atomic manifest switch activates the new versioned release.
        _write_json_atomic(manifest_dest, published_manifest)
        activated = True
    except Exception:
        if staging_dir.exists():
            shutil.rmtree(staging_dir, ignore_errors=True)
        if promoted and not activated and release_dir.exists():
            shutil.rmtree(release_dir, ignore_errors=True)
        raise

    # Mirror summary JSON for tracked reporting after active manifest has switched.
    # Mirror failure must not fail publication because the new release is already active.
    try:
        _copy_file_atomic(
            release_dir / "tuning_report.json",
            root / "models" / "tuning_report.json",
        )
    except OSError as exc:
        warning_msg = (
            f"Rilis '{version_id}' sudah aktif di models/registry/model_manifest.json, "
            f"tetapi penyalinan mirror models/tuning_report.json gagal: {exc}"
        )
        warnings.warn(warning_msg, RuntimeWarning, stacklevel=2)
        print(f"WARNING: {warning_msg}")

    print(
        f"Published reviewed primary artifacts to release '{version_id}'. "
        "Restart backend and run integration tests."
    )
    return published_manifest


def train_and_publish():
    """Canonical grouped training + validation + atomic versioned publish entrypoint."""
    with tempfile.TemporaryDirectory(prefix="tobakost-grouped-") as tmp:
        out = Path(tmp) / "candidate"
        run(ROOT / "data/split_ids_ablation.csv", out)
        publish(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--publish", action="store_true")
    args = parser.parse_args()
    if args.publish:
        publish(args.candidate)
    else:
        validate_candidate(args.candidate)
        print("Candidate validated; nothing published")
