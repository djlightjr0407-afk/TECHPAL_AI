"""Read-only scan for devices that Windows reports as having a problem."""
import json
import platform
import subprocess

ERROR_CODES = {
    1: "Device is not configured correctly.",
    10: "Device cannot start.",
    22: "Device is disabled.",
    28: "Drivers are not installed.",
    31: "Device is not working properly.",
    43: "Windows stopped the device because it reported problems.",
}
ADVICE = {
    1: "Update or reinstall the driver from the PC maker.",
    10: "Restart the PC, then update the device driver.",
    22: "Enable it in Device Manager if it should be on.",
    28: "Install the driver from the PC or device maker's website.",
    31: "Update or reinstall the driver.",
    43: "Unplug and reconnect the device if you can, then update the driver.",
}
DEFAULT_ADVICE = "Open Device Manager and check the device's properties."


COMMAND = (
    "[Console]::OutputEncoding = [System.Text.Encoding]::UTF8; "
    "Get-CimInstance Win32_PnPEntity -ErrorAction Stop | "
    "Where-Object { $_.ConfigManagerErrorCode -ne 0 } | "
    "Select-Object Name, ConfigManagerErrorCode | ConvertTo-Json -Compress"
)


def parse_devices(output):
    if not output.strip():
        return []
    data = json.loads(output)
    if isinstance(data, dict):  # PowerShell returns one object, not a list
        data = [data]
    devices = []
    for item in data:
        code = int(item["ConfigManagerErrorCode"])
        devices.append({
            "name": item.get("Name") or "Unknown device",
            "code": code,
            "meaning": ERROR_CODES.get(code, "Windows reports a problem with this device."),
            "advice": ADVICE.get(code, DEFAULT_ADVICE),
        })
    return devices


def scan_problem_devices():
    if platform.system() != "Windows":
        raise RuntimeError("Driver scanning currently supports Windows only.")
    result = subprocess.run(
        ["powershell", "-NoProfile", "-NonInteractive", "-Command", COMMAND],
        capture_output=True, encoding="utf-8", errors="replace", timeout=60,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "The device scan failed.")
    return parse_devices(result.stdout)
