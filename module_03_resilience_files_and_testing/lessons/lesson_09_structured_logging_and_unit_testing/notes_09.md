# Lesson 09: Structured Logging, Audit Trails & Unit Testing

---

## Glossary: Key Terms Used in This Lesson (With Explanations & Examples)

| Term | Plain-English Explanation | Concrete Example |
| :--- | :--- | :--- |
| **`import logging`** | Loads Python's built-in logging system for recording timestamped, severity-filtered events. | `logger = logging.getLogger("agent_audit")` |
| **Log Level** | Severity tag controlling which messages appear: `DEBUG` (10) < `INFO` (20) < `WARNING` (30) < `ERROR` (40) < `CRITICAL` (50). | `level=logging.INFO` shows `INFO`+ and hides `DEBUG` |
| **`logging.basicConfig(...)`** | One-time setup specifying the minimum log level and output format template. | `logging.basicConfig(level=logging.INFO, format="...")` |
| **Format Specifier (`%(asctime)s`)** | Legacy `%`-style placeholders inside `logging` format strings: timestamp, level name, logger name, and message (`s` = string). | `format="%(asctime)s \| %(levelname)s \| %(message)s"` |
| **`stderr` vs. `stdout`** | `print()` writes to **standard output (`stdout`)**; `logging` writes to **standard error (`stderr`)**, so buffered lines may appear grouped slightly differently. | Terminal shows both, or you can redirect them separately |
| **Structured Logging** | Writing logs as machine-readable JSON objects (`{"step": 1, "tool": "read_log", ...}`) instead of free-form English sentences. | `json.dumps({"step": 1, "status": "ok"})` |
| **`type(exc).__name__`** | Extracts the exact exception class name (e.g. `"ConnectionError"`) so error logs show *what kind* of error happened plus its message. | `f"{type(exc).__name__}: {exc}"` -> `"ConnectionError: DB closed"` |
| **Frequency Counter Pattern** | Counting occurrences in a dictionary using `.get(key, 0) + 1` so unseen keys start cleanly at `0`. | `counts[s] = counts.get(s, 0) + 1` |
| **Unit Test (`unittest`)** | Automated code that calls one function/module with known inputs and asserts exact expected outputs. | `self.assertEqual(add(2, 3), 5)` |
| **`unittest.TestCase`** | Base class for test suites; every method whose name starts with `test_` is discovered and run automatically. | `class TestAgent(unittest.TestCase): def test_x(self): ...` |
| **`assertRaises`** | A `unittest` check verifying that bad input properly raises an expected exception (and fails if it doesn't!). | `with self.assertRaises(ValueError): parse(-1)` |
| **Test Double (Fake / Stub)** | A lightweight replacement function passed into your code during tests to simulate success, failure, or LLM replies without real APIs. | `def fake_failing_tool(): raise ConnectionError(...)` |
| **Deterministic Testing** | Tests that pass or fail 100% consistently every time (no random network flakiness or paid LLM calls). | Injecting `fake_healthy_tool` instead of live DB |

---

## Part 1: Core Python — Every Concept & Syntax Used in Lesson 09

### 1.1 `logging` vs. `print()` (And Decoding `basicConfig`)
`print()` is fine for quick scripts, **but** once an agent runs in production:
- You need exact **timestamps** (`2026-12-04 22:21:05,123`),
- You need **severity levels** so you can turn off noisy `DEBUG` chatter without deleting code,
- You need **named loggers** (`logging.getLogger("agent_audit")`) to know *which* subsystem emitted each log!

Let's decode every argument in `example_09.py` lines 12–13:
```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger("agent_audit")
```
- `level=logging.INFO`: show `INFO`, `WARNING`, `ERROR`, `CRITICAL`; ignore `DEBUG`.
- `%(asctime)s`: inserts the formatted timestamp (`s` means format as string).
- `%(levelname)s`: inserts `"INFO"`, `"WARNING"`, etc.
- `%(message)s`: inserts the message passed to `logger.info(...)` or `logger.warning(...)`.
- **Note on output ordering:** `logging` writes to **`stderr`** (standard error stream) by default, whereas `print()` writes to **`stdout`** (standard output stream). When running in a terminal, OS buffering can group `stderr` lines together before/after `stdout` lines—that's totally normal!

### 1.2 Formatting Rich Exception Strings (`type(exc).__name__`)
Look at line 34 of `example_09.py`:
```python
except Exception as exc:
    err_msg = f"{type(exc).__name__}: {exc}"
```
Why not just `str(exc)`?
If `fake_failing_tool()` runs `raise ConnectionError("DB socket closed")`:
- `{exc}` alone prints only `"DB socket closed"` (you don't know whether it was a `TimeoutError`, `ValueError`, or `ConnectionError`!).
- `type(exc).__name__` reads `"ConnectionError"`, so `err_msg` becomes `"ConnectionError: DB socket closed"`!

### 1.3 Dictionary Frequency Counter (`counts.get(status, 0) + 1`)
When summarizing logs, trace how `counts[status] = counts.get(status, 0) + 1` works across 3 log lines (`"ok"`, `"error"`, `"ok"`):
1. Line 1 (`status = "ok"`): `counts` is `{}`. `counts.get("ok", 0)` returns fallback `0` -> `0 + 1 = 1` -> `counts = {"ok": 1}`.
2. Line 2 (`status = "error"`): `counts.get("error", 0)` returns `0` -> `0 + 1 = 1` -> `counts = {"ok": 1, "error": 1}`.
3. Line 3 (`status = "ok"`): `counts.get("ok", 0)` returns `1` -> `1 + 1 = 2` -> `counts = {"ok": 2, "error": 1}`.

### 1.4 Automated Testing with `unittest` & Dependency Injection
Look at how every module project in this course is tested (`test_*.py`):
```python
import unittest

class TestStatus(unittest.TestCase):
    def setUp(self) -> None:
        # Runs automatically BEFORE each test_ method to give fresh state!
        self.default_status = "ok"

    def test_format(self) -> None:   # MUST start with `test_`!
        self.assertEqual(self.default_status, "ok")
        self.assertIn("o", self.default_status)

if __name__ == "__main__":
    unittest.main()
```
And notice how `run_agent_step(step, tool_name, tool_fn)` accepts **`tool_fn`** as a parameter! That is **dependency injection**:
- In production, pass the real database/API function.
- In unit tests, pass `fake_healthy_tool` or `fake_failing_tool`—instant, free, and 100% reproducible!

---

## Part 2: Agentic AI Concepts Explained Simply

### 2.1 Why Agents Need Structured JSON Logs
If an agent logs `"Step 1: called check_health and got 200 OK"`, an alerting script has to write brittle regex to parse it.
If it logs **`{"step": 1, "tool": "check_health", "status": "ok", "detail": "200 OK"}`**, monitoring systems (OpenTelemetry, Datadog, Langfuse, Splunk) can immediately filter `status == "error"`, graph latency per `tool`, and audit every action!

### 2.2 Testing Non-Deterministic Systems Deterministically
Real LLMs and external networks are slow and unpredictable. To test your Python agent runtime reliably in CI:
- **Mock/Fake the LLM & external tools** (Lessons 09, 11) to test retry logic, sandboxing, RBAC, and error formatting deterministically.
- **Keep `try/except` inside `run_agent_step`** so even when a tool raises `ConnectionError`, the step logs `"status": "error"` and returns `"OBSERVATION_ERROR: ConnectionError: ..."` instead of crashing the agent!

---

## Part 3: Line-by-Line Walkthrough of `example_09.py`

Open [example_09.py](example_09.py) and trace every function:

1. **`log_agent_event(step, tool, status, detail)` (Lines 16–24):**
   - Packs all 4 fields into `payload` dict and encodes with `json.dumps(payload)`.
   - Logs at `WARNING` level if `status == "error"`, otherwise `INFO` level, and returns the encoded JSON string.
2. **`run_agent_step(step, tool_name, tool_fn)` (Lines 27–36):**
   - Calls `tool_fn()` inside `try:`.
   - On success: logs `"ok"` and returns `result`.
   - On exception: builds `err_msg = f"{type(exc).__name__}: {exc}"`, logs `"error"`, and returns `"OBSERVATION_ERROR: ConnectionError: DB socket closed"`.
3. **`main()` (Lines 39–65):**
   - **Part A:** Logs two plain messages (`INFO` and `WARNING`).
   - **Part B:** Defines `fake_healthy_tool` (returns `"200 OK"`) and `fake_failing_tool` (raises `ConnectionError`), runs `run_agent_step` on both, and asserts exact return strings!

---

## Part 4: Step-by-Step Guide for `exercise_09.py`

Open [exercise_09.py](exercise_09.py) and complete both functions:

### Task 1: `build_json_log_record(step: int, tool_name: str, status: str, duration_ms: int) -> str`
- Build a dictionary with the **4 exact keys** `"step"`, `"tool"`, `"status"`, `"duration_ms"` (note the key is `"tool"`, matching parameter `tool_name`!).
- Return `json.dumps(...)`.

### Task 2: `summarize_log_statuses(json_lines: list[str]) -> dict[str, int]`
- Start with `counts: dict[str, int] = {}`.
- For each `line` in `json_lines`:
  - `record = json.loads(line)`
  - `status = str(record["status"])`
  - `counts[status] = counts.get(status, 0) + 1`
- Return `counts`.

Run both files:
```bash
python module_03_resilience_files_and_testing/lessons/lesson_09_structured_logging_and_unit_testing/example_09.py
python module_03_resilience_files_and_testing/lessons/lesson_09_structured_logging_and_unit_testing/exercise_09.py
```

---

## Common Pitfalls

1. **Calling `logger.info(...)` without `logging.basicConfig(level=logging.INFO)`:** Python's default threshold is `WARNING`, so `INFO` messages vanish silently!
2. **Building JSON logs with f-strings (`f'{{"detail": "{msg}"}}'`):** Breaks when `msg` contains `"` or `\n`. Always serialize a dict with `json.dumps()`.
3. **Forgetting `test_` prefix on `unittest.TestCase` methods:** `unittest` silently skips any method not starting with `test_`.
4. **Using `counts[status] += 1` before initializing `status`:** Raises `KeyError` on the first occurrence; use `counts.get(status, 0) + 1`.

### Quick Check Questions
1. Why does `type(exc).__name__` improve error logs over logging `str(exc)` alone? *(Answer: It preserves the exception type name like `ConnectionError`, not just the message.)*
2. Why might `logging` output and `print()` output appear grouped separately in a terminal? *(Answer: `logging` defaults to `stderr`, while `print()` writes to `stdout`.)*
3. What happens if you call `logger.info("hi")` without configuring `level=logging.INFO`? *(Answer: Nothing prints because Python's default log level is `WARNING`.)*
4. How does `counts.get(status, 0) + 1` avoid `KeyError`? *(Answer: Returns `0` the first time `status` is seen.)*
5. Why do unit tests inject fake tool functions instead of calling real databases? *(Answer: Makes tests fast, free, offline, and 100% deterministic.)*
