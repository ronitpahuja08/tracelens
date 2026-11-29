import unittest

from tracelens import parse_trace, summarize


class TraceTests(unittest.TestCase):
    def test_summary_handles_out_of_order_events_and_missing_usage(self):
        trace = parse_trace({"version": 1, "run_id": "run", "events": [
            {"id": "b", "type": "error", "timestamp": "2026-01-01T00:00:03Z"},
            {"id": "a", "type": "tool", "timestamp": "2026-01-01T00:00:00Z"},
        ]})
        summary = summarize(trace)
        self.assertEqual(summary["duration_seconds"], 3)
        self.assertEqual(summary["errors"], 1)
        self.assertIsNone(summary["input_tokens"])

    def test_rejects_duplicate_ids_and_unzoned_timestamps(self):
        event = {"id": "a", "type": "tool", "timestamp": "2026-01-01T00:00:00Z"}
        with self.assertRaisesRegex(ValueError, "duplicate"):
            parse_trace({"version": 1, "run_id": "r", "events": [event, event]})
        with self.assertRaisesRegex(ValueError, "timezone"):
            parse_trace({"version": 1, "run_id": "r", "events": [dict(event, timestamp="2026-01-01")]})


if __name__ == "__main__":
    unittest.main()
