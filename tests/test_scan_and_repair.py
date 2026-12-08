import tempfile
import unittest
from pathlib import Path
from unittest import mock

from repair.actions import run_action
from system.driver_scan import parse_devices


class ScanAndRepairTests(unittest.TestCase):
    def test_parse_no_problems(self):
        self.assertEqual(parse_devices(""), [])

    def test_parse_single_device(self):
        devices = parse_devices('{"Name":"Camera","ConfigManagerErrorCode":28}')
        self.assertEqual(devices[0]["meaning"], "Drivers are not installed.")

    def test_repair_needs_confirmation(self):
        with mock.patch("subprocess.run") as run, self.assertRaises(PermissionError):
            run_action("flush_dns")
        run.assert_not_called()

    def test_confirmed_repair_runs_and_is_logged(self):
        done = mock.Mock(returncode=0, stdout="Flushed.", stderr="")
        with tempfile.TemporaryDirectory() as folder, \
                mock.patch("platform.system", return_value="Windows"), \
                mock.patch("subprocess.run", return_value=done):
            log = Path(folder) / "log.txt"
            self.assertTrue(run_action("flush_dns", confirmed=True, log_path=log)["success"])
            self.assertIn("flush_dns", log.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
