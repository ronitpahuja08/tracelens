"""Import and summarize version 1 TraceLens JSON files locally."""

import argparse
import json
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path


def parse_trace(value):
    if not isinstance(value, dict) or type(value.get("version")) is not int or value["version"] != 1:
        raise ValueError("trace must be an object with version 1")
    if not isinstance(value.get("run_id"), str) or not value["run_id"].strip():
        raise ValueError("run_id must be a non-empty string")
    events = value.get("events")
    if not isinstance(events, list):
        raise ValueError("events must be an array")
    ids = set()
    for index, event in enumerate(events):
        if not isinstance(event, dict):
            raise ValueError(f"event {index} must be an object")
        for key in ("id", "type", "timestamp"):
            if not isinstance(event.get(key), str) or not event[key].strip():
                raise ValueError(f"event {index} {key} must be a non-empty string")
        if event["id"] in ids:
            raise ValueError(f"duplicate event id: {event['id']}")
        ids.add(event["id"])
        try:
            timestamp = datetime.fromisoformat(event["timestamp"].replace("Z", "+00:00"))
        except ValueError as error:
            raise ValueError(f"event {index} has an invalid timestamp") from error
        if timestamp.utcoffset() is None:
            raise ValueError(f"event {index} timestamp must include a timezone")
        for key in ("input_tokens", "output_tokens"):
            if key in event and (type(event[key]) is not int or event[key] < 0):
                raise ValueError(f"event {index} {key} must be a non-negative integer")
    return value


def summarize(trace):
    events = trace["events"]
    times = [datetime.fromisoformat(event["timestamp"].replace("Z", "+00:00")) for event in events]
    usage = {}
    for key in ("input_tokens", "output_tokens"):
        values = [event[key] for event in events if key in event]
        usage[key] = sum(values) if values else None
        usage[f"{key}_reported_events"] = len(values)
    return {
        "run_id": trace["run_id"],
        "events": len(events),
        "events_by_type": dict(sorted(Counter(event["type"] for event in events).items())),
        "errors": sum(event["type"] == "error" for event in events),
        "duration_seconds": (max(times) - min(times)).total_seconds() if times else None,
        **usage,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description="Summarize an agent trace locally")
    parser.add_argument("trace", type=Path)
    args = parser.parse_args(argv)
    try:
        trace = parse_trace(json.loads(args.trace.read_text(encoding="utf-8")))
    except (OSError, UnicodeError, ValueError) as error:
        print(f"Unable to import trace: {error}", file=sys.stderr)
        return 2
    print(json.dumps(summarize(trace), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
