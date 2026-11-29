# TraceLens implementation plan

TraceLens is a local-first viewer for agent traces. A user imports a trace, inspects an ordered timeline, and finds errors and evidence without sending data to a hosted service. AgentBench CI can later export to the same documented format.

## Architecture

- Start with a versioned, documented JSON trace format and an offline CLI; build a browser viewer on the same parser.
- Keep imports read-only, reject malformed traces with useful errors, and never execute trace content.
- Treat timestamps, token usage and cost as optional facts; do not estimate missing costs silently.
- Store sample data with no real secrets. Explicit export and redaction controls precede hosted integrations.

## Phases and acceptance criteria

### Day 1 — Trace format and working CLI

Define and validate runs and events; import JSON; summarize events, errors, duration and reported usage. Supply a sample and tests. Verify with `python -m unittest discover -s tests` and the sample CLI.

### Day 2 — Timeline viewer

Build a local web interface with import, chronological timeline and event detail. Verify sample and malformed files, keyboard access, and that no network upload occurs. Depends on Day 1.

### Day 3 — Search and investigation

Add filters for event type, errors and text, plus parent-child relationships and source references. Verify nested, empty and overlapping traces and search consistency. Depends on Day 2.

### Day 4 — Usage, latency and comparisons

Add explicit token/cost summaries and compare two runs with missing-data handling. Verify totals with fixtures and distinguish reported values from unavailable values. Depends on Day 1.

### Day 5 — Import adapters and privacy

Add one documented real-world format adapter and a redacted export workflow. Verify representative fixtures, secrets in nested fields, and no implicit data transmission. Depends on Day 1.

### Day 6 — Quality and release

Add end-to-end tests, CI, install documentation, demo capture and contribution guide. Verify a clean install, import-to-timeline flow and accessibility. Depends on Days 2–5.

### Day 7 — AgentBench integration contract

Define a small versioned export contract and examples for future AgentBench runs; document compatibility and extension policy. Verify round-trip fixtures. Depends on Day 1 and Day 5.

## Risks

Trace content may contain sensitive information; keep processing local and avoid recording real user data. Trace formats differ substantially; explicitly document what each adapter supports. Missing usage is not zero. Browser rendering must treat trace text as untrusted content.
