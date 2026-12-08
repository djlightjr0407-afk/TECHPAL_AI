"""Read-only collection of basic local system metrics."""
import platform
import psutil


def get_system_info():
    cpu_usage = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory()
    disk_path = "C:\\" if platform.system() == "Windows" else "/"
    disk = psutil.disk_usage(disk_path)
    return {
        "cpu_usage": round(cpu_usage, 1),
        "cpu_cores": psutil.cpu_count(logical=True) or 0,
        "total_ram": round(memory.total / (1024 ** 3), 2),
        "used_ram": round(memory.used / (1024 ** 3), 2),
        "available_ram": round(memory.available / (1024 ** 3), 2),
        "ram_usage": round(memory.percent, 1),
        "total_disk": round(disk.total / (1024 ** 3), 2),
        "used_disk": round(disk.used / (1024 ** 3), 2),
        "free_disk": round(disk.free / (1024 ** 3), 2),
        "disk_usage": round(disk.percent, 1),
        "operating_system": platform.system(),
        "operating_version": platform.release(),
        "processor": platform.processor() or platform.machine(),
    }
