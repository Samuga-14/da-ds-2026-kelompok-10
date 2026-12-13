"""Check that both Git line-ending settings preserve the production snapshot hashes."""

from hashlib import sha256
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[1]
# Digests from the approved grouped-523-503226fc5cc8 production manifest.
PRODUCTION_DIGESTS = {
    "data/raw/SurveyKosTobaNew.csv": "618caa3ce5e75e17d5f50941737b2a9f380f80b2ede650837358be3f7d8b66c2",
    "data/split_ids_ablation.csv": "85aac09cd2c8c45230d8a1a4c8e50133f9aacdd578a96f9dd679b34fd76100f9",
}


def git(repo, *args):
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)


@unittest.skipUnless(shutil.which("git"), "Git is required to verify checkout bytes")
class ReleaseSnapshotCheckoutTests(unittest.TestCase):
    def test_snapshot_digests_after_checkout_with_each_autocrlf_setting(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            repo = root / "repo"
            repo.mkdir()
            git(repo, "init", "--quiet")
            git(repo, "config", "core.autocrlf", "false")

            # Use the real attributes and snapshot contents in a small checkout.
            shutil.copyfile(ROOT / ".gitattributes", repo / ".gitattributes")
            for name in PRODUCTION_DIGESTS:
                path = repo / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes((ROOT / name).read_bytes().replace(b"\r\n", b"\n"))
            git(repo, "add", "--", ".gitattributes", *PRODUCTION_DIGESTS)

            for autocrlf in ("false", "true"):
                checkout = root / autocrlf
                checkout.mkdir()
                git(
                    repo, "-c", f"core.autocrlf={autocrlf}", "checkout-index",
                    f"--prefix={checkout.as_posix()}/", "--", *PRODUCTION_DIGESTS,
                )
                for name, expected in PRODUCTION_DIGESTS.items():
                    with self.subTest(autocrlf=autocrlf, path=name):
                        self.assertEqual(sha256((checkout / name).read_bytes()).hexdigest(), expected)
