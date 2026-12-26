# Module 08 Project — Tested & JSON-Logged File-Ops Agent Suite

A medium engineering project uniting **sandboxing, retry recovery, structured JSONL logging, dependency injection, and offline `unittest` mocking** into one clean, verifiable file-ops agent.

---

## Files

- [`log_ops_agent.py`](log_ops_agent.py) — The sandboxed, JSON-logged ReAct file-ops agent with:
  - Custom exceptions: `SandboxError`, `MalformedToolCallError`
  - `JsonLogFormatter` emitting structured JSON Lines (`timestamp`, `level`, `logger`, `event`, `message`, plus `step`, `tool`, `path`, `attempt`, `status`, `error`)
  - Safe tools: `read_log`, `count_errors`, `write_report`, plus loop termination action `finish`
  - Bounded `max_steps` ceiling and transient retry handling (`TimeoutError`, `ConnectionError`)
  - Offline demo in `run_demo()` using `tempfile.TemporaryDirectory()` (zero leftover files)
- [`test_log_ops_agent.py`](test_log_ops_agent.py) — 9-test `unittest` suite covering:
  1. Happy path (`read_log` -> `count_errors` -> `write_report` -> `finish`) + JSONL schema verification
  2. `resolve_sandbox_path` blocking `../`, absolute paths, and blank paths
  3. Agent catching, logging (`sandbox_blocked`), and recovering from a sandbox escape
  4. Retry recovery after transient `TimeoutError` and `ConnectionError`
  5. Retry exhaustion returning `planner_failed` and logging `planner_failed`
  6. `parse_decision_json` rejecting invalid JSON, lists, missing/unknown actions, bad `args`, and non-strings
  7. Agent logging (`malformed_payload`) and recovering from malformed model JSON
  8. `unittest.mock.patch` replacing `default_llm_planner` fully offline
  9. `max_steps` ceiling stopping a runaway planner cleanly

---

## Run Commands

Run these from the repository root (`learn-python-with-agentic-ai-`):

```bash
# Run the self-contained demo (writes logs in a temporary directory)
python3 module_08_debugging_logging_and_tests/project_tested_log_agent/log_ops_agent.py

# Run the full unittest suite
python3 -m unittest discover -s module_08_debugging_logging_and_tests/project_tested_log_agent -p "test_*.py" -v
```
