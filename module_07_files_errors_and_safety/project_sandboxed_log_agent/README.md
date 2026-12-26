# Module 07 Project — Sandboxed Self-Healing Log-Analysis Agent

A multi-file ops agent that reads log files and CSV runbook owners inside a strictly sandboxed workspace, retries temporary tool failures with exponential backoff, feeds structured error observations back instead of crashing, and records every tool call to an append-only `.jsonl` audit log.

---

## Files

- [`sandbox_tools.py`](sandbox_tools.py) — Reusable tool layer: custom exceptions (`ToolError`, `SandboxViolationError`, `TransientToolError`), path sandboxing (`resolve_in_workspace`), file/CSV helpers, append-only `.jsonl` audit logging, and exponential backoff retries (`run_with_backoff`).
- [`log_agent.py`](log_agent.py) — Main agent loop using `TemporaryDirectory()` so every run leaves zero temporary files behind in the repository.
- [`check_project.py`](check_project.py) — Automated checks covering valid reads, `../` and `/etc/passwd` and symlink escapes, retry recovery, non-retried security blocks, CSV parsing, JSONL audit ordering, and clean CLI execution.

---

## Run Commands

From the repository root (`learn-python-with-agentic-ai-`):

```bash
python3 module_07_files_errors_and_safety/project_sandboxed_log_agent/log_agent.py
python3 module_07_files_errors_and_safety/project_sandboxed_log_agent/check_project.py
```

---

## What It Demonstrates (Modules 01–07)

1. **Multi-file modules & safe env lookup (Lesson 33):** `log_agent.py` imports tools from `sandbox_tools.py`, guards execution with `if __name__ == "__main__":`, and reads `os.environ.get("AGENT_MODEL", ...)`.
2. **Cross-platform workspaces (Lesson 34):** Uses `pathlib.Path`, `/`, `.mkdir(parents=True, exist_ok=True)`, `.glob("*.log")`, and `TemporaryDirectory()`.
3. **Structured file I/O & audit logs (Lesson 35):** Reads UTF-8 logs with `.read_text()`, parses `runbooks/owners.csv` with `csv.DictReader`, and appends JSON records to `audit/events.jsonl`.
4. **Defense-in-depth sandboxing (Lesson 36):** Resolves every path with `.resolve()` and enforces `.is_relative_to(root)`, blocking `../secret.env`, `/etc/passwd`, and symlinks pointing outside the workspace.
5. **Custom errors & self-healing retries (Lesson 37):** Retries `TransientToolError` with exponential backoff while returning `SandboxViolationError` and permanent `ToolError` failures immediately as structured observations.
