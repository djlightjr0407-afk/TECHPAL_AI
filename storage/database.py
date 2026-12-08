"""SQLite persistence for local diagnostic history."""
import json
import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path


class Database:
    def __init__(self, db_path=None):
        self.db_path = Path(db_path) if db_path else (
            Path(__file__).resolve().parents[1] / "data" / "techpal_history.db"
        )
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._create_table()

    def _connect(self):
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _create_table(self):
        with closing(self._connect()) as connection, connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS diagnoses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at TEXT NOT NULL,
                    symptom TEXT NOT NULL,
                    category TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    system_status TEXT NOT NULL,
                    report_json TEXT NOT NULL
                )
            """)

    def save_diagnosis(self, report):
        created_at = datetime.now().astimezone().isoformat(timespec="seconds")
        stored = dict(report)
        stored["created_at"] = created_at
        with closing(self._connect()) as connection, connection:
            cursor = connection.execute(
                """INSERT INTO diagnoses
                   (created_at, symptom, category, confidence, system_status, report_json)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (created_at, stored["symptom"], stored["category"],
                 stored["confidence"], stored["system_status"],
                 json.dumps(stored, ensure_ascii=False)),
            )
            return cursor.lastrowid

    def get_recent_diagnoses(self, limit=10):
        with closing(self._connect()) as connection, connection:
            rows = connection.execute(
                """SELECT id, created_at, symptom, category, confidence, system_status
                   FROM diagnoses ORDER BY id DESC LIMIT ?""",
                (int(limit),),
            ).fetchall()
        return [dict(row) for row in rows]
