# Lesson 09: Structured Logging, Audit Trails & Unit Testing

---

## Glossary: Key Terms Used in This Lesson (With Explanations & Examples)

| Term | Plain-English Explanation | Concrete Example |
| :--- | :--- | :--- |
| **`import logging`** | Loads Python's built-in logging system for recording timestamped, severity-filtered events. | `logger = logging.getLogger("agent_audit")` |
| **Log Level** | Severity tag controlling which messages appear: `DEBUG` (10) < `INFO` (20) < `WARNING` (30) < `ERROR` (40) < `CRITICAL` (50). | `level=logging.INFO` shows `INFO`+ and hides `DEBUG` |
| **`logging.basicConfig(...)`** | One-time setup specifying the minimum log level and output format template. | `logging.basicConfig(level=logging.INFO, format="...")` |
| **Format Specifier (`%(asctime)s`)** | Legacy `%`-style placeholders inside `logging` format strings: timestamp, level name, and message (`s` = string). | `format="%(asctime)s \| %(levelname)s \| %(message)s"` |
| **`stderr` vs. `stdout`** | `print()` writes to **standard output (`stdout`)**; `logging` writes to **standard error (`stderr`)**, so buffered lines may appear grouped slightly differently. | Terminal shows both, or you can redirect them separately |
| **Structured Logging** | Writing logs as machine-readable JSON objects (`{"step": 1, "tool": "read_log", ...}`) instead of free-form English sentences. | `json.dumps({"step": 1, "status": "ok"})` |
| **`type(exc).__name__`** | Extracts the exact exception class name (e.g. `"ConnectionError"`) so error logs show *what kind* of error happened plus its message. | `f"{type(exc).__name__}: {exc}"` -> `"ConnectionError: DB closed"` |
| **Frequency Counter Pattern** | Counting occurrences in a dictionary using `.get(key, 0) + 1` so unseen keys start cleanly at `0`. | `counts[s] = counts.get(s, 0) + 1` |
| **`list[str]` / `dict[str, int]`** | Type hints for a list of strings and a dictionary mapping string keys to integer counts. | `def summarize(lines: list[str]) -> dict[str, int]:` |
| **Unit Test (`unittest`)** | Automated code that calls one function/module with known inputs and asserts exact expected outputs. | `self.assertEqual(add(2, 3), 5)` |
| **`unittest.TestCase` & `setUp`** | Base class for test suites; every `test_*` method runs automatically, and `setUp()` runs before *each* test to create fresh state. | `class TestAgent(unittest.TestCase): def test_x(self): ...` |
| **`assertRaises`** | A `unittest` check verifying that bad input properly raises an expected exception (and fails if it doesn't!). | `with self.assertRaises(ValueError): parse(-1)` |
| **Test Double (Fake / Stub)** | A lightweight replacement function passed into your code during tests to simulate success, failure, or LLM replies without real APIs. | `def fake_failing_tool(): raise ConnectionError(...)` |
| **Deterministic Testing** | Tests that pass or fail 100% consistently every time (no random network flakiness or paid LLM calls). | Injecting `fake_healthy_tool` instead of live DB |

---

## Part 1: Core Python — `logging`, `type(exc).__name__`, Counters & `unittest`

### 1.1 `logging` vs. `print()` (And Decoding `basicConfig`)
`print()` is handy for quick experiments, **but** once an agent runs in production you need three things `print()` cannot give you out of the box:
1. Automatic **timestamps** (`2026-12-04 22:21:05,123`) so you know *when* an event occurred.
2. **Severity levels** (`DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`) so you can silence noisy debug chatter in production without deleting code.
3. **Named loggers** (`logging.getLogger("agent_audit")`) so you know *which* subsystem emitted each message.

Let's unpack every piece of `logging.basicConfig(...)`:
```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger("agent_audit")
```
- **`level=logging.INFO`**: sets the minimum threshold to `INFO`. Python will display `INFO`, `WARNING`, `ERROR`, and `CRITICAL`, while ignoring `DEBUG`. *(Important: if you forget `basicConfig`, Python's default threshold is `WARNING`, so `logger.info(...)` prints nothing!)*
- **`%(asctime)s`**: inserts the formatted date and time (`s` stands for "string").
- **`%(levelname)s`**: inserts the severity name (`"INFO"`, `"WARNING"`, etc.).
- **`%(message)s`**: inserts the text you pass to `logger.info(...)` or `logger.warning(...)`.
- **`stderr` vs. `stdout`:** `print()` writes to **standard output (`stdout`)**, whereas `logging` writes to **standard error (`stderr`)** by default. When running in a terminal, OS buffering can group `stderr` lines together before or after `stdout` lines—that is completely normal!

### 1.2 Formatting Rich Exception Strings (`type(exc).__name__`)
When catching an exception inside an agent step, compare these two approaches:
```python
except Exception as exc:
    err_msg = f"{type(exc).__name__}: {exc}"
```
Why include `type(exc).__name__` instead of `str(exc)` alone?
Suppose a database tool runs `raise ConnectionError("DB socket closed")`:
- `str(exc)` alone gives `"DB socket closed"`—you lose *what category* of failure happened (`TimeoutError`? `ValueError`? `ConnectionError`?).
- `type(exc)` returns the class `<class 'ConnectionError'>`, and `.__name__` extracts the clean string `"ConnectionError"`, producing `"ConnectionError: DB socket closed"`.

### 1.3 Dictionary Frequency Counter (`counts.get(status, 0) + 1`)
When summarizing log records, you often want to count how many times each status appeared without crashing on the first occurrence (`KeyError`). Trace `counts[status] = counts.get(status, 0) + 1` across 3 lines (`"ok"`, `"error"`, `"ok"`):
1. Line 1 (`"ok"`): `counts` is `{}`. `counts.get("ok", 0)` returns fallback `0` -> `0 + 1 = 1` -> `{"ok": 1}`.
2. Line 2 (`"error"`): `counts.get("error", 0)` returns `0` -> `0 + 1 = 1` -> `{"ok": 1, "error": 1}`.
3. Line 3 (`"ok"`): `counts.get("ok", 0)` returns `1` -> `1 + 1 = 2` -> `{"ok": 2, "error": 1}`.

### 1.4 Automated Testing with `unittest` & Dependency Injection
Every module project in this course is verified with Python's built-in `unittest` framework:
```python
import unittest

class TestStatus(unittest.TestCase):
    def setUp(self) -> None:
        # Runs automatically BEFORE each test_ method to give fresh state!
        self.default_status = "ok"

    def test_format(self) -> None:   # MUST start with `test_`!
        self.assertEqual(self.default_status, "ok")
        self.assertIn("o", self.default_status)

    def test_invalid_raises(self) -> None:
        with self.assertRaises(ValueError):
            int("not-a-number")
```
Notice also how `run_agent_step(step, tool_name, tool_fn)` accepts **`tool_fn`** as a parameter! Passing a function in as an argument is called **dependency injection**:
- In production, you pass the real database or API function.
- In unit tests, you pass a lightweight **test double** (`fake_healthy_tool` or `fake_failing_tool`)—making tests instant, free, offline, and 100% deterministic.

---

## Part 2: Agentic AI Concepts Explained Simply (With Examples & Output)

### 2.1 Why Agents Need Structured JSON Logs & Deterministic Tests
If an agent logs plain English like `"Step 1: called check_health and got 200 OK"`, a monitoring script has to write fragile regex to parse it.
When it logs **structured JSON** like `{"step": 1, "tool": "check_health", "status": "ok", "detail": "200 OK"}`, observability tools (OpenTelemetry, Datadog, Langfuse, Splunk) can immediately filter `status == "error"`, count failures per tool, and audit every step.

And because real LLMs and networks are slow and unpredictable, production teams test their agent runtime **deterministically** by injecting fake tool functions and asserting exact structured outputs.

### 2.2 Example 1: Structured JSON Step Runner with Fake Tools
Watch how `run_agent_step` handles both a healthy fake tool and a failing fake tool without crashing:

```python
import json
from typing import Callable

def run_agent_step(step: int, tool_name: str, tool_fn: Callable[[], str]) -> str:
    try:
        result = tool_fn()
        print("LOG:", json.dumps({"step": step, "tool": tool_name, "status": "ok", "detail": result}))
        return result
    except Exception as exc:
        err_msg = f"{type(exc).__name__}: {exc}"
        print("LOG:", json.dumps({"step": step, "tool": tool_name, "status": "error", "detail": err_msg}))
        return f"OBSERVATION_ERROR: {err_msg}"

def fake_healthy_tool() -> str:
    return "200 OK"

def fake_failing_tool() -> str:
    raise ConnectionError("DB socket closed")

print("Obs 1 ->", run_agent_step(1, "check_health", fake_healthy_tool))
print("Obs 2 ->", run_agent_step(2, "query_db", fake_failing_tool))
```
**Output:**
```text
LOG: {"step": 1, "tool": "check_health", "status": "ok", "detail": "200 OK"}
Obs 1 -> 200 OK
LOG: {"step": 2, "tool": "query_db", "status": "error", "detail": "ConnectionError: DB socket closed"}
Obs 2 -> OBSERVATION_ERROR: ConnectionError: DB socket closed
```

### 2.3 Example 2: Aggregating Structured JSONL Logs into Health Metrics
Once agent steps are logged as JSON lines, summarizing error rates takes just a few lines of Python:

```python
import json

json_lines = [
    '{"step": 1, "tool": "read_log", "status": "ok", "duration_ms": 12}',
    '{"step": 2, "tool": "fetch_api", "status": "error", "duration_ms": 250}',
    '{"step": 3, "tool": "fetch_api", "status": "ok", "duration_ms": 45}',
]

counts: dict[str, int] = {}
for line in json_lines:
    status = str(json.loads(line)["status"])
    counts[status] = counts.get(status, 0) + 1

print("Status summary:", counts)
```
**Output:**
```text
Status summary: {'ok': 2, 'error': 1}
```

---

## Practice: Run the Example & Exercise

All step-by-step code explanations, syntax notes, and worked examples are documented directly inside the Python files:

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
