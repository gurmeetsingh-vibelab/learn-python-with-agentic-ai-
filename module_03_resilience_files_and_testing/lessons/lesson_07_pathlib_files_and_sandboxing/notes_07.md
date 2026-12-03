# Lesson 07: `pathlib`, File I/O & Workspace Sandboxing

---

## Part 1: Core Python — `pathlib.Path`, File Modes & Context Managers

### 1.1 Why `pathlib.Path` Replaced `os.path`
In older Python, people joined folder names with string concatenation or `os.path.join(...)`. On Windows paths use `\`, while macOS/Linux use `/`.
Python's built-in `pathlib.Path` works identically across every operating system using the `/` operator:

```python
from pathlib import Path

root = Path("workspace")
report_path = root / "reports" / "daily.txt"

print(report_path.name)    # 'daily.txt' (filename + extension)
print(report_path.stem)    # 'daily'     (filename without extension)
print(report_path.suffix)  # '.txt'      (extension)
print(report_path.parent)  # Path('workspace/reports')
```

### 1.2 Creating Folders, Checking Files & Reading/Writing
```python
# Create folder(s) safely—never crashes if already present!
report_path.parent.mkdir(parents=True, exist_ok=True)

# Quick one-shot read/write helpers on Path
report_path.write_text("Line 1\n", encoding="utf-8")
text = report_path.read_text(encoding="utf-8")

# Inspection checks
print(report_path.exists())   # True
print(report_path.is_file())  # True (False for folders)
print(report_path.is_dir())   # False
```

### 1.3 File Modes with `with open(...)`
When appending lines or streaming large files line-by-line, use `with open(...)` so Python **automatically closes the file handle** when leaving the block (even if an exception occurs):

| Mode | Meaning | Behavior if File Exists |
| :--- | :--- | :--- |
| `"r"` | Read (default) | Reads from start; raises `FileNotFoundError` if missing |
| `"w"` | Write | **Erases** existing contents! Creates file if missing |
| `"a"` | Append | Keeps existing contents and writes at the end |

```python
with open(report_path, "a", encoding="utf-8") as f:
    f.write("Line 2\n")

# Memory-efficient line-by-line reading for huge log files:
with open(report_path, "r", encoding="utf-8") as f:
    for line in f:
        print(line.strip())
```

### 1.4 JSON Lines (`.jsonl`)
Unlike a single `.json` file (where adding one item requires reading and rewriting the whole file), **`.jsonl`** stores **one independent JSON object per line**—perfect for append-only audit logs:
```text
{"step": 1, "tool": "read_log", "status": "ok"}
{"step": 2, "tool": "summarize", "status": "ok"}
```

### 1.5 Canonical Paths (`.resolve()` & `.is_relative_to()`)
`.resolve()` converts any path (including `.` and `..` segments) into its true absolute path on disk, and `.is_relative_to(root)` tests whether it sits inside `root`:
```python
sandbox = Path("/tmp/workspace").resolve()
escape = (sandbox / "../../etc/passwd").resolve()
print(escape.is_relative_to(sandbox))   # False!
```

---

## Part 2: Why This Matters in Agentic AI

Agents that inspect codebases, read logs, or generate reports need file tools—and **path traversal** (`../.env`, `../../secrets.json`) is one of the oldest security vulnerabilities!

Suppose a prompt injection inside a log file tricks the agent into calling `read_file("../.env")` to steal API keys.
- Simply checking `if ".." in path:` is fragile (can miss encoded paths or symlinks).
- **The Gold-Standard Sandbox Check:**
  1. Resolve `root = sandbox_root.resolve()`.
  2. Resolve `candidate = (root / requested_path).resolve()`.
  3. Require `candidate.is_relative_to(root)` **before** checking `.exists()` or reading bytes!

---

## Part 3: Walkthrough of `example_07.py`

In [example_07.py](example_07.py):
1. **Part A (`Simple pathlib & File Basics`):**
   - Uses `tempfile.TemporaryDirectory()` so temporary test files auto-delete when `with` exits.
   - Writes `"Line 1"` with `"w"`, appends `"Line 2"` with `"a"`, and prints the combined file.
2. **Part B (`Sandboxed Agent File Tool`):**
   - Creates `workspace/app.log` inside the temp dir and `secret.env` one folder *above* `workspace`.
   - `safe_read_workspace_file(workspace, ...)`:
     - `"app.log"` -> inside `workspace` -> returns log contents.
     - `"other.log"` -> inside `workspace` but missing -> returns `"ERROR: File ... not found"`.
     - `"../secret.env"` -> resolves outside `workspace` -> `candidate.is_relative_to(root)` is `False` -> returns `"SECURITY BLOCKED"`.

---

## Part 4: Guide for `exercise_07.py`

In [exercise_07.py](exercise_07.py), implement two functions:

1. **`is_safe_path(sandbox_root, target_path)`**
   - Resolve `root = sandbox_root.resolve()`.
   - Resolve `candidate = (root / target_path).resolve()`.
   - Return `candidate.is_relative_to(root)`.
   - Notice: even tricky multi-hop paths like `"a/../../outside.txt"` collapse during `.resolve()` and return `False`!

2. **`append_jsonl_event(log_file, event)`**
   - Call `log_file.parent.mkdir(parents=True, exist_ok=True)` first because `audit/events.jsonl` sits inside a subfolder that doesn't exist yet.
   - Open `log_file` with `"a"` and `encoding="utf-8"`, and write `json.dumps(event) + "\n"`.

Run both files:
```bash
python module_03_resilience_files_and_testing/lessons/lesson_07_pathlib_files_and_sandboxing/example_07.py
python module_03_resilience_files_and_testing/lessons/lesson_07_pathlib_files_and_sandboxing/exercise_07.py
```

---

## Common Pitfalls

1. **Opening a file in `"w"` mode when you meant `"a"`:** `"w"` wipes the entire file every time you open it!
2. **Forgetting `mkdir(parents=True, exist_ok=True)`:** Opening `Path("new_folder/log.txt")` for writing raises `FileNotFoundError` if `new_folder` does not exist.
3. **Omitting `encoding="utf-8"` on Windows:** Windows defaults to locale encodings like `cp1252`, which fail on Unicode characters in logs or LLM output.

### Quick Check Questions
1. What is the difference between `open(..., "w")` and `open(..., "a")`? *(Answer: `"w"` truncates/overwrites the file; `"a"` appends to the end.)*
2. Why does `is_safe_path` call `.resolve()` on both `sandbox_root` and `candidate` before `.is_relative_to()`? *(Answer: `.resolve()` removes `..` and relative segments so traversal escapes cannot hide.)*
3. Why does `.jsonl` work better than `.json` for streaming audit logs? *(Answer: You can append one line at a time without parsing and rewriting the entire file.)*
