import itertools
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from engine.network_flow import ANSWERS, next_step
from system import network_checks
from utils.tech_report import export_tech_report


def checks(address="pass", internet="pass", dns="pass", proxy="pass"):
    values = dict(address=address, internet=internet, dns=dns, proxy=proxy)
    return [{"key": k, "title": k, "status": v, "detail": ""} for k, v in values.items()]


class FlowTests(unittest.TestCase):
    def test_every_path_ends_in_a_conclusion(self):
        for statuses in itertools.product(("pass", "fail", "unknown"), repeat=4):
            for choice in ANSWERS:
                answers = {}
                step = next_step(checks(*statuses), answers)
                for _ in range(5):
                    step = next_step(checks(*statuses), answers)
                    if step["type"] == "conclusion":
                        break
                    self.assertNotIn(step["key"], answers)
                    answers[step["key"]] = choice
                self.assertEqual(step["type"], "conclusion")

    def test_dns_failure_offers_repair(self):
        self.assertEqual(next_step(checks(dns="fail"), {})["repair"], "flush_dns")

    def test_router_blamed_when_other_devices_fail(self):
        step = next_step(checks(internet="fail", dns="fail"), {"others": "no"})
        self.assertIn("router", step["cause"])


class CheckTests(unittest.TestCase):
    def test_self_assigned_address_fails(self):
        with mock.patch.object(network_checks, "_addresses", return_value=["169.254.3.4"]):
            self.assertEqual(network_checks.check_address()["status"], "fail")

    def test_offline_internet_check_fails(self):
        with mock.patch("socket.create_connection", side_effect=OSError):
            self.assertEqual(network_checks.check_internet()["status"], "fail")


class ReportTests(unittest.TestCase):
    def test_report_escapes_user_text(self):
        with tempfile.TemporaryDirectory() as folder:
            path = export_tech_report("<script>x</script>", checks(), {"one_site": "yes"},
                                      {"cause": "c", "steps": ["s"]}, {}, output_dir=folder)
            page = Path(path).read_text(encoding="utf-8")
            self.assertNotIn("<script>", page)
            self.assertIn("&lt;script&gt;", page)
