import unittest
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from tracelens import parse_trace, summarize


class TraceTests(unittest.TestCase):
    def test_cli_reads_example_and_rejects_invalid_json(self):
        root = Path(__file__).resolve().parent.parent
        result = subprocess.run(
            [sys.executable, str(root / "tracelens.py"), str(root / "examples" / "sample.json")],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout)["input_tokens"], 150)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "invalid.json"
            path.write_text("{", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(root / "tracelens.py"), str(path)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(result.returncode, 2)
            self.assertIn("Unable to import trace", result.stderr)

    def test_rejects_boolean_version(self):
        with self.assertRaisesRegex(ValueError, "version"):
            parse_trace({"version": True, "run_id": "r", "events": []})

    def test_summary_handles_out_of_order_events_and_missing_usage(self):
        trace = parse_trace({"version": 1, "run_id": "run", "events": [
            {"id": "b", "type": "error", "timestamp": "2026-01-01T00:00:03Z"},
            {"id": "a", "type": "tool", "timestamp": "2026-01-01T00:00:00Z"},
        ]})
        summary = summarize(trace)
        self.assertEqual(summary["duration_seconds"], 3)
        self.assertEqual(summary["errors"], 1)
        self.assertEqual(summary["events_by_type"], {"error": 1, "tool": 1})
        self.assertIsNone(summary["input_tokens"])

    def test_empty_trace_has_no_event_types(self):
        summary = summarize(parse_trace({"version": 1, "run_id": "empty", "events": []}))
        self.assertEqual(summary["events_by_type"], {})
        self.assertIsNone(summary["duration_seconds"])

    def test_token_coverage_distinguishes_missing_and_zero_usage(self):
        trace = parse_trace({"version": 1, "run_id": "r", "events": [
            {"id": "a", "type": "tool", "timestamp": "2026-01-01T00:00:00Z", "input_tokens": 0},
            {"id": "b", "type": "tool", "timestamp": "2026-01-01T00:00:01Z"},
        ]})
        summary = summarize(trace)
        self.assertEqual(summary["input_tokens"], 0)
        self.assertEqual(summary["input_tokens_reported_events"], 1)
        self.assertEqual(summary["output_tokens_reported_events"], 0)

    def test_rejects_duplicate_ids_and_unzoned_timestamps(self):
        event = {"id": "a", "type": "tool", "timestamp": "2026-01-01T00:00:00Z"}
        with self.assertRaisesRegex(ValueError, "duplicate"):
            parse_trace({"version": 1, "run_id": "r", "events": [event, event]})
        with self.assertRaisesRegex(ValueError, "timezone"):
            parse_trace({"version": 1, "run_id": "r", "events": [dict(event, timestamp="2026-01-01")]})


if __name__ == "__main__":
    unittest.main()
