import json
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from speech_metadata import ingest


class SpeechMetadataTest(unittest.TestCase):
    def test_replay_preserves_first_valid_record_and_audits_rejects(self):
        valid = {
            "record_id": "a",
            "language": "am",
            "duration_ms": 1200,
            "transcript": "Fixture",
            "provenance": "synthetic",
            "consent": "not_applicable",
        }
        with tempfile.TemporaryDirectory() as folder:
            source, db = Path(folder) / "input.jsonl", Path(folder) / "demo.sqlite"
            rows = [
                valid,
                valid,
                {**valid, "duration_ms": 1300},
                {**valid, "consent": "unknown"},
            ]
            source.write_text("\n".join(map(json.dumps, rows)) + "\n{bad json\n")
            self.assertEqual(
                ingest(source, db), {"inserted": 1, "duplicates": 1, "rejected": 3}
            )
            self.assertEqual(
                ingest(source, db), {"inserted": 0, "duplicates": 2, "rejected": 3}
            )
            with closing(sqlite3.connect(db)) as conn:
                self.assertEqual(
                    conn.execute("SELECT duration_ms FROM recordings").fetchall(),
                    [(1200,)],
                )
                self.assertEqual(
                    conn.execute("SELECT count(*) FROM rejects").fetchone(), (3,)
                )

    def test_invalid_encoding_rolls_back_batch(self):
        with tempfile.TemporaryDirectory() as folder:
            source, db = Path(folder) / "input", Path(folder) / "db"
            source.write_bytes(b"{}\n" * 10000 + b"\xff")
            with self.assertRaises(UnicodeDecodeError):
                ingest(source, db)
            with closing(sqlite3.connect(db)) as conn:
                self.assertEqual(
                    conn.execute("SELECT name FROM sqlite_master").fetchall(), []
                )

    def test_fixture(self):
        with tempfile.TemporaryDirectory() as folder:
            result = ingest(
                Path(__file__).parent / "fixtures/speech_metadata.jsonl",
                Path(folder) / "db",
            )
            self.assertEqual(result, {"inserted": 2, "duplicates": 1, "rejected": 1})
