"""Approved repairs only. Commands are fixed here, never built from user or model text."""
import platform
import subprocess
from datetime import datetime
from pathlib import Path

ACTIONS = {
    "flush_dns": {
        "title": "Clear DNS cache",
        "description": "Runs 'ipconfig /flushdns'. Windows forgets saved website addresses "
                       "and looks them up again. No files are changed.",
        "command": ["ipconfig", "/flushdns"],
    },
}
LOG_PATH = Path(__file__).resolve().parents[1] / "reports" / "repair_log.txt"


def run_action(action_id, confirmed=False, log_path=LOG_PATH):
    action = ACTIONS[action_id]  # unknown ids raise KeyError
    if not confirmed:
        raise PermissionError("The user must confirm a repair before it runs.")
    if platform.system() != "Windows":
        raise RuntimeError("This repair currently supports Windows only.")
    result = subprocess.run(
        action["command"], capture_output=True, text=True, errors="replace", timeout=30,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    success = result.returncode == 0
    log_path = Path(log_path)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a", encoding="utf-8") as log:
        stamp = datetime.now().astimezone().isoformat(timespec="seconds")
        log.write(f"{stamp} {action_id} exit={result.returncode}\n")
    return {"success": success, "output": (result.stdout or result.stderr).strip()}
