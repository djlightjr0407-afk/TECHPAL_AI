"""One-page, printable HTML report to hand to a technician."""
from datetime import datetime
from html import escape
from pathlib import Path

from engine.network_flow import QUESTIONS

OUTCOMES = {"yes": "Fixed", "no": "Not fixed", None: "Not recorded"}


def export_tech_report(symptom, checks, answers, conclusion, system_info,
                       outcome=None, repairs=(), output_dir=None,
                       kind="Network", questions=QUESTIONS):
    folder = Path(output_dir) if output_dir else Path(__file__).resolve().parents[1] / "reports"
    folder.mkdir(parents=True, exist_ok=True)
    now = datetime.now().astimezone()

    def rows(pairs):
        return "".join("<tr>" + "".join(f"<td>{escape(str(v))}</td>" for v in row) + "</tr>"
                       for row in pairs) or "<tr><td>None</td></tr>"

    pc = [(label, f"{system_info[key]}{unit}") for label, key, unit in (
        ("System", "operating_system", ""), ("Version", "operating_version", ""),
        ("Processor", "processor", ""), ("Memory", "total_ram", " GB"),
        ("Free disk", "free_disk", " GB")) if key in system_info]
    page = f"""<!doctype html><meta charset="utf-8"><title>TechPal report</title>
<style>body{{font:14px sans-serif;max-width:720px;margin:24px auto;padding:0 16px}}
table{{border-collapse:collapse;width:100%}}td{{border:1px solid #bbb;padding:5px;vertical-align:top}}</style>
<h1>TechPal {escape(kind)} report</h1><p>{escape(now.strftime("%Y-%m-%d %H:%M %z"))}</p>
<h2>Problem described</h2><p>{escape(symptom or "Not described")}</p>
<h2>Likely cause</h2><p><b>{escape(conclusion["cause"])}</b></p>
<p>Result after trying the steps: {OUTCOMES[outcome]}</p>
<h2>Automatic checks</h2><table>{rows((c["title"], c["status"].upper(), c["detail"]) for c in checks)}</table>
<h2>User's answers</h2><table>{rows((questions[k], v) for k, v in answers.items())}</table>
<h2>Suggested steps (not necessarily tried)</h2><ol>{"".join(f"<li>{escape(s)}</li>" for s in conclusion["steps"])}</ol>
<h2>Repairs run by the app</h2><table>{rows((r,) for r in repairs)}</table>
<h2>Computer</h2><table>{rows(pc)}</table>"""
    path = folder / f"techpal_{kind.split()[0].lower()}_{now.strftime('%Y%m%d_%H%M%S')}.html"
    path.write_text(page, encoding="utf-8")
    return str(path)
