import tempfile
import unittest
from pathlib import Path
from storage.database import Database


class DatabaseTests(unittest.TestCase):
    def test_save_and_read_record(self):
        with tempfile.TemporaryDirectory() as folder:
            db = Database(Path(folder) / "test.db")
            report = {
                "symptom": "Wi-Fi keeps disconnecting",
                "category": "Network",
                "confidence": 0.82,
                "system_status": "Normal",
            }
            record_id = db.save_diagnosis(report)
            records = db.get_recent_diagnoses()
            self.assertEqual(record_id, 1)
            self.assertEqual(records[0]["category"], "Network")


if __name__ == "__main__":
    unittest.main()
