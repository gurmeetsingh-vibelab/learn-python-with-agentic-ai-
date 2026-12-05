"""Lesson 09 Exercise: Build JSON Log Records & Aggregate Status Counts.

THE BIG PICTURE:
This is Step 3 of 3 in building the Resilient Log Agent (`project_resilient_log_agent`):
  - Step 1 (Lesson 07): Sandboxed `pathlib` reads & append-only `.jsonl` audit writes.
  - Step 2 (Lesson 08): Exception handling & bounded retries for flaky log tools.
  - Step 3 (Lesson 09): Structured JSON telemetry & deterministic `unittest` checks.

THE PROBLEM WE ARE SOLVING:
Structured JSON logs allow automated dashboards and health checks to measure tool
reliability (`ok` vs `error` counts) without fragile string parsing. You will implement
`build_json_log_record()` to serialize events and `summarize_log_statuses()` to tally
status counts across a stream of JSON log lines.

HOW IT WORKS:
1. Replace `raise NotImplementedError(...)` inside `build_json_log_record` and
   `summarize_log_statuses` with your implementation.
2. Run this file to verify each check, see a live scenario demo, and try the playground:
       python module_03_resilience_files_and_testing/lessons/lesson_09_structured_logging_and_unit_testing/exercise_09.py
"""

import json
import sys


def build_json_log_record(step: int, tool_name: str, status: str, duration_ms: int) -> str:
    """Return a JSON string containing keys: 'step', 'tool', 'status', 'duration_ms'.

    Worked Example:
    - `build_json_log_record(1, "read_log", "ok", 12)`
      -> `'{"step": 1, "tool": "read_log", "status": "ok", "duration_ms": 12}'`

    Hint: Build a dictionary with those 4 exact keys (`"tool": tool_name`) and
    return `json.dumps(record)`.
    """
    # TODO: Implement build_json_log_record
    raise NotImplementedError("Implement build_json_log_record()")


def summarize_log_statuses(json_lines: list[str]) -> dict[str, int]:
    """Parse each JSON line and return a count of records per 'status'.

    Worked Example:
    - Input: `['{"status": "ok"}', '{"status": "error"}', '{"status": "ok"}']`
    - Output: `{"ok": 2, "error": 1}`

    Step-by-step hints:
    1. Start with `counts: dict[str, int] = {}`.
    2. Loop `for line in json_lines:`:
       - Parse `record = json.loads(line)`.
       - Read `status = str(record["status"])`.
       - Update safely: `counts[status] = counts.get(status, 0) + 1`
         (`.get(status, 0)` returns `0` the first time `status` is seen, avoiding `KeyError`!).
    3. `return counts`.
    """
    # TODO: Implement summarize_log_statuses
    raise NotImplementedError("Implement summarize_log_statuses()")


def _run_live_demo_and_playground() -> None:
    """Run a quick live scenario using the learner's functions, then optional playground."""
    sample_lines = [
        build_json_log_record(1, "read_log", "ok", 14),
        build_json_log_record(2, "fetch_metrics", "error", 320),
        build_json_log_record(3, "fetch_metrics", "ok", 42),
    ]
    print("\n=== LIVE SCENARIO DEMO ===")
    for line in sample_lines:
        print(" ", line)
    print("  Status summary ->", summarize_log_statuses(sample_lines))

    if (sys.stdin.isatty() and "--no-interactive" not in sys.argv) or "--interactive" in sys.argv:
        print("\n=== INTERACTIVE PLAYGROUND (Enter for default, 'q' to quit) ===")
        step = 4
        while True:
            try:
                raw = input("Enter status to append ('ok' or 'error') [ok]: ").strip().lower()
            except (EOFError, KeyboardInterrupt):
                print("\nExiting playground.")
                break
            if raw in {"q", "quit", "exit"}:
                break
            status = raw or "ok"
            sample_lines.append(build_json_log_record(step, "interactive_tool", status, 25))
            step += 1
            print("  Updated summary ->", summarize_log_statuses(sample_lines))


def run_checks() -> None:
    """Self-test checks with friendly [PASS]/[FAIL]/[TODO] output."""

    def check_build_json() -> None:
        line1 = build_json_log_record(1, "read_log", "ok", 12)
        assert json.loads(line1) == {"step": 1, "tool": "read_log", "status": "ok", "duration_ms": 12}

    def check_summarize_statuses() -> None:
        lines = [
            build_json_log_record(1, "read_log", "ok", 12),
            build_json_log_record(2, "fetch_api", "error", 250),
            build_json_log_record(3, "fetch_api", "ok", 45),
        ]
        assert summarize_log_statuses(lines) == {"ok": 2, "error": 1}

    checks = [
        ("Build structured JSON log record", check_build_json),
        ("Summarize status counts from JSON lines", check_summarize_statuses),
    ]

    passed = 0
    for name, fn in checks:
        try:
            fn()
            print(f"[PASS] {name}")
            passed += 1
        except NotImplementedError as exc:
            print(f"[TODO] {name}: {exc}")
            print("Hint: Complete the TODOs in build_json_log_record() and summarize_log_statuses(), then re-run.")
            sys.exit(1)
        except AssertionError as exc:
            print(f"[FAIL] {name}: assertion failed ({exc})")

    if passed != len(checks):
        sys.exit(1)

    print("All Lesson 09 checks passed!")
    _run_live_demo_and_playground()


if __name__ == "__main__":
    run_checks()
