# Lesson 07: `pathlib`, File I/O & Workspace Sandboxing

---

## Part 1: Core Python — `pathlib`, File I/O & Workspace Sandboxing

### Reading and Writing Files with `with open(...)`
In Python, files live on your disk (not in memory variables). To read or write a file, you open it, do your work, and close it.

The safest way is a **`with` statement** (called a context manager) because Python **automatically closes the file** for you when the block finishes—even if an error happens:

```python
# Writing a text file ("w" overwrites; "a" appends to the end)
with open("notes.txt", "w", encoding="utf-8") as file:
    file.write("Line 1: Learning Python\n")

# Reading the whole file back ("r" = read mode)
with open("notes.txt", "r", encoding="utf-8") as file:
    content = file.read()
print(content)
```

### Modern File Paths with `pathlib.Path`
Instead of gluing folder names with `"/"` or `"\\"` strings (which break between Windows, macOS, and Linux), Python's built-in `pathlib.Path` works everywhere using the `/` operator:

```python
from pathlib import Path

workspace = Path("my_project")
log_file = workspace / "logs" / "app.log"   # Works on Windows AND Linux!

log_file.parent.mkdir(parents=True, exist_ok=True)  # Create folders if missing
log_file.write_text("Server started\n", encoding="utf-8")
print(log_file.read_text(encoding="utf-8"))
```

Useful `Path` helpers:
- `path.exists()` -> `True` if the file or folder exists on disk.
- `path.is_file()` -> `True` if it is a file (not a folder).
- `path.resolve()` -> Converts a relative path (like `logs/../secret.txt`) into its true, absolute canonical path so there are no hidden `..` tricks.

### JSON Lines (`.jsonl`) Format
A `.jsonl` file stores **one valid JSON object per line**. It is ideal for append-only logs because you can add new events at the bottom without rewriting the whole file.

---

## Part 2: Why This Matters in Agentic AI

Coding and Ops agents frequently read source files, write patches, or inspect logs. **Never trust a file path coming from an LLM or user prompt blindly!**
Suppose a prompt says: `"Read ../../etc/passwd"` or `"Read ../.env"`.
If your tool simply runs `(sandbox_root / requested_path).read_text()`, the `..` climbs **outside** your project folder and leaks secrets!

### Workspace Sandboxing Pattern
Always resolve both paths and verify the target stays **inside** `sandbox_root`:
```python
root = sandbox_root.resolve()
candidate = (root / requested_path).resolve()
is_inside = candidate.is_relative_to(root)  # Python 3.9+ built-in check!
```
If `is_inside` is `False`, reject the tool call immediately as a security violation.

---

## Part 3: Walkthrough of `example_07.py`

In [example_07.py](example_07.py):
1. **Part A (Simple Basics):** Uses `tempfile.TemporaryDirectory()` so nothing clutters your disk, creates a `Path`, writes a file with `write_text()` and reads it back with `read_text()`, and demonstrates `with open(..., "a")` appending.
2. **Part B (Sandboxed Agent File Reader):**
   - Creates a temporary workspace containing `app.log` and an outside secret file `secret.txt`.
   - `safe_read_workspace_file(sandbox_root, relative_path)` resolves both paths and uses `candidate.is_relative_to(root)` to allow `app.log` while blocking `../secret.txt`.

---

## Part 4: Guide for `exercise_07.py`

Open [exercise_07.py](exercise_07.py) and implement two functions:
1. `is_safe_path(sandbox_root, target_path)`:
   - Resolve `root = sandbox_root.resolve()`.
   - Resolve `candidate = (root / target_path).resolve()`.
   - Return `candidate.is_relative_to(root)`.
2. `append_jsonl_event(log_file, event)`:
   - Ensure parent folders exist (`log_file.parent.mkdir(parents=True, exist_ok=True)`).
   - Open `log_file` in append mode (`"a"`, `encoding="utf-8"`) and write `json.dumps(event) + "\n"`.

Run `example_07.py` and `exercise_07.py`:
```bash
python module_03_resilience_files_and_testing/lessons/lesson_07_pathlib_files_and_sandboxing/example_07.py
python module_03_resilience_files_and_testing/lessons/lesson_07_pathlib_files_and_sandboxing/exercise_07.py
```

---

## Common Pitfalls

1. **Hardcoding `\` or `/` in path strings:** Always use `Path("dir") / "file.txt"` so code runs on both Windows and Linux.
2. **Checking `".." in path_str` instead of `.resolve().is_relative_to()`:** String checks miss symlinks or tricky relative forms; `.resolve()` normalizes the real filesystem path first.
3. **Forgetting `encoding="utf-8"`:** On Windows, omitting `encoding="utf-8"` can fail on Unicode characters or emojis in logs.

### Quick Check Questions
1. Why is `with open(...) as f:` safer than calling `f = open(...)` and `f.close()` manually?
2. How does `candidate.resolve().is_relative_to(root.resolve())` protect an AI agent?
3. Why is `.jsonl` often preferred over a single big `.json` array for agent audit logs?
