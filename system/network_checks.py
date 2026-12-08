"""Read-only network checks. Each check returns pass, fail or unknown."""
import platform
import socket
import subprocess

import psutil

VIRTUAL = ("lo", "loopback", "vethernet", "virtualbox", "vmware", "docker", "bluetooth")


def _result(key, title, status, detail):
    return {"key": key, "title": title, "status": status, "detail": detail}


def _addresses():
    """IPv4 addresses on real adapters that are switched on and connected."""
    stats = psutil.net_if_stats()
    found = []
    for name, addresses in psutil.net_if_addrs().items():
        if name.lower().startswith(VIRTUAL) or not (name in stats and stats[name].isup):
            continue
        found += [a.address for a in addresses
                  if a.family == socket.AF_INET and not a.address.startswith("127.")]
    return found


def check_address():
    addresses = _addresses()
    if not addresses:
        return _result("address", "Network connection", "fail",
                       "No connected Wi-Fi or cable adapter has an address.")
    if all(a.startswith("169.254.") for a in addresses):
        return _result("address", "Network connection", "fail",
                       "Connected, but the router did not give this PC an address (169.254.x.x).")
    return _result("address", "Network connection", "pass", "This PC has a network address.")


def check_internet():
    # Connect by number, so a DNS problem cannot make this fail.
    for host in ("1.1.1.1", "8.8.8.8"):
        try:
            with socket.create_connection((host, 443), timeout=4):
                return _result("internet", "Internet reachable", "pass", f"Reached {host}.")
        except OSError:
            pass
    return _result("internet", "Internet reachable", "fail",
                   "Could not reach 1.1.1.1 or 8.8.8.8 on port 443.")


def check_dns():
    for name in ("www.microsoft.com", "www.google.com"):
        try:
            socket.getaddrinfo(name, 443)
            return _result("dns", "Website names (DNS)", "pass", f"Looked up {name}.")
        except OSError:
            pass
    return _result("dns", "Website names (DNS)", "fail", "Website names could not be looked up.")


def check_proxy():
    if platform.system() != "Windows":
        return _result("proxy", "Proxy setting", "unknown", "Checked on Windows only.")
    try:
        output = subprocess.run(
            ["reg", "query",
             r"HKCU\Software\Microsoft\Windows\CurrentVersion\Internet Settings",
             "/v", "ProxyEnable"],
            capture_output=True, text=True, errors="replace", timeout=10,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        ).stdout
    except (OSError, subprocess.SubprocessError):
        output = ""
    if "0x1" in output:
        return _result("proxy", "Proxy setting", "fail", "A manual proxy is switched on.")
    if "0x0" in output:
        return _result("proxy", "Proxy setting", "pass", "No manual proxy.")
    return _result("proxy", "Proxy setting", "unknown", "Could not read the proxy setting.")


def run_checks():
    results = []
    for key, check in (("address", check_address), ("internet", check_internet),
                       ("dns", check_dns), ("proxy", check_proxy)):
        try:
            results.append(check())
        except Exception as exc:  # one broken check must not stop the others
            results.append(_result(key, key.title(), "unknown", f"Check failed: {exc}"))
    return results
