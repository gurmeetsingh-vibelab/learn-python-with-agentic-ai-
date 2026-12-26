# Lesson 39: Structured Logging

**Lesson Goal:** Replace ad-hoc `print()` debugging with Python's `logging` module, configure severity levels and handlers, and emit searchable JSON Lines (`.jsonl`) audit trails for every agent step.  
**Estimated Time:** 25–30 minutes  
**Prerequisites:** Modules 01–07 (`json.dumps`, `pathlib.Path`, `tempfile`, dicts, functions, Lesson 38 debugging)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| `logging` | Python's built-in library for structured, configurable logs. | A flight-data recorder instead of sticky notes. | `import logging` |
| **Log level** | Numeric severity threshold controlling which messages appear. | Spam/priority filter on your inbox. | `logger.setLevel(logging.INFO)` |
| `DEBUG` (10) | Verbose step-by-step developer diagnostics. | Slow-motion replay used only while debugging. | `logger.debug("prompt len=42")` |
| `INFO` (20) | Normal milestone events confirming things work. | "Package scanned at warehouse." | `logger.info("Agent started")` |
| `WARNING` (30) | Unexpected but recoverable problem (e.g. retrying). | Yellow dashboard light — keep driving, check soon. | `logger.warning("Retrying 429")` |
| `ERROR` (40) | A specific operation or tool call failed. | Red alert for one broken conveyor belt. | `logger.error("Tool failed")` |
| `CRITICAL` (50) | Severe failure threatening the entire process. | Fire alarm — stop and page on-call immediately. | `logger.critical("DB unreachable")` |
| `getLogger(name)` | Returns a named logger so messages show which module spoke. | Stamping each memo with the department name. | `logging.getLogger("agent.demo")` |
| `StreamHandler` | Sends formatted logs to the console (`stdout`/`stderr`). | Reading alerts aloud on a desk monitor. | `logging.StreamHandler(sys.stdout)` |
| `FileHandler` | Appends formatted logs to a file on disk. | Writing entries permanently into a ledger book. | `logging.FileHandler(log_path)` |
| **Formatter** | Turns a `LogRecord` into final text or JSON. | A template that stamps date, level, and message. | `class JsonLogFormatter(logging.Formatter):` |
| `logger.propagate` | If `True`, forwards logs to parent loggers (can cause duplicates). | Forwarding every email to the company-wide alias. | `logger.propagate = False` |
| `extra={...}` | Attaches custom structured fields (`step`, `tool`, `duration_ms`). | Adding columns to a spreadsheet row. | `extra={"event": "tool_call"}` |

---

## Part 1: Core Python — Step by Step

### 1.1 Why `logging` Beats `print()` in Production

- **Severity filtering:** Keep `DEBUG` noise off in production and turn it on only when investigating.
- **Multiple destinations:** Send the same event to both console (`StreamHandler`) and disk (`FileHandler`).
- **Timestamps & origin:** Automatically tracks *when* and *which logger* emitted each line.
- **Machine-readable JSON:** Downstream dashboards and `jq` / Python scripts can query fields cleanly instead of fragile regexes over free text.

### 1.2 Built-in Severity Hierarchy

```text
DEBUG (10) < INFO (20) < WARNING (30) < ERROR (40) < CRITICAL (50)
```

Setting `logger.setLevel(logging.INFO)` drops `DEBUG` silently while allowing `INFO`, `WARNING`, `ERROR`, and `CRITICAL`.

### 1.3 Minimal `JsonLogFormatter` Class Preview

> **Zero-Forward-Reference Note:** Full classes and inheritance are taught in Module 09. Here you only need two lines of syntax: `class JsonLogFormatter(logging.Formatter):` creates a custom formatter based on Python's built-in one, and `def format(self, record):` receives one log event (`record`) and returns a JSON string.

```python
class JsonLogFormatter(logging.Formatter):
    def format(self, record):
        payload = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "event": getattr(record, "event", "log"),
            "message": record.getMessage(),
        }
        return json.dumps(payload)
```

Using `json.dumps()` guarantees every record is a valid single-line JSON object (JSON Lines / `.jsonl`), ready to append and query later.

### 1.4 Clean Handler Setup & Teardown

```python
logger = logging.getLogger("agent.demo")
logger.setLevel(logging.INFO)
logger.handlers.clear()       # Avoid duplicate lines if called twice
logger.propagate = False      # Do not echo up to Python's root logger
```

When writing logs inside `tempfile.TemporaryDirectory()`, always close and remove handlers before exiting the `with` block so file handles are flushed and released cleanly.

---

## Part 2: Agentic AI Connection

When an AI agent makes 12 tool calls across 3 retries, plain text logs quickly become unreadable. Structured JSON logs turn every run into a **searchable trace**:

- Filter all tool invocations: `[r for r in records if r["event"] == "tool_call"]`
- Spot slow tools: `[r for r in records if r.get("duration_ms", 0) > 200]`
- Audit every error in CI or production: `[r for r in records if r["level"] == "ERROR"]`

Here is a real JSON line emitted by `example_39.py`:

```json
{"timestamp": "2026-12-26T05:19:33.264481+00:00", "level": "INFO", "logger": "agent.demo", "event": "tool_call", "message": "Tool call succeeded", "step": 1, "tool": "read_log", "status": "ok", "duration_ms": 14}
```

Every dashboard, incident reviewer, and automated eval script can parse that line reliably with `json.loads()`.

---

## Part 3: Line-by-Line Walkthrough of `example_39.py`

1. **`JsonLogFormatter`:** Builds a `payload` dict with `timestamp` (UTC ISO-8601), `level`, `logger`, `event`, and `message`. Then checks optional keys `("step", "tool", "status", "duration_ms")` using `hasattr()`/`getattr()` and serializes with `json.dumps()`.
2. **`build_agent_logger(log_path, level=logging.INFO)`:** Fetches named logger `"agent.demo"`, clears old handlers, disables propagation, and attaches **two** handlers sharing the same `JsonLogFormatter`: a `StreamHandler(sys.stdout)` and a UTF-8 `FileHandler(log_path)`.
3. **`run_demo()` inside `tempfile.TemporaryDirectory()`:** Creates `agent_trace.jsonl` inside a temporary folder so nothing clutters the repository.
4. **Simulated agent run:** Logs one `DEBUG` event (filtered out!), two `INFO` events (`agent_start`, `tool_call`), one `WARNING` (`retry`), and one `ERROR` (`tool_call`).
5. **Clean teardown:** Closes and removes every handler before reading back `agent_trace.jsonl`.
6. **JSONL audit query:** Reads lines with `.read_text()`, parses each via `[json.loads(line) for line in raw_lines]`, and prints summary counts for total records, `DEBUG`, `tool_call`, and `ERROR`.

### Exact Output of `example_39.py`

*(Timestamps reflect the run clock.)*

```text
=== 1. Live JSON Log Stream (DEBUG filtered out at INFO level) ===
{"timestamp": "2026-12-26T05:19:33.264249+00:00", "level": "INFO", "logger": "agent.demo", "event": "agent_start", "message": "Agent started", "step": 0}
{"timestamp": "2026-12-26T05:19:33.264481+00:00", "level": "INFO", "logger": "agent.demo", "event": "tool_call", "message": "Tool call succeeded", "step": 1, "tool": "read_log", "status": "ok", "duration_ms": 14}
{"timestamp": "2026-12-26T05:19:33.264605+00:00", "level": "WARNING", "logger": "agent.demo", "event": "retry", "message": "Transient timeout, retrying", "step": 2, "tool": "fetch_status", "status": "retry"}
{"timestamp": "2026-12-26T05:19:33.264716+00:00", "level": "ERROR", "logger": "agent.demo", "event": "tool_call", "message": "Tool call failed after retries", "step": 2, "tool": "fetch_status", "status": "error", "duration_ms": 420}

=== 2. Querying the Saved JSONL Audit File ===
Total JSON records written : 4
DEBUG records written      : 0
tool_call events           : 2 -> ['read_log', 'fetch_status']
ERROR events               : 1 -> Tool call failed after retries
```

---

## Part 4: Common Errors & Fixes (Verbatim Python 3.12 Output)

### 1. Reserved key inside `extra={...}` -> `KeyError`
```text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/logging/__init__.py", line 1551, in warning
    self._log(WARNING, msg, args, **kwargs)
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/logging/__init__.py", line 1682, in _log
    record = self.makeRecord(self.name, level, fn, lno, msg, args,
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/logging/__init__.py", line 1656, in makeRecord
    raise KeyError("Attempt to overwrite %r in LogRecord" % key)
KeyError: "Attempt to overwrite 'message' in LogRecord"
```
**Fix:** Never use reserved `LogRecord` names (`message`, `name`, `levelname`, `asctime`, `module`) in `extra`. Use custom names like `"event"`, `"step"`, `"tool"`, or `"detail"`.

### 2. Non-JSON-serializable value (like `Path`) -> `TypeError`
```text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/json/__init__.py", line 231, in dumps
    return _default_encoder.encode(obj)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/json/encoder.py", line 200, in encode
    chunks = self.iterencode(o, _one_shot=True)
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/json/encoder.py", line 258, in iterencode
    return _iterencode(o, 0)
           ^^^^^^^^^^^^^^^^^
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/json/encoder.py", line 180, in default
    raise TypeError(f'Object of type {o.__class__.__name__} '
TypeError: Object of type PosixPath is not JSON serializable
```
**Fix:** Convert `Path` objects with `str(path)` before passing them to `json.dumps()` or `extra`.

### 3. Invalid level name -> `ValueError`
```text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/logging/__init__.py", line 1514, in setLevel
    self.level = _checkLevel(level)
                 ^^^^^^^^^^^^^^^^^^
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/logging/__init__.py", line 213, in _checkLevel
    raise ValueError("Unknown level: %r" % level)
ValueError: Unknown level: 'LOUD'
```
**Fix:** Use standard constants (`logging.DEBUG`, `logging.INFO`, `logging.WARNING`, `logging.ERROR`, `logging.CRITICAL`).

### 4. Parent directory does not exist -> `FileNotFoundError`
```text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/logging/__init__.py", line 1231, in __init__
    StreamHandler.__init__(self, self._open())
                                 ^^^^^^^^^^^^
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/logging/__init__.py", line 1263, in _open
    return open_func(self.baseFilename, self.mode,
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
FileNotFoundError: [Errno 2] No such file or directory: '/nonexistent_dir_xyz/agent.log'
```
**Fix:** Call `Path(log_path).parent.mkdir(parents=True, exist_ok=True)` before creating `logging.FileHandler(log_path)`.

---

## Part 5: Quick Check Quiz

1. Put these 5 levels in order from lowest to highest severity: `ERROR`, `INFO`, `CRITICAL`, `DEBUG`, `WARNING`.
2. If a logger's level is `logging.WARNING`, which of `DEBUG`, `INFO`, `WARNING`, `ERROR` get recorded?
3. Why do we set `logger.handlers.clear()` and `logger.propagate = False` in setup functions?
4. What is the advantage of emitting one JSON object per line (`.jsonl`) instead of a single giant JSON list `[...]`?
5. Why does `extra={"message": "ok"}` crash in Python's `logging` module?

<details>
<summary><b>Click to reveal answers</b></summary>

1. `DEBUG` (10) < `INFO` (20) < `WARNING` (30) < `ERROR` (40) < `CRITICAL` (50).
2. Only `WARNING` and `ERROR` (`DEBUG` and `INFO` are dropped).
3. To prevent duplicate log lines when the setup function is called multiple times or when Python's root logger also has a handler.
4. You can append new records immediately without rewriting the whole file, and read/stream logs line-by-line even after a crash.
5. `message` is a reserved attribute already built into every `LogRecord`, so `logging` refuses to overwrite it.

</details>

### Mini Extension Challenge
Add `"session_id"` to `JsonLogFormatter` in `example_39.py` and compute the average `duration_ms` across all `tool_call` records loaded from `agent_trace.jsonl`.

---

## Run Commands

```bash
python3 module_08_debugging_logging_and_tests/lessons/lesson_39_structured_logging/example_39.py
python3 module_08_debugging_logging_and_tests/lessons/lesson_39_structured_logging/exercise_39.py
python3 module_08_debugging_logging_and_tests/lessons/lesson_39_structured_logging/solution_39.py
```
