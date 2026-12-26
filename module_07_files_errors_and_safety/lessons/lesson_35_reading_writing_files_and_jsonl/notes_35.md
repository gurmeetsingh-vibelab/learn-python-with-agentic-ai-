# Lesson 35: Reading & Writing Files & JSONL

**Lesson Goal:** Read and write UTF-8 text logs safely, parse tabular data with `csv.DictReader`, and record permanent append-only `.jsonl` audit logs using `with open(...) as f:`.  
**Estimated Time:** 25–30 minutes  
**Prerequisites:** Modules 01–06 (lists, dicts, `json.dumps`, `json.loads`, comprehensions) + Lessons 33–34 (`import`, `Path`, `TemporaryDirectory`)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| `.read_text()` | Reads an entire text file into one `str`. | Photocopying a short memo in one gulp. | `text = p.read_text(encoding="utf-8")` |
| `.write_text()` | Replaces a file's contents with a `str` (creates file if missing). | Erasing a whiteboard and writing fresh notes. | `p.write_text("INFO ok\n", encoding="utf-8")` |
| `with open(...) as f:` | Context manager that opens a file and guarantees it closes cleanly. | Checking out a library book that auto-returns. | `with open(p, "r", encoding="utf-8") as f:` |
| **Mode `"r"`** | Read-only mode (file must exist). | Reading a book behind glass. | `open(p, "r", encoding="utf-8")` |
| **Mode `"w"`** | Write mode — **erases** existing content first! | Buying a brand-new blank notebook. | `open(p, "w", encoding="utf-8")` |
| **Mode `"a"`** | Append mode — adds new text at the very end without deleting history. | Adding a new dated entry to a diary. | `open(p, "a", encoding="utf-8")` |
| `encoding="utf-8"` | Standard text encoding supporting English, accents, and emoji everywhere. | Speaking the universal language for text bytes. | `encoding="utf-8"` |
| `.splitlines()` | Splits a string into lines without trailing `\n` characters. | Tearing a scroll into clean strips. | `lines = text.splitlines()` |
| `csv.DictReader` | Reads CSV rows as dictionaries keyed by the header row. | Reading a spreadsheet by column name. | `for row in csv.DictReader(handle):` |
| **`.jsonl` (JSON Lines)** | Text format where **every line** is one standalone JSON object. | A stack of receipt slips you can append to forever. | `f.write(json.dumps(event) + "\n")` |

---

## Part 1: Core Python — Step by Step

### 1.1 Quick text I/O with `.write_text()` and `.read_text()`
For small configs, prompts, and logs, `Path.write_text()` and `Path.read_text()` are concise and automatically close the file:
```python
from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory() as tmp_name:
    log_path = Path(tmp_name) / "app.log"
    log_path.write_text("INFO start\nERROR 503 db\n", encoding="utf-8")
    lines = log_path.read_text(encoding="utf-8").splitlines()
    print(lines)
```
Output:
```text
['INFO start', 'ERROR 503 db']
```
Notice `.splitlines()` strips `\n` cleanly so you do not have to call `.rstrip()` on every line.

### 1.2 Choosing `"r"`, `"w"`, or `"a"` with `with open(...)`
Always use `with open(...)` instead of manual `open()` / `close()` so the file handle closes even if an exception occurs:
```python
from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory() as tmp_name:
    p = Path(tmp_name) / "history.txt"
    with open(p, "w", encoding="utf-8") as f:
        f.write("line 1\n")
    with open(p, "a", encoding="utf-8") as f:
        f.write("line 2\n")
    with open(p, "r", encoding="utf-8") as f:
        print(f.read().splitlines())
```
Output:
```text
['line 1', 'line 2']
```
Use `"a"` for logs and audit trails! Using `"w"` by mistake wipes out all previous history.

### 1.3 Parsing CSV tables with `csv.DictReader`
Pass `newline=""` when opening CSV files (recommended by Python's `csv` module docs so embedded newlines/CRLF work across Windows and Linux):
```python
import csv
import io

sample_csv = "service,owner\ncheckout,payments\nauth,identity\n"
for row in csv.DictReader(io.StringIO(sample_csv)):
    print(row["service"], "->", row["owner"])
```
Output:
```text
checkout -> payments
auth -> identity
```

### 1.4 Append-only `.jsonl` format
A single giant `.json` array (`[ {...}, {...} ]`) is awkward to append to — you must read and rewrite the entire file on every new event. **JSON Lines (`.jsonl`)** solves this: each line is a complete JSON object ending with `\n`, so you simply append in mode `"a"`!
```python
import json
from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory() as tmp_name:
    audit = Path(tmp_name) / "audit.jsonl"
    for event in ({"step": 1, "ok": True}, {"step": 2, "ok": True}):
        with open(audit, "a", encoding="utf-8") as f:
            f.write(json.dumps(event) + "\n")
    print(audit.read_text(encoding="utf-8"), end="")
```
Output:
```text
{"step": 1, "ok": true}
{"step": 2, "ok": true}
```

---

## Part 2: Agentic AI Connection

AI ops agents live on three kinds of files every single day:

1. **Log files (`.log` / `.txt`):** Read line-by-line or via `.splitlines()` to spot `ERROR`, `503`, or timeout spikes without loading huge binary blobs into the prompt.
2. **Runbook & ownership tables (`.csv`):** Look up which on-call team owns a failing service using `csv.DictReader`.
3. **Permanent audit trails (`.jsonl`):** Append one JSON event per tool call (`step`, `tool`, `status`, `attempts`). If an agent crashes halfway through step 4, steps 1–3 are already safely saved on disk!

```python
import json

raw_jsonl = '{"step": 1, "tool": "scan"}\n{"step": 2, "tool": "report"}\n'
events = [json.loads(line) for line in raw_jsonl.splitlines() if line.strip()]
print("Recovered events:", len(events), "| Last tool:", events[-1]["tool"])
```
Output:
```text
Recovered events: 2 | Last tool: report
```

---

## Part 3: Line-by-Line Walkthrough of `example_35.py`

1. **`append_audit_event(audit_path, event)` (lines 9–12):** Opens `audit_path` in append mode (`"a"`) with `encoding="utf-8"`, serializes `event` via `json.dumps(event)`, and writes a single line ending in `\n`.
2. **`load_audit_events(audit_path)` (lines 15–23):** Opens `audit_path` in read mode (`"r"`), loops line by line, skips blank lines, and parses each JSON line with `json.loads(cleaned)`.
3. **Plain-text log section (lines 32–44):** Writes a 3-line UTF-8 log to `app.log`, reads it back with `.read_text(encoding="utf-8").splitlines()`, and uses a list comprehension to filter lines containing `"ERROR"`.
4. **CSV catalog section (lines 46–58):** Writes `services.csv`, opens it with `newline=""`, and iterates `csv.DictReader(handle)` to display service, tier, and owner.
5. **JSONL audit section (lines 60–69):** Appends 3 tool-call events to `audit.jsonl`, reads them all back via `load_audit_events()`, and prints each step cleanly.

### Exact Output of `example_35.py`

```text
=== Lesson 35: Files, CSV & JSONL Audit Logs ===
Total log lines: 3 | Error lines: 1
First error    : ERROR 503 checkout timeout

Runbook catalog (csv.DictReader):
  - checkout (critical) -> payments-team
  - search (standard) -> discovery-team

Audit trail (3 records in audit.jsonl):
  Step 1: read_log -> ok
  Step 2: lookup_csv -> ok
  Step 3: summarize -> done
```

---

## Part 4: Common Errors & Fixes

### 1. Reading a file that does not exist -> `FileNotFoundError`
```python
from pathlib import Path
Path("/tmp/definitely_missing_log_xyz.log").read_text(encoding="utf-8")
```
Verbatim Python 3.12 error:
```text
FileNotFoundError: [Errno 2] No such file or directory: '/tmp/definitely_missing_log_xyz.log'
```
**Fix:** Check `if path.is_file():` first (or catch `FileNotFoundError` explicitly, covered in Lesson 37).

### 2. Calling `.read()` on a file opened in `"w"` mode -> `UnsupportedOperation`
```python
with open(p, "w", encoding="utf-8") as f:
    f.read()
```
Verbatim Python 3.12 error:
```text
UnsupportedOperation: not readable
```
**Fix:** Use mode `"r"` for reading, `"w"` for overwriting, and `"a"` for appending.

### 3. Passing an entire `.jsonl` file to a single `json.loads()` call -> `JSONDecodeError`
```python
import json
json.loads('{"step": 1}\n{"step": 2}')
```
Verbatim Python 3.12 error:
```text
JSONDecodeError: Extra data: line 2 column 1 (char 12)
```
**Fix:** Loop over each line individually (`.splitlines()` or `for line in handle:`) and call `json.loads()` on **one line at a time**.

### 4. Looking up a column name not in the CSV header -> `KeyError`
```python
import csv, io
next(csv.DictReader(io.StringIO("service,owner\napi,platform")))["team"]
```
Verbatim Python 3.12 error:
```text
KeyError: 'team'
```
**Fix:** Check the exact header column names or use `row.get("team", "unassigned")`.

---

## Part 5: Quick Check Quiz

1. What is the critical difference between file mode `"w"` and mode `"a"`?
2. Why should you always specify `encoding="utf-8"` when reading and writing text files?
3. Why is `.jsonl` preferred over a single `.json` array for append-only agent audit logs?
4. Why does `json.loads('{"step": 1}\n{"step": 2}')` fail with `JSONDecodeError`?
5. What advantage does `csv.DictReader` have over reading CSV lines with `.split(",")`?

<details>
<summary><b>Click to reveal answers</b></summary>

1. `"w"` erases the existing file contents before writing; `"a"` keeps all existing contents and appends at the end.
2. Different OSes (especially Windows vs. Linux/macOS) can default to different encodings; explicit UTF-8 prevents garbled characters or `UnicodeDecodeError`.
3. You can append one new JSON record line with mode `"a"` without reading and rewriting the whole file, and earlier lines survive even if a later write crashes.
4. Standard `json.loads()` expects exactly *one* JSON value per call, not multiple newline-separated JSON objects.
5. `csv.DictReader` gives you named column lookups (`row["owner"]`) and handles CSV quoting/commas inside values safely.

</details>

### Mini Extension Challenge
Add a `"timestamp"` or `"duration_ms"` field to each event in `example_35.py`, write the audit events to `audit.jsonl`, and print only events where `record["status"] == "ok"` using a list comprehension.

---

## Run Commands

```bash
python3 module_07_files_errors_and_safety/lessons/lesson_35_reading_writing_files_and_jsonl/example_35.py
python3 module_07_files_errors_and_safety/lessons/lesson_35_reading_writing_files_and_jsonl/exercise_35.py
python3 module_07_files_errors_and_safety/lessons/lesson_35_reading_writing_files_and_jsonl/solution_35.py
```
