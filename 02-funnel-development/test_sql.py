import unittest
from dataclasses import replace
from pathlib import Path

from funnel import calculate_funnel, load_events
from run_sql import run_sql
from test_funnel import event


class SqlTests(unittest.TestCase):
    def compare(self, events):
        expected = calculate_funnel(events)
        rows = run_sql(events)
        for source, stages in [(None, expected["overall"]), *expected["by_source"].items()]:
            actual = [{k: v for k, v in row.items() if k != "source"}
                      for row in rows if row["source"] == source]
            self.assertEqual(actual, stages)

    def test_synthetic(self):
        events = [event("page_view", 1), event("add_to_cart", 1),
                      event("add_to_cart", 2), event("checkout_start", 3),
                      event("payment_info", 4), event("purchase", 5),
                      event("page_view", 2, "v", "social")]
        self.compare([replace(e, event_id=str(i)) for i, e in enumerate(events)])
        self.compare([])

    def test_local_dataset(self):
        path = Path(__file__).resolve().parent.parent / "user_events.csv"
        if not path.exists():
            self.skipTest("Local source CSV unavailable")
        self.compare(load_events(path))

