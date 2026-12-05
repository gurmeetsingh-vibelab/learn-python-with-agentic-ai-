# Module 03 Project: Self-Healing File-Ops & Log-Analysis Agent

## 1. Problem Statement & What We Are Building
Production AI agents frequently inspect application logs, read configuration files, and record audit trails—while facing three real-world hazards:
1. **Path Traversal Attacks (`../secrets.txt`):** Untrusted inputs or prompt injections can try to trick a file-reading tool into escaping the workspace folder.
2. **Transient I/O Failures (`TimeoutError`):** Networked storage or busy log files can fail temporarily and succeed if retried cleanly.
3. **Silent or Unstructured Failures:** Missing files or unexpected errors must be caught, logged to an append-only audit trail, and turned into structured observations instead of crashing the agent.

In this project, you build a **Self-Healing File-Ops & Log-Analysis Agent** using **Module 03's resilience patterns** (Lessons 07–09):
- **Workspace Sandboxing (Lesson 07):** Canonicalizes paths with `.resolve()` and enforces `.is_relative_to(root)` before checking `.exists()`, plus writes append-only `.jsonl` audit records.
- **Retry & Error Recovery (Lesson 08):** Retries transient `TimeoutError` reads up to `max_attempts` via an injectable `reader` callable, and fails fast on `SandboxSecurityError` or `FileNotFoundError`.
- **Structured Audit Trail & Unit Testing (Lesson 09):** Records every step (`step`, `file`, `status`, `errors`/`detail`) to `audit.jsonl` and verifies all 4 resilience paths deterministically with `unittest`.

---

## 2. Architecture & Step-by-Step Execution Flow

```text
Incoming (sandbox_root, target_files, audit_file, reader=None, max_attempts=3)
   │
   ▼
For each (step, rel_path) in target_files:
   │
   ├─▶ [1. Sandbox Gate] resolve_sandbox_path(sandbox_root, rel_path)
   │      ├── Escapes root? ──▶ raise SandboxSecurityError ──▶ status="blocked" + audit.jsonl
   │      └── Inside root  ──▶ check .exists() & .is_file()
   │                             └── Missing? ──▶ raise FileNotFoundError ──▶ status="error"
   │
   ├─▶ [2. Resilient Read] read_file_with_retry(safe_path, reader, max_attempts)
   │      ├── TimeoutError? ──▶ retry up to max_attempts
   │      └── Success       ──▶ return log text
   │
   └─▶ [3. Log Analysis & Audit] analyze_log_text(content)
          └── Count total_lines, error_count, warning_count, sample_errors
          └── Append {"step", "file", "status": "ok", "errors"} to audit.jsonl
   │
   ▼
Return list[dict[str, object]] reports
```

---

## 3. Tools, Safety & Retry Rules

### Core Functions
| Function | Responsibility | Key Resilience Pattern |
| :--- | :--- | :--- |
| `resolve_sandbox_path(sandbox_root, requested_path)` | Canonicalizes path and blocks escapes | `.resolve()` + `.is_relative_to()` -> `SandboxSecurityError` |
| `append_audit_record(audit_path, record)` | Appends one JSON object per line | `.parent.mkdir(parents=True, exist_ok=True)` + `"a"` mode |
| `read_file_with_retry(path, reader, max_attempts)` | Reads file with bounded retries | Injectable `Callable[[Path], str]` + `TimeoutError` retry loop |
| `analyze_log_text(log_text)` | Summarizes errors and warnings | `.splitlines()` + list comprehensions |
| `run_log_agent(...)` | Orchestrates all steps safely | `try / except` converting failures into `"blocked"` / `"error"` reports |

### Safety & Recovery Matrix
| Condition Observed | Handling | Report `status` | Audit Entry |
| :--- | :--- | :--- | :--- |
| Path escapes `sandbox_root` | Raise `SandboxSecurityError` immediately (no retries) | `"blocked"` | `{"step", "file", "status": "blocked"}` |
| File missing or directory | Raise `FileNotFoundError` (no retries) | `"error"` | `{"step", "file", "status": "error", "detail"}` |
| Transient `TimeoutError` | Retry up to `max_attempts` | `"ok"` (if recovered) or `"error"` | `"ok"` with `errors` count, or `"error"` |
| Valid readable log file | Parse and summarize `ERROR` / `WARNING` lines | `"ok"` | `{"step", "file", "status": "ok", "errors"}` |

---

## 4. Expected Outcome (Sample Run)

Running `log_agent.py` processes 3 targets (`api.log`, `missing.log`, `../secrets.txt`) inside a temporary sandbox and prints:
```text
=== LOG AGENT REPORTS ===
  {'file': 'api.log', 'status': 'ok', 'summary': {'total_lines': 3, 'error_count': 1, 'warning_count': 1, 'sample_errors': ['ERROR 503 Checkout timeout']}}
  {'file': 'missing.log', 'status': 'error', 'error': "FileNotFoundError: Missing log file: 'missing.log'"}
  {'file': '../secrets.txt', 'status': 'blocked', 'error': "Path '../secrets.txt' escapes sandbox '<temp_dir>\\logs_sandbox'"}

=== AUDIT JSONL ===
{"step": 1, "file": "api.log", "status": "ok", "errors": 1}
{"step": 2, "file": "missing.log", "status": "error", "detail": "Missing log file: 'missing.log'"}
{"step": 3, "file": "../secrets.txt", "status": "blocked"}
```

---

## 5. How to Run & Verify

### Run the Agent
```bash
python module_03_resilience_files_and_testing/project_resilient_log_agent/log_agent.py
```

### Run the Automated Unit Tests (4 test cases)
```bash
python -m unittest discover -s module_03_resilience_files_and_testing/project_resilient_log_agent -p "test_*.py" -v
```
The test suite verifies:
1. Valid log analysis returns `"ok"` with accurate `error_count` and writes a matching JSONL audit line.
2. Path traversal (`../secret.env`) is blocked with `status == "blocked"`.
3. Transient `TimeoutError` on the first read recovers cleanly on retry via an injected `flaky_reader` fake.
4. Missing files return `status == "error"` with `FileNotFoundError` details without crashing the agent.

---

## 6. Extension Challenges (Try After Passing Tests)
1. Extend `read_file_with_retry` to also retry transient `OSError` (or a custom `ConnectionResetError`) while still failing fast on `PermissionError`.
2. Add a `CRITICAL` severity counter and `health_status` (`"degraded"` if `error_count > 0` else `"healthy"`) to `analyze_log_text()`.
3. Add a unit test in `test_log_agent.py` verifying that exhausting all `max_attempts` retries returns `status == "error"` with `"TimeoutError"` in `"error"`.
