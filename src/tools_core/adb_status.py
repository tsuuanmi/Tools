"""Summarize the ADB transport states without emitting identifiers."""

import shutil
import subprocess


def play_store_status(adb_path: str | None, serial: str | None = None) -> dict[str, bool]:
    """Check whether the selected Android transport can run Google Play."""
    adb = shutil.which(adb_path or "adb")
    if adb is None:
        raise ValueError("ADB executable missing. Install platform-tools or pass --adb.")

    try:
        devices = subprocess.run(
            [adb, "devices"], capture_output=True, text=True, errors="replace",
            timeout=8, check=False,
        )
        if devices.returncode or not devices.stdout.startswith("List of devices attached"):
            raise ValueError("ADB device listing failed.")
        online = [line.split()[0] for line in devices.stdout.splitlines()[1:]
                  if len(line.split()) >= 2 and line.split()[1] == "device"]
        if serial is None:
            if len(online) != 1:
                raise ValueError("Connect exactly one Android device or pass --serial.")
            serial = online[0]
        elif serial not in online:
            raise ValueError("Selected Android device is not online.")

        def shell(*arguments: str) -> subprocess.CompletedProcess[str]:
            return subprocess.run(
                [adb, "-s", serial, "shell", *arguments],
                capture_output=True, text=True, errors="replace", timeout=8,
                check=False,
            )

        boot = shell("getprop", "sys.boot_completed")
        installed = shell("pm", "path", "com.android.vending")
        running = shell("pidof", "com.android.vending")
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ValueError("ADB could not complete the Play Store check.") from exc

    return {
        "android_boot_completed": boot.returncode == 0 and boot.stdout.strip() == "1",
        "play_store_installed": installed.returncode == 0 and
                                "package:" in installed.stdout,
        "play_store_process_running": running.returncode == 0 and
                                      any(pid.isdecimal() for pid in running.stdout.split()),
    }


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
