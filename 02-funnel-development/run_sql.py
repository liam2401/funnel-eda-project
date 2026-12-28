"""Run the SQLite funnel query against the validated local CSV."""
import argparse
import json
import sqlite3
from pathlib import Path

from funnel import load_events


def run_sql(events):
    sql = Path(__file__).with_name("funnel.sql").read_text(encoding="utf-8-sig")
    with sqlite3.connect(":memory:") as db:
        db.row_factory = sqlite3.Row
        db.execute("CREATE TABLE events (event_id TEXT PRIMARY KEY, user_id TEXT NOT NULL, "
                   "event_type TEXT NOT NULL, event_time TEXT NOT NULL, traffic_source TEXT NOT NULL)")
        db.executemany("INSERT INTO events VALUES (?, ?, ?, ?, ?)",
                       ((e.event_id, e.user_id, e.event_type,
                         e.time.isoformat(timespec="microseconds"), e.traffic_source) for e in events))
        db.execute("CREATE INDEX event_lookup ON events(user_id, event_type, event_time)")
        setup, marker, result = sql.partition("-- FINAL RESULT")
        if not marker:
            raise ValueError("Missing final result marker in funnel.sql")
        db.executescript(setup)
        return [dict(row) for row in db.execute(result)]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", nargs="?", type=Path,
                        default=Path(__file__).resolve().parent.parent / "user_events.csv")
    args = parser.parse_args()
    print(json.dumps(run_sql(load_events(args.csv)), indent=2))

