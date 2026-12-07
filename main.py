"""Entry point for the macOS and Linux toolkit."""

import argparse
import json
from pathlib import Path

from tools_core.adb_status import device_counts
from tools_core.sku_report import sanitize_offers, validate_skus

MAX_REPORT_BYTES = 1024 * 1024


def read_report(path: Path, skus: list[str], *, mode: str | None = None) -> dict:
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
    if mode is not None:
        if not isinstance(report, dict) or report.get("mode") != mode:
            raise ValueError(f"The selected mode requires a report marked {mode!r}.")

    if isinstance(report, dict):
        items = report.get("items")
        no_offers = report.get("no_offer_skus")
        if not isinstance(no_offers, list):
            no_offers = []
        result = sanitize_offers(
            items,
            requested,
            no_offer_skus=tuple(sku for sku in no_offers if isinstance(sku, str)),
            truncated=report.get("truncated") is True,
        )
    else:
        result = sanitize_offers(report, requested)

    if mode is not None:
        result["mode"] = mode
    return result


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="python main.py",
        description="Portable Android diagnostics and offline SKU reports.",
    )
    commands = parser.add_subparsers(dest="command", required=True)
    devices = commands.add_parser("devices", help="summarize ADB transport states")
    devices.add_argument("--adb", metavar="PATH", help="ADB executable to use")

    for command, help_text in (
        ("pro", "review a Google AI Pro report offline"),
        ("ultra", "review a Google AI Ultra report offline"),
        ("offers", "validate a local SKU report without a mode"),
    ):
        reader = commands.add_parser(command, help=help_text, description=help_text)
        reader.add_argument("report", type=Path)
        reader.add_argument("--sku", action="append", required=True, help="product ID to include; repeatable")
    args = parser.parse_args()

    try:
        if args.command == "devices":
            result = device_counts(args.adb)
        else:
            mode = None if args.command == "offers" else args.command
            result = read_report(args.report, args.sku, mode=mode)
    except ValueError as exc:
        parser.exit(1, f"error: {exc}\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
