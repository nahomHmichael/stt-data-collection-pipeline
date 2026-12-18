"""Offline speech metadata replay into a transactional SQLite catalog."""

import argparse
import hashlib
import json
import re
import sqlite3
from contextlib import closing
from pathlib import Path


def validate(row):
    required = {
        "record_id",
        "language",
        "duration_ms",
        "transcript",
        "provenance",
        "consent",
    }
    if not isinstance(row, dict) or set(row) != required:
        raise ValueError("invalid metadata fields")
    for field, limit in (("record_id", 120), ("transcript", 5000)):
        item = row[field]
        if not isinstance(item, str) or not item.strip() or len(item) > limit:
            raise ValueError(f"invalid {field}")
    if not isinstance(row["language"], str) or not re.fullmatch(
        "[a-z]{2,3}", row["language"]
    ):
        raise ValueError("invalid language code")
    if type(row["duration_ms"]) is not int or not 0 < row["duration_ms"] <= 600_000:
        raise ValueError("invalid duration")
    if (row["provenance"], row["consent"]) not in (
        ("synthetic", "not_applicable"),
        ("consented_recording", "granted"),
    ):
        raise ValueError("unsupported provenance or consent")


def ingest(source: Path, database: Path) -> dict[str, int]:
    database.parent.mkdir(parents=True, exist_ok=True)
    counts = {"inserted": 0, "duplicates": 0, "rejected": 0}
    with (
        source.open(encoding="utf-8-sig") as stream,
        closing(sqlite3.connect(database)) as conn,
        conn,
    ):
        conn.execute("BEGIN IMMEDIATE")
        conn.execute("""CREATE TABLE IF NOT EXISTS recordings (
            record_id TEXT PRIMARY KEY NOT NULL, language TEXT NOT NULL,
            duration_ms INTEGER NOT NULL, transcript TEXT NOT NULL,
            provenance TEXT NOT NULL, consent TEXT NOT NULL, payload TEXT NOT NULL
        )""")
        conn.execute("""CREATE TABLE IF NOT EXISTS rejects (
            digest TEXT NOT NULL, line_number INTEGER NOT NULL, reason TEXT NOT NULL,
            PRIMARY KEY (digest, line_number, reason)
        )""")
        for line_number, line in enumerate(stream, 1):
            if not line.strip():
                continue
            try:
                try:
                    row = json.loads(line)
                except json.JSONDecodeError:
                    raise ValueError("malformed JSON") from None
                validate(row)
                payload = json.dumps(row, sort_keys=True, ensure_ascii=False)
                key = row["record_id"]
                previous = conn.execute(
                    "SELECT payload FROM recordings WHERE record_id = ?", (key,)
                ).fetchone()
                if previous:
                    if previous[0] != payload:
                        raise ValueError("record ID conflicts with an existing record")
                    counts["duplicates"] += 1
                    continue
                conn.execute(
                    "INSERT INTO recordings VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (
                        key,
                        row["language"],
                        row["duration_ms"],
                        row["transcript"],
                        row["provenance"],
                        row["consent"],
                        payload,
                    ),
                )
                counts["inserted"] += 1
            except ValueError as exc:
                digest = hashlib.sha256(line.encode()).hexdigest()
                conn.execute(
                    "INSERT OR IGNORE INTO rejects VALUES (?, ?, ?)",
                    (digest, line_number, str(exc)),
                )
                counts["rejected"] += 1
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("database", type=Path)
    arguments = parser.parse_args()
    print(json.dumps(ingest(arguments.source, arguments.database), sort_keys=True))


if __name__ == "__main__":
    main()
