# TraceLens

TraceLens is a local-first agent trace viewer in development. Its first slice imports a versioned JSON trace and summarizes events, errors, elapsed time and reported token usage without uploading data.

The summary also counts events by type, making it easier to see the mix of user, assistant, tool, and error events in a run.

![Illustration of the sample command and its JSON output](docs/sample-output.svg)

This illustration shows an excerpt of the included sample CLI output. The interactive timeline viewer is planned, not yet implemented.

```sh
python tracelens.py examples/sample.json
python -m unittest discover -s tests
```

Requires Python 3.11 or later and no third-party packages. The JSON format has `version: 1`, a `run_id`, and an `events` array. Every event requires a unique `id`, `type` and timezone-aware ISO 8601 `timestamp`; token counts are optional non-negative integers. Usage totals sum only events that report a value, so partially reported usage can undercount. If no event reports a value, it is `null`, not zero. Duration measures the span between the earliest and latest event timestamps, not necessarily total wall-clock runtime. Error counts include events whose type is exactly `error`.

Each token total also includes an accompanying `*_reported_events` count, so partial reporting is visible. The timeline interface, privacy controls, format adapters and AgentBench integration are planned in [the roadmap](tasks/plan.md).
