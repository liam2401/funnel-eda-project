import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

from funnel import Event, STAGES, calculate_funnel, load_events


def event(stage, minute, user="u", source="email"):
    return Event(str(minute), user, stage, datetime(2026, 1, 1) + timedelta(minutes=minute), source)


class FunnelTests(unittest.TestCase):
    def test_order_and_unique_users(self):
        events = [event("purchase", 0), event("page_view", 1),
                  event("add_to_cart", 2), event("add_to_cart", 3),
                  event("checkout_start", 4), event("payment_info", 5),
                  event("purchase", 6), event("page_view", 7, "v", "social")]
        result = calculate_funnel(reversed(events))
        self.assertEqual([r["users"] for r in result["overall"]], [2, 1, 1, 1, 1])
        self.assertEqual(result["overall"][1]["progression"], 0.5)
        self.assertEqual(result["by_source"]["social"][0]["users"], 1)

    def test_ties_and_missing_stages(self):
        result = calculate_funnel([event("page_view", 1), event("add_to_cart", 1),
                                   event("purchase", 2)])
        self.assertEqual([r["users"] for r in result["overall"]], [1, 0, 0, 0, 0])
        self.assertIsNone(result["overall"][2]["progression"])

    def test_empty_and_no_view(self):
        for events in ([], [event("purchase", 1)]):
            result = calculate_funnel(events)
            self.assertEqual(result["by_source"], {})
            self.assertIsNone(result["overall"][0]["share_of_first"])

    def test_attribution_first_view(self):
        result = calculate_funnel([event("page_view", 2, source="social"),
                                   event("page_view", 1), event("add_to_cart", 3)])
        self.assertEqual(list(result["by_source"]), ["email"])

    def test_invalid_csv(self):
        header = "event_id,user_id,event_type,event_date,traffic_source\n"
        rows = ["1,u,page_view,invalid,email\n", "1,u,page_view,2026-01-01,\n",
                "1,u,unknown,2026-01-01,email\n",
                "1,u,page_view,2026-01-01,email\n1,u,purchase,2026-01-02,email\n"]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "events.csv"
            for row in rows:
                path.write_text(header + row, encoding="utf-8")
                with self.assertRaises(ValueError):
                    load_events(path)


if __name__ == "__main__":
    unittest.main()
