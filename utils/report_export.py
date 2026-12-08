"""Export a diagnostic report as a readable JSON file."""
import json
from datetime import datetime
from pathlib import Path


def export_report(report, output_dir=None):
    folder = Path(output_dir) if output_dir else Path(__file__).resolve().parents[1] / "reports"
    folder.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = folder / f"techpal_diagnostic_{timestamp}.json"
    output_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return str(output_path)
