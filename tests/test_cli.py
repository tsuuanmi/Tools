import json
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


def run(*args, cwd=ROOT):
    return subprocess.run(
        [str(ROOT / "scripts/run.sh"), *args],
        cwd=cwd, capture_output=True, text=True, timeout=15,
    )


class CliTests(unittest.TestCase):
    def test_offline_report_uses_current_directory_and_filters_private_fields(self):
        rows = json.loads((ROOT / "docs/sample-offers.json").read_text())
        rows[0]["purchaseToken"] = "PRIVATE_PURCHASE_TOKEN"
        with tempfile.TemporaryDirectory(prefix="local reports ") as directory:
            path = Path(directory) / "offer report.json"
            path.write_text(json.dumps({
                "items": rows,
                "eligibility_verified": True,
                "no_offer_skus": [{}],
            }))
            result = run("offers", path.name, "--sku", "g1.example", cwd=directory)

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("PRIVATE_PURCHASE_TOKEN", result.stdout)
        report = json.loads(result.stdout)
        self.assertEqual(report["status"], "observed")
        self.assertFalse(report["eligibility_verified"])
        self.assertEqual(report["items"][0]["phases"][0]["price_amount_micros"], "1990000")

    def test_malformed_report_has_actionable_error(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "report.json"
            path.write_text("{broken}")
            result = run("offers", str(path), "--sku", "g1.example")

        self.assertEqual(result.returncode, 1)
        self.assertIn("valid JSON", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_adb_reports_counts_without_identifiers(self):
        with tempfile.TemporaryDirectory() as directory:
            adb = Path(directory) / "fake adb"
            adb.write_text(
                "#!/bin/sh\n"
                '[ "$1" = devices ] || exit 1\n'
                "printf '%s\\n' 'List of devices attached' 'serial-device device' "
                "'serial-auth unauthorized' 'serial-offline offline' 'serial-other recovery'\n"
            )
            adb.chmod(0o755)
            result = run("devices", "--adb", str(adb))

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("serial-", result.stdout)
        self.assertEqual(json.loads(result.stdout), {
            "online": 1, "unauthorized": 1, "offline": 1, "other": 1,
        })

    def test_missing_adb(self):
        with tempfile.TemporaryDirectory() as directory:
            result = run("devices", "--adb", str(Path(directory) / "absent-adb"))

        self.assertEqual(result.returncode, 1)
        self.assertIn("ADB executable missing", result.stderr)
