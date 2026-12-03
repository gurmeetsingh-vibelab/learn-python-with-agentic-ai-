# Lesson 09: Structured Logging, Audit Trails & Unit Testing

---

## Part 1: Core Python — Structured Logging, Audit Trails & Unit Testing

### `logging` vs. `print()`
Many developers start with `print()`, which is great for quick scripts. In real applications, engineers use Python's built-in **`logging`** module because it adds **timestamps**, **severity levels** (`DEBUG`, `INFO`, `WARNING`, `ERROR`), and lets you filter or save logs to files without editing your code.

```python
import logging

logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")
logger = logging.getLogger("my_app")

logger.info("Application started")
logger.warning("Disk usage at 85%")
logger.error("Failed to connect to database")
```

### Automated Testing with `unittest`
Instead of manually running your script and squinting at output every time you change a line, **unit tests** verify your functions automatically:

```python
import unittest

def add(a: int, b: int) -> int:
    return a + b

class TestMath(unittest.TestCase):
    def test_add(self) -> None:
        self.assertEqual(add(2, 3), 5)
```

---

## Part 2: Why This Matters in Agentic AI

When an agent takes 8 steps across multiple tools, plain text `print()` logs become unreadable—especially when multiple agents run concurrently.
Production Agentic AI systems rely on two practices:
1. **Structured JSON Logging (Audit Trails):** Emit every tool call as a structured JSON record (`{"step": 1, "tool": "read_log", "status": "ok", "duration_ms": 14}`) so dashboards, alerts, and security auditors can query them.
2. **Deterministic Testing with Fake Tools:** You cannot hit live production databases or spend money on real LLM calls in every unit test! Instead, inject **fake/stub tool functions** into your agent loop and verify:
   - Did it pick the right tool?
   - Did it recover gracefully when a tool failed?
   - Did it respect `max_steps`?

---

## Part 3: Walkthrough of `example_09.py`

In [example_09.py](example_09.py):
1. **Part A (Simple Basics):** Configures a `logging.Logger` at `INFO` level and logs `info` and `warning` messages.
2. **Part B (JSON Audit Logger & Inline Unit Test):**
   - `log_agent_event(...)` serializes step telemetry into JSON and emits it via `logger.info(...)`.
   - `run_agent_step(...)` accepts any tool function (`tool_fn`) so we can test it with a deterministic fake tool (`fake_failing_tool`) and assert the exact fallback behavior!

---

## Part 4: Guide for `exercise_09.py`

Open [exercise_09.py](exercise_09.py) and implement two functions:
1. `build_json_log_record(step, tool_name, status, duration_ms)`:
   - Build a dictionary with keys `"step"`, `"tool"`, `"status"`, `"duration_ms"` and return `json.dumps(record)`.
2. `summarize_log_statuses(json_lines)`:
   - Parse each JSON line with `json.loads(line)` and count how many records have each `"status"` (e.g. `{"ok": 2, "error": 1}`).

Run `example_09.py` and `exercise_09.py`:
```bash
python module_03_resilience_files_and_testing/lessons/lesson_09_structured_logging_and_unit_testing/example_09.py
python module_03_resilience_files_and_testing/lessons/lesson_09_structured_logging_and_unit_testing/exercise_09.py
```

---

## Common Pitfalls

1. **Testing against live external APIs in unit tests:** Slow, flaky, and expensive. Always inject fake/mock tools in unit tests.
2. **Using `f"step={step}"` instead of JSON logs:** Unstructured strings are hard to filter later; JSON records parse cleanly anywhere.

### Quick Check Questions
1. Why is `logging` better than `print()` for production agents?
2. How do fake/stub tools let you test an AI agent reliably offline?
3. What fields belong in a useful agent tool-call audit log record?
