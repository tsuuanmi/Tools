"""Entry point for the macOS and Linux toolkit."""

import argparse
import json
from pathlib import Path

from adb_status import device_counts
from sku_report import sanitize_offers, validate_skus

MAX_REPORT_BYTES = 1024 * 1024


def read_report(path: Path, skus: list[str]) -> dict:
    requested = validate_skus(skus)
    try:
        with path.open("rb") as report:
            data = report.read(MAX_REPORT_BYTES + 1)
    except OSError as exc:
        raise ValueError("Could not read the local report.") from exc

    if len(data) > MAX_REPORT_BYTES:
        raise ValueError("The report exceeds the 1 MiB limit.")
    try:
        report = json.loads(data)
    except (ValueError, RecursionError) as exc:
        raise ValueError("The report must contain valid JSON.") from exc
    if isinstance(report, dict):
        items = report.get("items")
        no_offers = report.get("no_offer_skus")
        if not isinstance(no_offers, list):
            no_offers = []
        return sanitize_offers(
            items,
            requested,
            no_offer_skus=tuple(sku for sku in no_offers if isinstance(sku, str)),
            truncated=report.get("truncated") is True,
        )
    return sanitize_offers(report, requested)


def main() -> None:
    parser = argparse.ArgumentParser(description="Portable Android diagnostics and offline SKU reports.")
    commands = parser.add_subparsers(dest="command", required=True)
    devices = commands.add_parser("devices", help="summarize ADB transport states")
    devices.add_argument("--adb", metavar="PATH", help="ADB executable to use")

    offers = commands.add_parser("offers", help="validate a local SKU report")
    offers.add_argument("report", type=Path)
    offers.add_argument("--sku", action="append", required=True, help="product ID to include; repeatable")
    args = parser.parse_args()

    try:
        if args.command == "devices":
            result = device_counts(args.adb)
        else:
            result = read_report(args.report, args.sku)
    except ValueError as exc:
        parser.exit(1, f"error: {exc}\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
