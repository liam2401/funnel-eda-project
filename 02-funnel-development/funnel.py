"""Ordered, per-user funnel metrics for the local event CSV."""
import argparse
import csv
import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

STAGES = ("page_view", "add_to_cart", "checkout_start", "payment_info", "purchase")
REQUIRED = ("event_id", "user_id", "event_type", "event_date", "traffic_source")


@dataclass(frozen=True)
class Event:
    event_id: str
    user_id: str
    event_type: str
    time: datetime
    traffic_source: str


def load_events(path):
    events = []
    seen = set()
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if not set(REQUIRED).issubset(reader.fieldnames or []):
            raise ValueError("Missing required columns")
        for line, row in enumerate(reader, 2):
            if None in row or any(not (row.get(k) or "").strip() for k in REQUIRED):
                raise ValueError(f"Missing or malformed field on line {line}")
            values = {k: row[k].strip() for k in REQUIRED}
            if values["event_id"] in seen:
                raise ValueError(f"Duplicate event ID on line {line}")
            if values["event_type"] not in STAGES:
                raise ValueError(f"Unknown event type on line {line}")
            try:
                time = datetime.fromisoformat(values["event_date"])
            except ValueError as exc:
                raise ValueError(f"Invalid timestamp on line {line}") from exc
            if time.tzinfo is not None:
                raise ValueError(f"Expected timezone-naive timestamp on line {line}")
            seen.add(values["event_id"])
            events.append(Event(values["event_id"], values["user_id"],
                                values["event_type"], time, values["traffic_source"]))
    return events


def calculate_funnel(events):
    """Count each user once per stage, requiring strictly increasing timestamps."""
    users = {}
    for event in events:
        users.setdefault(event.user_id, []).append(event)
    counts = [0] * len(STAGES)
    channels = {}
    for history in users.values():
        history.sort(key=lambda e: (e.time, e.event_id))
        first = next((e for e in history if e.event_type == STAGES[0]), None)
        if first is None:
            continue
        channel_counts = channels.setdefault(first.traffic_source, [0] * len(STAGES))
        index = 0
        last_time = None
        for event in history:
            if index == len(STAGES):
                break
            if event.event_type == STAGES[index] and (last_time is None or event.time > last_time):
                counts[index] += 1
                channel_counts[index] += 1
                last_time = event.time
                index += 1
    return {"overall": summarize(counts),
            "by_source": {source: summarize(values) for source, values in sorted(channels.items())}}


def summarize(counts):
    base = counts[0]
    return [
        {"stage": stage, "users": count,
         "share_of_first": count / base if base else None,
         "progression": count / counts[i - 1] if i and counts[i - 1] else None,
         "dropped_from_previous": counts[i - 1] - count if i else None}
        for i, (stage, count) in enumerate(zip(STAGES, counts))
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", nargs="?", type=Path,
                        default=Path(__file__).resolve().parent.parent / "user_events.csv")
    args = parser.parse_args()
    try:
        result = calculate_funnel(load_events(args.csv))
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Error: {exc}\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
