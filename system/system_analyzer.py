"""Transparent system threshold checks. Thresholds are heuristics, not diagnoses."""


def analyze_system(system_info):
    required = ("cpu_usage", "ram_usage", "disk_usage")
    missing = [key for key in required if key not in system_info]
    if missing:
        raise ValueError(f"Missing required system metrics: {', '.join(missing)}")

    findings = []
    checks = [
        ("cpu_usage", 80, 95, "High CPU usage",
         "CPU usage is elevated. Check Task Manager for resource-intensive applications."),
        ("ram_usage", 85, 95, "High memory usage",
         "Available memory may be limited. Inspect memory-heavy applications."),
        ("disk_usage", 90, 97, "Low storage headroom",
         "The system drive is nearly full. Safely remove unnecessary files or move data."),
    ]
    for key, warning_at, critical_at, title, message in checks:
        value = float(system_info[key])
        if value >= critical_at:
            severity = "Critical"
        elif value >= warning_at:
            severity = "Warning"
        else:
            continue
        findings.append({
            "metric": key, "severity": severity, "title": title,
            "message": message, "value": value,
        })

    if any(f["severity"] == "Critical" for f in findings):
        status = "Critical"
    elif findings:
        status = "Warning"
    else:
        status = "Normal"
    return {"status": status, "findings": findings}
