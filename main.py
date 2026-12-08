"""Start TECHPAL AI: a local web server on this PC only, opened in your browser."""
import json
import mimetypes
import secrets
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from engine.diagnostic_engine import create_diagnosis
from engine.ml_engine import SymptomClassifier
from engine.network_flow import ANSWERS, QUESTIONS, next_step
from engine.pc_flows import SLOW_QUESTIONS, STORAGE_QUESTIONS, slow_step, storage_step
from repair.actions import ACTIONS, run_action
from storage.database import Database
from system.driver_scan import scan_problem_devices
from system.network_checks import run_checks
from system.pc_checks import run_slow_checks, run_storage_checks
from system.system_analyzer import analyze_system
from system.system_monitor import get_system_info
from utils.report_export import export_report
from utils.tech_report import export_tech_report

ROOT = Path(__file__).resolve().parent
PAGES = {"/": ROOT / "web" / "index.html", "/style.css": ROOT / "web" / "style.css",
         "/app.js": ROOT / "web" / "app.js", "/logo.png": ROOT / "assets" / "logo.png"}

GUIDES = {
    "network": {"title": "Network", "checks": run_checks, "step": next_step, "questions": QUESTIONS},
    "slow": {"title": "Slow PC", "checks": run_slow_checks, "step": slow_step,
             "questions": SLOW_QUESTIONS},
    "storage": {"title": "Storage", "checks": run_storage_checks, "step": storage_step,
                "questions": STORAGE_QUESTIONS},
}


class App:
    """What the page can ask for. Check results are kept here, not trusted from the browser."""

    def __init__(self, database=None):
        self.database = database or Database()
        self.classifier = SymptomClassifier()
        self.guide, self.checks, self.answers, self.repairs = None, [], {}, []
        self.last_report = None

    def system(self, data):
        metrics = get_system_info()
        return {"metrics": metrics, "analysis": analyze_system(metrics)}

    def diagnose(self, data):
        symptom = str(data.get("symptom", "")).strip()
        if len(symptom) < 8:
            raise ValueError("Please describe the problem in at least 8 characters.")
        metrics = get_system_info()
        report = create_diagnosis(symptom, self.classifier.predict(symptom),
                                  analyze_system(metrics), metrics)
        report["record_id"] = self.database.save_diagnosis(report)
        self.last_report = report
        return report

    def export(self, data):
        if not self.last_report:
            raise ValueError("Run a diagnosis first.")
        return {"path": export_report(self.last_report)}

    def history(self, data):
        return {"records": self.database.get_recent_diagnoses(limit=10)}

    def drivers(self, data):
        return {"devices": scan_problem_devices()}

    def _guide(self):
        if self.guide is None:
            raise ValueError("Run the checks first.")
        step = GUIDES[self.guide]["step"](self.checks, self.answers)
        return {"checks": self.checks, "step": step}

    def guide_start(self, data):
        guide = data.get("guide")
        if guide not in GUIDES:
            raise ValueError("Unknown troubleshooter.")
        checks = GUIDES[guide]["checks"]()
        self.guide, self.checks, self.answers = guide, checks, {}
        return self._guide()

    def guide_answer(self, data):
        key, value = data.get("key"), data.get("value")
        if not self.guide or key not in GUIDES[self.guide]["questions"] or value not in ANSWERS:
            raise ValueError("Run the checks first.")
        self.answers[key] = value
        return self._guide()

    def guide_report(self, data):
        if self.guide is None:
            raise ValueError("Run the checks first.")
        step = self._guide()["step"]
        if step["type"] != "conclusion":
            raise ValueError("Finish the troubleshooter first.")
        outcome = data.get("outcome") if data.get("outcome") in ("yes", "no") else None
        guide = GUIDES[self.guide]
        return {"path": export_tech_report(
            str(data.get("symptom", "")), self.checks, self.answers, step, get_system_info(),
            outcome, self.repairs, kind=guide["title"], questions=guide["questions"])}

    def repair(self, data):
        action_id = data.get("id")
        if action_id not in ACTIONS:
            raise ValueError("Unknown repair.")
        result = run_action(action_id, confirmed=data.get("confirmed") is True)
        word = "succeeded" if result["success"] else "failed"
        self.repairs.append(f'{ACTIONS[action_id]["title"]}: {word}')
        return result


ROUTES = ("system", "diagnose", "export", "history", "drivers", "guide_start",
          "guide_answer", "guide_report", "repair")


def make_server(app, token, port=0):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format, *args):
            pass

        def send(self, status, body, content_type="application/json"):
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def local(self):
            # Refuse other host names, so another website cannot point itself at this server.
            return self.headers.get("Host", "").split(":")[0] in ("127.0.0.1", "localhost")

        def do_GET(self):
            path = PAGES.get(self.path.split("?")[0])
            if not self.local() or not path:
                return self.send(404, b"Not found", "text/plain")
            self.send(200, path.read_bytes(), mimetypes.guess_type(path.name)[0] or "text/plain")

        def do_POST(self):
            name = self.path.removeprefix("/api/")
            # The token stops other websites from asking this app to scan or repair.
            if not self.local() or self.headers.get("X-Token") != token or name not in ROUTES:
                return self.send(403, b'{"error": "Not allowed. Reopen the app."}')
            try:
                length = min(int(self.headers.get("Content-Length", 0)), 20000)
                data = json.loads(self.rfile.read(length) or b"{}")
                status, result = 200, getattr(app, name)(data)
            except Exception as exc:
                status, result = 400, {"error": str(exc)}
            self.send(status, json.dumps(result).encode())

    class Server(ThreadingHTTPServer):
        allow_reuse_address = False

    return Server(("127.0.0.1", port), Handler)


def main():
    token = secrets.token_urlsafe(24)
    app = App()
    try:
        server = make_server(app, token, 8765)  # a fixed port lets the browser remember the theme
    except OSError:
        server = make_server(app, token)
    url = f"http://127.0.0.1:{server.server_port}/#{token}"
    print(f"TECHPAL AI is running at {url}\nClose this window or press Ctrl+C to stop.")
    webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
