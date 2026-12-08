import unittest
from system.system_analyzer import analyze_system


class SystemAnalyzerTests(unittest.TestCase):
    def test_normal_metrics(self):
        result = analyze_system({"cpu_usage": 20, "ram_usage": 40, "disk_usage": 60})
        self.assertEqual(result["status"], "Normal")
        self.assertEqual(result["findings"], [])

    def test_warning_cpu(self):
        result = analyze_system({"cpu_usage": 85, "ram_usage": 40, "disk_usage": 60})
        self.assertEqual(result["status"], "Warning")
        self.assertEqual(result["findings"][0]["metric"], "cpu_usage")

    def test_critical_disk(self):
        result = analyze_system({"cpu_usage": 10, "ram_usage": 20, "disk_usage": 98})
        self.assertEqual(result["status"], "Critical")

    def test_missing_metrics(self):
        with self.assertRaises(ValueError):
            analyze_system({"cpu_usage": 10})


if __name__ == "__main__":
    unittest.main()
