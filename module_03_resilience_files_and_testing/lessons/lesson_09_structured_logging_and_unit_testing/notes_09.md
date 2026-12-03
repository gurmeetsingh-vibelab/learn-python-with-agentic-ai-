# Lesson 09: Structured Logging, Audit Trails & Unit Testing

---

## Part 1: Core Python — `logging`, Frequency Counting & `unittest`

### 1.1 `logging` vs. `print()`
`print()` is great for quick scripts, but in real software you need:
- **Timestamps** (when did the tool fail?),
- **Severity Levels** (`DEBUG` < `INFO` < `WARNING` < `ERROR` < `CRITICAL`),
- **Configurable outputs** (write `INFO` to console and `ERROR` to a file, or silence `DEBUG` in production with one line).

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("ops_agent")

logger.debug("Hidden unless level=logging.DEBUG")
logger.info("Step 1 completed")
logger.warning("Token usage at 85%")
logger.error("Tool execution failed")
```

### 1.2 Frequency Counting with Dictionaries
Aggregating log counts by status is a classic Python pattern using `.get(key, 0)`:
```python
counts: dict[str, int] = {}
for status in ["ok", "error", "ok"]:
    counts[status] = counts.get(status, 0) + 1
# {'ok': 2, 'error': 1}
```

### 1.3 Automated Testing with `unittest`
Manual testing (*"run script, look at output, hope nothing broke"*) stops working once a project passes 200 lines. Python's built-in **`unittest`** runs repeatable checks automatically:

```python
import unittest

def format_status(ok: bool) -> str:
    return "OK" if ok else "ERROR"

class TestStatus(unittest.TestCase):
    def test_ok_and_error(self) -> None:
        self.assertEqual(format_status(True), "OK")
        self.assertEqual(format_status(False), "ERROR")
```
Key `unittest.TestCase` assertions:
- `assertEqual(a, b)` / `assertNotEqual(a, b)`
- `assertTrue(cond)` / `assertFalse(cond)`
- `assertIn(sub, container)`
- `with self.assertRaises(ValueError): ...` (verifies an invalid input properly raises an error!)

### 1.4 Test Doubles (Fakes & Stubs)
To test code that normally talks to a database or flaky network API, pass a **fake function** (dependency injection) that returns deterministic test data or simulates an exact failure!

---

## Part 2: Why This Matters in Agentic AI

When an agent runs 10 steps across multiple tools, plain text logs like `"Checked DB"` are impossible to monitor or audit automatically.
Enterprise Agentic AI relies on:
1. **Structured JSON Audit Trails:** Every step logs machine-readable JSON (`{"step": 1, "tool": "read_log", "status": "ok", "duration_ms": 14}`) so Datadog, Splunk, or OpenTelemetry dashboards can query failure rates and latencies.
2. **Offline Deterministic Agent Tests:** You cannot hit real OpenAI/Gemini APIs or live production databases in CI on every commit! Injecting fake tools & scripted model outputs lets you verify retry recovery, path sandboxing, and loop bounds in milliseconds for \$0.00.

---

## Part 3: Walkthrough of `example_09.py`

In [example_09.py](example_09.py):
1. **Part A (`Simple Logging Basics`):** Configures `logging.basicConfig(...)` and logs `INFO` and `WARNING` messages.
2. **Part B (`JSON Audit Logs & Fake Tool Testing`):**
   - `log_agent_event(step, tool, status, detail)` builds a dict, serializes it via `json.dumps(payload)`, and logs `logger.info` for `"ok"` or `logger.warning` for `"error"`.
   - `run_agent_step(step, tool_name, tool_fn)` runs `tool_fn()` inside `try/except`, logs the outcome, and returns `"OBSERVATION_ERROR: ConnectionError: ..."` on failure.
   - Injects `fake_healthy_tool` and `fake_failing_tool` and verifies exact outputs with `assert`.

---

## Part 4: Guide for `exercise_09.py`

In [exercise_09.py](exercise_09.py), implement two functions:

1. **`build_json_log_record(step, tool_name, status, duration_ms)`**
   - Build `{"step": step, "tool": tool_name, "status": status, "duration_ms": duration_ms}` and return `json.dumps(...)`.

2. **`summarize_log_statuses(json_lines)`**
   - Loop through each JSON string `line` in `json_lines`.
   - Parse `record = json.loads(line)` and increment `counts[status] = counts.get(status, 0) + 1`.
   - Return `counts`.

Run both files:
```bash
python module_03_resilience_files_and_testing/lessons/lesson_09_structured_logging_and_unit_testing/example_09.py
python module_03_resilience_files_and_testing/lessons/lesson_09_structured_logging_and_unit_testing/exercise_09.py
```

---

## Common Pitfalls

1. **Calling `logging.info()` without `basicConfig()`:** By default Python only shows `WARNING` and above, so `INFO` messages silently disappear unless configured.
2. **Testing agents against live external APIs in unit tests:** Slow, non-deterministic, and breaks offline. Always inject fake/stub dependencies in unit tests.
3. **Using f-strings to build JSON logs (`f'{{"detail": "{msg}"}}'`):** Breaks if `msg` contains quotes or newlines! Always build a Python `dict` and pass it to `json.dumps()`.

### Quick Check Questions
1. Why is `json.dumps(payload)` safer than building JSON log strings with an f-string? *(Answer: `json.dumps` properly escapes quotes, newlines, and special characters.)*
2. Why shouldn't unit tests call live external LLM or database APIs? *(Answer: Live calls are slow, costly, and flaky; fake/stub tools make tests fast and deterministic.)*
3. How do you verify in `unittest` that a function raises `ValueError`? *(Answer: `with self.assertRaises(ValueError): ...`.)*
