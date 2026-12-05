"""Lesson 09 Exercise: Build JSON Log Records & Aggregate Status Counts.

WHAT WE ARE BUILDING:
Two observability helpers for structured agent telemetry:
  1. `build_json_log_record(step, tool_name, status, duration_ms)` -> `str`:
     serializes a step event into a valid JSON string.
  2. `summarize_log_statuses(json_lines)` -> `dict[str, int]`:
     parses a list of JSON log lines and counts occurrences per `"status"`.

WHY IT MATTERS:
Structured JSON logs allow automated dashboards and health checks to measure tool
reliability (`ok` vs `error` counts) without fragile string parsing.

HOW IT WORKS:
1. Replace `raise NotImplementedError(...)` inside `build_json_log_record` and
   `summarize_log_statuses` with your implementation.
2. Run this file to verify against the built-in `assert` self-checks:
       python module_03_resilience_files_and_testing/lessons/lesson_09_structured_logging_and_unit_testing/exercise_09.py
"""

import json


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


def run_checks() -> None:
    """Self-test checks: do not modify these assertions."""
    line1 = build_json_log_record(1, "read_log", "ok", 12)
    line2 = build_json_log_record(2, "fetch_api", "error", 250)
    line3 = build_json_log_record(3, "fetch_api", "ok", 45)

    assert json.loads(line1) == {"step": 1, "tool": "read_log", "status": "ok", "duration_ms": 12}
    summary = summarize_log_statuses([line1, line2, line3])
    assert summary == {"ok": 2, "error": 1}
    print("All Lesson 09 checks passed!")


if __name__ == "__main__":
    run_checks()
