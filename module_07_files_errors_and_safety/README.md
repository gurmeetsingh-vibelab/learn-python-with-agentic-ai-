# Module 07 — Modules, Files, Errors & Safety

Welcome to **Module 07**! Up to now, your Python scripts lived in a single file and kept all state in memory. Real AI agents need more: they must be organized across clean modules, load API keys safely from the environment, work with files and audit logs across operating systems, stay trapped inside a safe workspace, and recover from tool errors without crashing.

---

## Learning Goals

By the end of this module, you will be able to:

1. Split multi-file agent projects cleanly using `import`, `from x import y`, aliasing `as`, and `if __name__ == "__main__":`, while managing environments (`venv`, `pip`), `os.environ.get()`, and `.env` safety.
2. Build cross-platform agent workspaces using `pathlib.Path`, `/`, `.name`/`.stem`/`.suffix`/`.parent`, `.mkdir(parents=True, exist_ok=True)`, `.exists()`, `.is_file()`, `.is_dir()`, `.glob()`, and `tempfile.TemporaryDirectory()`.
3. Read and write UTF-8 text logs, parse structured tables with `csv.DictReader`, and record permanent append-only `.jsonl` audit logs using `with open(...) as f:`.
4. Harden file tools against path-traversal attacks (`../`, absolute paths like `/etc/passwd`, and symlink escapes) using `.resolve()` and `.is_relative_to()`.
5. Handle failures gracefully with `try`/`except`/`else`/`finally`, specific exception types, `raise`, minimal custom exception subclasses (`class ToolError(Exception):`), and retry loops with exponential backoff.

---

## Prerequisites

- **Modules 01–06** completed (variables, strings, f-strings, conditionals, loops, lists, tuples, dicts, sets, functions, defaults, scope, first-class functions/`lambda`, comprehensions, and `json`).
- **Note on OOP & Typing:** Full classes and `@dataclass` arrive in Module 09, and type hints arrive in Module 10. Lesson 37 introduces only the minimal 2-line `class ToolError(Exception):` syntax so you can build clear, recoverable custom errors right now.

---

## Lessons

| Lesson | Folder | Core Python Concepts | Agentic AI Tie-In |
| :---: | :--- | :--- | :--- |
| **33** | [`lessons/lesson_33_imports_modules_and_environments`](lessons/lesson_33_imports_modules_and_environments/notes_33.md) | `import`, `from x import y`, `as`, `if __name__ == "__main__":`, `venv`, `pip`, `os.environ.get()`, `.env` safety | Splitting `tools.py` / `agent.py` / `config.py` and loading API keys safely |
| **34** | [`lessons/lesson_34_pathlib_and_directories`](lessons/lesson_34_pathlib_and_directories/notes_34.md) | `pathlib.Path`, `/`, `.name`/`.stem`/`.suffix`/`.parent`, `.mkdir()`, `.exists()`, `.is_file()`, `.is_dir()`, `.glob()`, `TemporaryDirectory()` | Cross-platform, self-cleaning agent workspaces |
| **35** | [`lessons/lesson_35_reading_writing_files_and_jsonl`](lessons/lesson_35_reading_writing_files_and_jsonl/notes_35.md) | `.read_text()`, `.write_text()`, `with open(...)`, `"r"`/`"w"`/`"a"`, UTF-8, `.splitlines()`, `csv.DictReader`, `.jsonl` | Reading logs & runbooks; writing append-only `.jsonl` audit trails |
| **36** | [`lessons/lesson_36_workspace_sandboxing`](lessons/lesson_36_workspace_sandboxing/notes_36.md) | `.resolve()`, `.is_relative_to()`, blocking `../`, `/etc/passwd`, and symlink escapes | Path-traversal-proof file tools for coding/ops agents |
| **37** | [`lessons/lesson_37_exceptions_custom_errors_and_retries`](lessons/lesson_37_exceptions_custom_errors_and_retries/notes_37.md) | `try`/`except`/`else`/`finally`, specific exceptions, `raise`, `class ToolError(Exception):`, backoff retries (`time.sleep`) | Feeding structured error observations back to the agent instead of crashing |

---

## Module Project

- **[`project_sandboxed_log_agent/`](project_sandboxed_log_agent/README.md)** — *Sandboxed Self-Healing Log-Analysis Agent*
  - Splits reusable file/safety/retry tools into `sandbox_tools.py` and agent orchestration into `log_agent.py`.
  - Runs inside `tempfile.TemporaryDirectory()` so zero temporary files ever pollute the repository.
  - Blocks `../secret.env`, `/etc/passwd`, and symlink escapes with `SandboxViolationError` (never retried).
  - Self-heals transient tool glitches via exponential backoff retries and logs every step to `audit/events.jsonl`.

---

## Run Commands

Run these from the repository root (`learn-python-with-agentic-ai-`):

### Lesson 33 — Imports, Modules & Environments
```bash
python3 module_07_files_errors_and_safety/lessons/lesson_33_imports_modules_and_environments/helper_config.py
python3 module_07_files_errors_and_safety/lessons/lesson_33_imports_modules_and_environments/example_33.py
python3 module_07_files_errors_and_safety/lessons/lesson_33_imports_modules_and_environments/exercise_33.py
python3 module_07_files_errors_and_safety/lessons/lesson_33_imports_modules_and_environments/solution_33.py
```

### Lesson 34 — `pathlib.Path` & Directories
```bash
python3 module_07_files_errors_and_safety/lessons/lesson_34_pathlib_and_directories/example_34.py
python3 module_07_files_errors_and_safety/lessons/lesson_34_pathlib_and_directories/exercise_34.py
python3 module_07_files_errors_and_safety/lessons/lesson_34_pathlib_and_directories/solution_34.py
```

### Lesson 35 — Reading & Writing Files & JSONL
```bash
python3 module_07_files_errors_and_safety/lessons/lesson_35_reading_writing_files_and_jsonl/example_35.py
python3 module_07_files_errors_and_safety/lessons/lesson_35_reading_writing_files_and_jsonl/exercise_35.py
python3 module_07_files_errors_and_safety/lessons/lesson_35_reading_writing_files_and_jsonl/solution_35.py
```

### Lesson 36 — Workspace Sandboxing
```bash
python3 module_07_files_errors_and_safety/lessons/lesson_36_workspace_sandboxing/example_36.py
python3 module_07_files_errors_and_safety/lessons/lesson_36_workspace_sandboxing/exercise_36.py
python3 module_07_files_errors_and_safety/lessons/lesson_36_workspace_sandboxing/solution_36.py
```

### Lesson 37 — Exceptions, Custom Errors & Retries
```bash
python3 module_07_files_errors_and_safety/lessons/lesson_37_exceptions_custom_errors_and_retries/example_37.py
python3 module_07_files_errors_and_safety/lessons/lesson_37_exceptions_custom_errors_and_retries/exercise_37.py
python3 module_07_files_errors_and_safety/lessons/lesson_37_exceptions_custom_errors_and_retries/solution_37.py
```

### Module Project — Sandboxed Self-Healing Log-Analysis Agent
```bash
python3 module_07_files_errors_and_safety/project_sandboxed_log_agent/log_agent.py
python3 module_07_files_errors_and_safety/project_sandboxed_log_agent/check_project.py
```
