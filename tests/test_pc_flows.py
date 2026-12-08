import itertools
import tempfile
import unittest
from pathlib import Path

from engine.pc_flows import slow_step, storage_step
from system.pc_checks import folder_size, run_slow_checks


class PcTests(unittest.TestCase):
    def test_every_path_ends(self):
        trees = ((slow_step, ("space", "memory", "cpu", "uptime")),
                 (storage_step, ("space", "health", "temp", "downloads", "videos")))
        for step_for, keys in trees:
            for statuses in itertools.product(("pass", "fail"), repeat=len(keys)):
                checks = [{"key": k, "status": s} for k, s in zip(keys, statuses)]
                for choice in ("yes", "no", "unsure"):
                    answers = {}
                    step = step_for(checks, answers)
                    while step["type"] == "question":
                        self.assertNotIn(step["key"], answers)
                        answers[step["key"]] = choice
                        step = step_for(checks, answers)
                    self.assertTrue(step["steps"])

    def test_folder_size(self):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "a").write_bytes(b"12345")
            self.assertEqual(folder_size(folder), (5, True))

    def test_slow_checks_run(self):
        self.assertEqual(len(run_slow_checks()), 5)
