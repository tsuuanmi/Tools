"""Summarize the ADB transport states without emitting identifiers."""

import shutil
import subprocess


def device_counts(adb_path: str | None) -> dict[str, int]:
    adb = shutil.which(adb_path or "adb")
    if adb is None:
        raise ValueError("ADB executable missing. Install platform-tools or pass --adb.")
    try:
        result = subprocess.run(
            [adb, "devices"], capture_output=True, text=True, errors="replace",
            timeout=8, check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise ValueError("ADB device listing timed out.") from exc
    except OSError as exc:
        raise ValueError("ADB could not be started.") from exc

    header, _, devices = result.stdout.partition("\n")
    if result.returncode or header.strip() != "List of devices attached":
        raise ValueError("ADB device listing failed.")

    counts = dict(online=0, unauthorized=0, offline=0, other=0)
    for line in devices.splitlines():
        fields = line.split()
        if len(fields) < 2:
            continue
        state = fields[1]
        category = "online" if state == "device" else state
        if state not in ("device", "unauthorized", "offline"):
            category = "other"
        counts[category] += 1
    return counts
