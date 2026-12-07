import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


def run(*args, cwd=ROOT):
    return subprocess.run(
        [sys.executable, "-m", "main", *args],
        cwd=cwd, capture_output=True, text=True, timeout=15,
    )


class CliTests(unittest.TestCase):
    def test_offline_report_uses_current_directory_and_filters_private_fields(self):
        rows = json.loads((ROOT / "assets/sample-offers.json").read_text())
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

    def test_pro_and_ultra_reports_use_the_shared_validator(self):
        for mode, prices in (("pro", ["0", "1990000"]), ("ultra", ["5990000"])):
            with self.subTest(mode=mode):
                sku = f"g1.example.{mode}"
                result = run(mode, f"assets/sample-{mode}.json", "--sku", sku)

                self.assertEqual(result.returncode, 0, result.stderr)
                report = json.loads(result.stdout)
                self.assertEqual(report["mode"], mode)
                self.assertEqual(report["requested_skus"], [sku])
                self.assertEqual(
                    [phase["price_amount_micros"] for phase in report["items"][0]["phases"]],
                    prices,
                )
                self.assertFalse(report["account_binding_verified"])
                self.assertFalse(report["subscription_active_verified"])

    def test_mode_rejects_a_report_for_the_other_plan(self):
        for command, report_mode in (("pro", "ultra"), ("ultra", "pro")):
            with self.subTest(command=command):
                result = run(command, f"assets/sample-{report_mode}.json", "--sku", "g1.example")

                self.assertEqual(result.returncode, 1)
                self.assertIn(f"requires a report marked {command!r}", result.stderr)
                self.assertEqual(result.stdout, "")

    def test_invalid_first_phase_does_not_promote_renewal(self):
        report = json.loads((ROOT / "assets/sample-pro.json").read_text())
        del report["items"][0]["phases"][0]["currency"]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "pro.json"
            path.write_text(json.dumps(report))
            result = run("pro", str(path), "--sku", "g1.example.pro")

        self.assertEqual(result.returncode, 0, result.stderr)
        output = json.loads(result.stdout)
        self.assertEqual(output["status"], "unusable_metadata")
        self.assertEqual(output["items"], [])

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
                "#!/usr/bin/env python3\n"
                "import sys\n"
                'if sys.argv[1:] != ["devices"]:\n'
                "    raise SystemExit(1)\n"
                'print("List of devices attached", "serial-device device", '
                '"serial-auth unauthorized", "serial-offline offline", '
                '"serial-other recovery", sep="\\n")\n'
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

    def test_play_store_diagnostics_distinguish_splash_from_process(self):
        with tempfile.TemporaryDirectory() as directory:
            adb = Path(directory) / "fake-adb"
            adb.write_text(
                "#!/usr/bin/env python3\n"
                "import sys\n"
                "args = sys.argv[1:]\n"
                "if args == ['devices']:\n"
                "    print('List of devices attached\\n127.0.0.1:26624\\tdevice')\n"
                "elif args[-2:] == ['getprop', 'sys.boot_completed']:\n"
                "    print('1')\n"
                "elif args[-3:] == ['pm', 'path', 'com.android.vending']:\n"
                "    print('package:/system/app/PlayStore.apk')\n"
                "elif args[-2:] == ['pidof', 'com.android.vending']:\n"
                "    sys.exit(1)\n"
                "else:\n"
                "    sys.exit(2)\n"
            )
            adb.chmod(0o755)
            result = run("play-store", "--adb", str(adb))

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), {
            "android_boot_completed": True,
            "play_store_installed": True,
            "play_store_process_running": False,
        })
        self.assertNotIn("127.0.0.1:26624", result.stdout)
