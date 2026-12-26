# Lesson 34: `pathlib.Path` & Directories

**Lesson Goal:** Build, inspect, and search cross-platform folder trees cleanly using `pathlib.Path` and isolate temporary test files with `tempfile.TemporaryDirectory()`.  
**Estimated Time:** 20–25 minutes  
**Prerequisites:** Modules 01–06 + Lesson 33 (`import`, `from x import y`, `if __name__ == "__main__":`)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| `pathlib.Path` | Object representing a filesystem path across Linux, macOS, and Windows. | A smart shipping label that formats itself for any country. | `p = Path("logs/api.log")` |
| `/` operator | Joins path segments cleanly with the right OS separator. | Snapping Lego bricks together automatically. | `workspace / "logs" / "api.log"` |
| `.name` | Final filename including extension. | Full label `"api.log"`. | `Path("logs/api.log").name` -> `'api.log'` |
| `.stem` | Filename *without* the last extension. | Just `"api"`. | `Path("logs/api.log").stem` -> `'api'` |
| `.suffix` | File extension including the leading dot. | Just `".log"`. | `Path("logs/api.log").suffix` -> `'.log'` |
| `.parent` | Directory containing the path. | Moving one folder up. | `Path("logs/api.log").parent` -> `Path('logs')` |
| `.mkdir()` | Creates a directory on disk. | Setting up a new filing cabinet drawer. | `p.mkdir(parents=True, exist_ok=True)` |
| `.exists()` / `.is_file()` / `.is_dir()` | Checks whether a path exists and whether it is a file or folder. | Checking if a drawer exists and holds folders vs. sheets. | `if p.is_file():` |
| `.glob(pattern)` | Finds paths matching a wildcard pattern (`"*.log"`, `"**/*.md"`). | Filtering a folder for every blue tab. | `sorted(logs.glob("*.log"))` |
| `TemporaryDirectory()` | Context manager that creates a throwaway folder and deletes it automatically on exit. | A whiteboard wiped clean when the meeting ends. | `with TemporaryDirectory() as tmp:` |

---

## Part 1: Core Python — Step by Step

### 1.1 Joining paths with `/` instead of string glue
Hardcoding `"logs\\" + name` breaks on Linux/macOS, and `"logs/" + name` gets messy with double slashes. `Path` handles separators automatically:
```python
from pathlib import Path

logs_dir = Path("workspace") / "logs"
log_file = logs_dir / "checkout.log"
print(log_file)
print(log_file.name, log_file.stem, log_file.suffix, log_file.parent)
```
Output:
```text
workspace/logs/checkout.log
checkout.log checkout .log workspace/logs
```

### 1.2 Creating nested directories safely
Two keyword arguments make `.mkdir()` safe to call repeatedly:
- `parents=True` creates missing parent folders along the way.
- `exist_ok=True` avoids crashing if the folder already exists.
```python
from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory() as tmp_name:
    target = Path(tmp_name) / "a" / "b" / "logs"
    target.mkdir(parents=True, exist_ok=True)
    target.mkdir(parents=True, exist_ok=True)  # safe to run twice!
    print("exists:", target.exists(), "is_dir:", target.is_dir())
```
Output:
```text
exists: True is_dir: True
```

### 1.3 Searching files with `.glob()`
`.glob("*.log")` scans one folder; `.glob("**/*.md")` scans recursively through all subfolders. Always wrap `.glob()` in `sorted(...)` when order matters because filesystem ordering can vary by OS:
```python
from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory() as tmp_name:
    ws = Path(tmp_name)
    (ws / "b.log").write_text("err", encoding="utf-8")
    (ws / "a.log").write_text("ok", encoding="utf-8")
    (ws / "notes.txt").write_text("skip", encoding="utf-8")
    print([p.name for p in sorted(ws.glob("*.log"))])
```
Output:
```text
['a.log', 'b.log']
```

### 1.4 Auto-cleanup with `TemporaryDirectory()`
Everything created inside `with TemporaryDirectory() as tmp_name:` disappears the instant Python leaves the indented block — even if an error happens inside. That keeps your repository spotless!

---

## Part 2: Agentic AI Connection

AI agents run on developer laptops (macOS/Windows), CI runners (Linux), and Docker containers. Using `pathlib.Path` gives your agent three immediate superpowers:

1. **Cross-platform workspaces:** One codebase builds `workspace / "logs"`, `workspace / "runbooks"`, and `workspace / "reports"` identically everywhere.
2. **Smart file filtering:** `.suffix` and `.glob("*.log")` let a triage agent scan only real logs instead of choking on binary files or images.
3. **Zero-pollution demos and tests:** `TemporaryDirectory()` gives every agent run a clean scratch workspace that deletes itself automatically when finished.

```python
from pathlib import Path

candidates = [Path("logs/api.log"), Path("docs/guide.md"), Path("logs/db.log")]
only_logs = [p.stem for p in candidates if p.suffix == ".log"]
print("Services to inspect:", only_logs)
```
Output:
```text
Services to inspect: ['api', 'db']
```

---

## Part 3: Line-by-Line Walkthrough of `example_34.py`

1. **Imports (lines 3–4):** Pulls `Path` from `pathlib` and `TemporaryDirectory` from `tempfile`.
2. **`inspect_path(file_path)` (lines 7–12):** Prints `.name`, `.stem`, `.suffix`, and `.parent.name` for any `Path` object.
3. **Workspace setup (lines 18–25):** Opens `with TemporaryDirectory() as tmp_name:`, converts `tmp_name` into a `Path`, builds three nested folders (`logs`, `runbooks`, `reports`), and creates them with `mkdir(parents=True, exist_ok=True)`.
4. **Creating sample files (lines 27–33):** Uses `/` to build `api_log`, `auth_log`, and `runbook`, and populates them with UTF-8 text via `.write_text(..., encoding="utf-8")`.
5. **Checks & metadata (lines 35–39):** Verifies `.exists()`, `.is_dir()`, and `.is_file()`, then calls `inspect_path(api_log)`.
6. **Scanning with `.glob()` (lines 41–49):** Lists sorted `*.log` files inside `logs_dir`, then recursively finds `**/*.md` files under `workspace` and prints clean relative paths via `.relative_to(workspace)`.
7. **Auto-cleanup proof (lines 51–54):** Saves the `workspace` path reference, exits the `with` block, and prints `workspace.exists()` -> `False`.

### Exact Output of `example_34.py`

```text
=== Lesson 34: pathlib Workspace Demo ===
logs_dir exists? True | is_dir? True
api_log is_file? True | is_dir? False

Metadata for api_log:
  path   : api_errors.log
  stem   : api_errors
  suffix : .log
  parent : logs

All .log files in logs/:
  - api_errors.log
  - auth_audit.log

All .md files anywhere in workspace:
  - runbooks/error_503.md

Leaving TemporaryDirectory block now (auto-cleanup)...
Workspace still exists after exit? False
```

---

## Part 4: Common Errors & Fixes

### 1. Using `/` between two plain strings -> `TypeError`
```python
"logs" / "app.log"
```
Verbatim Python 3.12 error:
```text
TypeError: unsupported operand type(s) for /: 'str' and 'str'
```
**Fix:** Wrap at least the left side in `Path(...)`: `Path("logs") / "app.log"`.

### 2. Calling `.mkdir()` when parent folders do not exist -> `FileNotFoundError`
```python
from pathlib import Path
Path("/tmp/no_such_parent_xyz_99/sub/dir").mkdir()
```
Verbatim Python 3.12 error:
```text
FileNotFoundError: [Errno 2] No such file or directory: '/tmp/no_such_parent_xyz_99/sub/dir'
```
**Fix:** Pass `parents=True`: `path.mkdir(parents=True, exist_ok=True)`.

### 3. Calling `.mkdir()` on a folder that already exists -> `FileExistsError`
```python
p.mkdir()
p.mkdir()
```
Verbatim Python 3.12 error:
```text
FileExistsError: [Errno 17] File exists: '/tmp/tmpru_p0oul/logs'
```
**Fix:** Pass `exist_ok=True` so repeated setup calls succeed cleanly.

### 4. Calling `.relative_to()` on an unrelated path -> `ValueError`
```python
from pathlib import Path
Path("/etc/passwd").relative_to(Path("/tmp/ws"))
```
Verbatim Python 3.12 error:
```text
ValueError: '/etc/passwd' is not in the subpath of '/tmp/ws'
```
**Fix:** Check `.is_relative_to(root)` first before calling `.relative_to(root)` (we will use this for security sandboxing in Lesson 36!).

---

## Part 5: Quick Check Quiz

1. For `p = Path("ops/logs/billing.log")`, what are `p.name`, `p.stem`, `p.suffix`, and `p.parent.name`?
2. Why does `Path("logs") / "api.log"` work while `"logs" / "api.log"` raises `TypeError`?
3. What does each flag in `.mkdir(parents=True, exist_ok=True)` prevent?
4. Why should you wrap `logs_dir.glob("*.log")` inside `sorted(...)`?
5. What happens to files created inside `with TemporaryDirectory() as tmp:` when the block finishes?

<details>
<summary><b>Click to reveal answers</b></summary>

1. `p.name` = `'billing.log'`, `p.stem` = `'billing'`, `p.suffix` = `'.log'`, `p.parent.name` = `'logs'`.
2. `Path` defines the `/` operator to join path segments; plain strings (`str`) do not support `/`.
3. `parents=True` creates missing ancestor directories (preventing `FileNotFoundError`), and `exist_ok=True` succeeds if the directory already exists (preventing `FileExistsError`).
4. `.glob()` yields paths in OS-dependent order; `sorted(...)` guarantees deterministic, repeatable ordering.
5. Python automatically deletes the temporary directory and everything inside it.

</details>

### Mini Extension Challenge
Update `example_34.py` to create a `.json` file inside `reports_dir` and print the count of all files (ignoring directories) across the entire workspace using `[p for p in workspace.glob("**/*") if p.is_file()]`.

---

## Run Commands

```bash
python3 module_07_files_errors_and_safety/lessons/lesson_34_pathlib_and_directories/example_34.py
python3 module_07_files_errors_and_safety/lessons/lesson_34_pathlib_and_directories/exercise_34.py
python3 module_07_files_errors_and_safety/lessons/lesson_34_pathlib_and_directories/solution_34.py
```
