"""Read-only checks for the Slow PC and Storage troubleshooters."""
import os
import platform
import subprocess
import tempfile
import time
from pathlib import Path

import psutil

GB = 1024 ** 3


def _result(key, title, status, detail):
    return {"key": key, "title": title, "status": status, "detail": detail}


def _safely(checks):
    results = []
    for key, check in checks:
        try:
            results.append(check())
        except Exception as exc:  # one broken check must not stop the others
            results.append(_result(key, key.title(), "unknown", f"Check failed: {exc}"))
    return results


def check_memory():
    used = psutil.virtual_memory().percent
    return _result("memory", "Memory", "fail" if used >= 85 else "pass", f"{used:.0f}% in use.")


def check_cpu():
    used = psutil.cpu_percent(interval=1)
    return _result("cpu", "Processor", "fail" if used >= 80 else "pass",
                   f"{used:.0f}% busy over one second.")


def check_space():
    disk = psutil.disk_usage("C:\\" if platform.system() == "Windows" else "/")
    low = disk.percent >= 90 or disk.free < 10 * GB
    return _result("space", "Free space", "fail" if low else "pass",
                   f"{disk.free / GB:.1f} GB free ({disk.percent:.0f}% used).")


def check_uptime():
    days = (time.time() - psutil.boot_time()) / 86400
    return _result("uptime", "Time since restart", "fail" if days >= 3 else "pass",
                   f"{days:.1f} days.")


def check_programs():
    totals = {}
    for process in psutil.process_iter(["name", "memory_info"]):
        name, memory = process.info["name"], process.info["memory_info"]
        if name and memory:
            totals[name] = totals.get(name, 0) + memory.rss
    top = sorted(totals.items(), key=lambda item: item[1], reverse=True)[:5]
    return _result("programs", "Biggest memory users", "info",
                   ", ".join(f"{n} ({m / GB:.1f} GB)" for n, m in top) or "None listed.")


def folder_size(path, seconds=5):
    """Return (bytes, complete). Stops after a time limit and does not follow links."""
    total, stack, deadline = 0, [path], time.monotonic() + seconds
    complete = True
    while stack:
        if time.monotonic() > deadline:
            return total, False
        try:
            with os.scandir(stack.pop()) as entries:
                for entry in entries:
                    try:
                        info = entry.stat(follow_symlinks=False)
                        junction = getattr(info, "st_reparse_tag", 0) == 0xA0000003
                        if entry.is_dir(follow_symlinks=False) and not junction:
                            stack.append(entry.path)
                        elif entry.is_file(follow_symlinks=False):
                            total += info.st_size
                    except OSError:
                        complete = False
        except OSError:
            complete = False
    return total, complete


def _folder_check(key, title, path, limit):
    if not path.is_dir():
        return _result(key, title, "unknown", "Folder not found.")
    size, complete = folder_size(path)
    status = "fail" if size >= limit else "pass" if complete else "unknown"
    note = "" if complete else " (at least; not everything could be counted)"
    return _result(key, title, status, f"{size / GB:.1f} GB{note}.")


def check_drive_health():
    if platform.system() != "Windows":
        return _result("health", "Drive health", "unknown", "Checked on Windows only.")
    output = subprocess.run(
        ["powershell", "-NoProfile", "-NonInteractive", "-Command",
         "(Get-PhysicalDisk -ErrorAction Stop).HealthStatus"],
        capture_output=True, text=True, errors="replace", timeout=30,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    ).stdout.split()
    if not output:
        return _result("health", "Drive health", "unknown", "Windows did not report it.")
    healthy = all(word == "Healthy" for word in output)
    return _result("health", "Drive health", "pass" if healthy else "fail",
                   "Windows reports: " + ", ".join(output) + ".")


def run_slow_checks():
    return _safely((("memory", check_memory), ("cpu", check_cpu), ("space", check_space),
                    ("uptime", check_uptime), ("programs", check_programs)))


def run_storage_checks():
    home = Path.home()
    return _safely((
        ("space", check_space),
        ("health", check_drive_health),
        ("temp", lambda: _folder_check("temp", "Temporary files", Path(tempfile.gettempdir()), GB)),
        ("downloads", lambda: _folder_check("downloads", "Downloads folder", home / "Downloads", 5 * GB)),
        ("videos", lambda: _folder_check("videos", "Videos folder", home / "Videos", 20 * GB)),
    ))
