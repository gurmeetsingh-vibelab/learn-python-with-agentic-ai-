# Lesson 16: `sqlite3` Checkpointing & Durable Agent Memory

---

## Glossary: Key Terms Used in This Lesson (With Explanations & Examples)

| Term | Plain-English Explanation | Concrete Example |
| :--- | :--- | :--- |
| **`sqlite3.connect(...)`** | Opens a connection to a SQLite database file on disk (creating it if missing) or in RAM. | `conn = sqlite3.connect(Path("agent.db"))` |
| **`:memory:`** | A special SQLite path string that creates a fast, temporary database purely in RAM instead of on disk. | `mem = sqlite3.connect(":memory:")` |
| **`with conn:` vs `conn.close()`** | `with conn:` wraps SQL statements in a transaction (commits on success, rolls back on error), **without** closing the file; `conn.close()` actually closes the handle and releases OS file locks. | `with conn: conn.execute(...)`<br>`conn.close()` |
| **`?` Parameterized SQL & `(x,)`** | `?` marks safe value slots in SQL so SQLite treats input strictly as data (never executable SQL). A 1-item parameter tuple **must** include a trailing comma. | `conn.execute("SELECT * FROM notes WHERE id = ?", (ticket_id,))` |
| **`CREATE TABLE IF NOT EXISTS`** | SQL statement that creates a table only if it does not already exist, preventing crashes on restarts. | `CREATE TABLE IF NOT EXISTS checkpoints (...)` |
| **`PRIMARY KEY`** | Column(s) that uniquely identify every row in a table. A composite primary key pairs two columns together. | `PRIMARY KEY (thread_id, step)` |
| **`NOT NULL`** | Column constraint forbidding empty `NULL` values so every saved row stays valid. | `thread_id TEXT NOT NULL` |
| **`INSERT OR REPLACE`** | SQLite upsert command: inserts a new row, or deletes and replaces any existing row with the same `PRIMARY KEY`. | `INSERT OR REPLACE INTO kv_memory VALUES (?, ?, ?)` |
| **`ORDER BY ... DESC LIMIT 1`** | Sorts matching rows from highest to lowest (`DESC`) and keeps only the single top row (`LIMIT 1`). | `SELECT step FROM checkpoints WHERE thread_id = ? ORDER BY step DESC LIMIT 1` |
| **`.fetchone()`** | Reads the next single result row from a `SELECT` query as a Python `tuple`, or returns `None` if no row matched. | `row = conn.execute(...).fetchone()` |
| **`json.dumps()` / `json.loads()`** | Converts a Python `dict`/`list` into a JSON `str` for SQLite `TEXT` storage, and parses that JSON `str` back into Python objects. | `s = json.dumps({"step": 1})`<br>`d = json.loads(s)` |
| **`Path` & `TemporaryDirectory()`** | `pathlib.Path` joins file paths cleanly with `/`; `tempfile.TemporaryDirectory()` creates an isolated folder that deletes itself when the `with` block exits. | `with tempfile.TemporaryDirectory() as tmp:`<br>`    db = Path(tmp) / "memory.db"` |
| **`dict[str, object]` & `\| None`** | Type hints: `dict[str, object]` maps `str` keys to any values; `T \| None` (union) means the function returns either `T` or `None`. | `def load_latest(...) -> tuple[int, dict[str, object]] \| None:` |
| **`self._conn`** | Instance attribute storing the open DB connection; the leading underscore `_` signals "internal to this class—call `.close()`, don't touch directly." | `self._conn = sqlite3.connect(db_path)` |

---

## Part 1: Core Python — Every Concept & Syntax Used in Lesson 16

### 1.1 RAM vs. Disk Persistence (Why Python Variables Vanish)
Every `list`, `dict`, and class instance you build in Python lives in **RAM (Random Access Memory)**. The instant your script exits, crashes, or restarts, RAM is wiped clean.
Python includes the built-in **`sqlite3`** module in the standard library—no external database server to install or run:
- Pass a file path (e.g., `Path("agent_checkpoints.db")`) to save tables permanently on **disk**.
- Pass `":memory:"` to run an ephemeral database in **RAM** (ideal for quick demos and fast unit tests).

### 1.2 Opening Connections, Creating Tables & `with conn:` vs `conn.close()`
Look closely at the difference between a **transaction** and a **connection**:
```python
import sqlite3

mem = sqlite3.connect(":memory:")  # 1. Open database connection

with mem:                          # 2. Begin transaction (auto-commit on exit, rollback on error)
    mem.execute("CREATE TABLE notes (id INTEGER PRIMARY KEY, title TEXT)")
    mem.execute("INSERT INTO notes (title) VALUES (?)", ("Learn SQLite",))

# `mem` is STILL OPEN after `with mem:` exits! We can still query it:
row = mem.execute("SELECT id, title FROM notes").fetchone()
print(row)                         # (1, 'Learn SQLite')

mem.close()                        # 3. Actually close the connection and release locks
```
Why does this matter? Unlike `with open("file.txt") as f:`, which closes the file at the end of the `with` block, **`with conn:` only manages the SQL transaction**—it commits your changes (or rolls them back if an exception happens) and leaves the connection open. Always call `conn.close()` explicitly when finished, especially on Windows where an open `.db` handle causes `PermissionError` when `tempfile.TemporaryDirectory()` tries to clean up!

### 1.3 SQL Schema Clauses: `IF NOT EXISTS`, `NOT NULL`, and `PRIMARY KEY`
When building a durable store, your `__init__` runs every time the program starts—including restarts when the database file already exists:
```sql
CREATE TABLE IF NOT EXISTS checkpoints (
    thread_id TEXT NOT NULL,
    step INTEGER NOT NULL,
    state_json TEXT NOT NULL,
    PRIMARY KEY (thread_id, step)
)
```
Let's unpack every piece:
- **`IF NOT EXISTS`**: Tells SQLite *"Create this table on the first run; on later runs, leave the existing table and its saved rows untouched."*
- **`TEXT` and `INTEGER`**: SQLite column types for strings and whole numbers.
- **`NOT NULL`**: Guarantees no row can leave that column empty.
- **Single vs. Composite `PRIMARY KEY`**:
  - `id INTEGER PRIMARY KEY` (used in Part A's `notes` table) tells SQLite to auto-assign `1, 2, 3...` whenever you omit `id` in `INSERT INTO notes (title) ...`.
  - `PRIMARY KEY (thread_id, step)` is a **composite primary key** across two columns. Neither `thread_id` nor `step` has to be unique on its own (`"ticket-901"` can have steps `1`, `2`, `3`; `"ticket-902"` can also have step `1`), **but their pair `(thread_id, step)` must be unique**.

### 1.4 Parameterized Queries (`?`) & The 1-Element Tuple `(x,)`
**Never** format user or agent strings into SQL with f-strings (`f"... '{user_input}'"`). Always use `?` placeholders and pass values as a tuple in the second argument to `.execute(...)`:
```python
# DANGEROUS — SQL Injection bug! If thread_id is "' OR '1'='1", the query logic breaks:
conn.execute(f"SELECT * FROM checkpoints WHERE thread_id = '{thread_id}'")

# SAFE — SQLite binds `thread_id` strictly as a literal data value:
conn.execute("SELECT * FROM checkpoints WHERE thread_id = ?", (thread_id,))
```
**Crucial Python syntax rule — the trailing comma in `(thread_id,)`:**
- `("ticket-901")` is **just a `str`** surrounded by grouping parentheses! Passing a `str` instead of a `tuple` to `.execute(sql, params)` makes SQLite treat each character (`'t'`, `'i'`, `'c'`, ...) as a separate parameter and raises `sqlite3.ProgrammingError: Incorrect number of bindings supplied`.
- `("ticket-901",)` (with the comma!) is a **1-element `tuple`**, which `.execute()` requires.

### 1.5 `INSERT OR REPLACE` (Idempotent Upserts)
If an agent retries step 2 or updates a user's `user_tier` from `"enterprise"` to `"vip"`, a plain `INSERT` would crash with `IntegrityError: UNIQUE constraint failed` because the primary key already exists.
SQLite's **`INSERT OR REPLACE`** handles both cases in one atomic statement:
```python
self._conn.execute(
    "INSERT OR REPLACE INTO checkpoints (thread_id, step, state_json) VALUES (?, ?, ?)",
    (thread_id, step, json.dumps(state)),
)
```
- If `(thread_id, step)` is new -> **inserts** a new row.
- If `(thread_id, step)` already exists -> **replaces** the old row cleanly.

### 1.6 Querying the Latest Row (`ORDER BY ... DESC LIMIT 1` & `.fetchone()`)
```python
row = self._conn.execute(
    "SELECT step, state_json FROM checkpoints WHERE thread_id = ? ORDER BY step DESC LIMIT 1",
    (thread_id,),
).fetchone()
```
- **`WHERE thread_id = ?`**: Filters rows to one specific conversation/workflow thread.
- **`ORDER BY step DESC`**: Sorts matching rows from largest `step` down to smallest (`ASC` would sort smallest-first).
- **`LIMIT 1`**: Stops after returning the single top row (the newest checkpoint).
- **`.fetchone()`**: Returns a `tuple` matching the `SELECT` columns—here `(2, '{"status": ...}')`—or **`None`** if no row exists for that `thread_id`.
- **`if row is None: return None`**: Uses `is None` (standard Python identity check for `None`) so callers get `None` instead of crashing on `row[0]`.

### 1.7 Serializing Python State with `json.dumps` & `json.loads`
SQLite tables store flat scalar values (`TEXT`, `INTEGER`, `REAL`), not nested Python dictionaries or lists. The standard pattern is:
1. **Before saving:** `json.dumps(state)` turns `{"status": "triaged", "observations": ["tier=enterprise"]}` into a JSON `str`.
2. **After loading:** `json.loads(row[1])` parses that JSON `str` back into a Python `dict`, and `dict(...)` ensures the return type matches `dict[str, object]`.

### 1.8 Type Hints & Class Syntax Used in Lesson 16
- **`class CheckpointStore:`**: Groups the database connection (`self._conn`) and its operations (`save`, `load_latest`, `close`) into one reusable object.
- **`def __init__(self, db_path: Path) -> None:`**: Constructor method called when you run `CheckpointStore(db_file)`. `self` refers to the specific instance (`store1` or `store2`). `-> None` means constructors do not return a value.
- **`state: dict[str, object]`**: Tells readers and type-checkers that `state` is a dictionary with `str` keys and arbitrary Python values (`object` is the base type of everything in Python).
- **`-> tuple[int, dict[str, object]] | None`**: A **union return type** using `|`: returns either a 2-tuple `(step, state_dict)` or `None`.
- **`Path(tmp) / "agent_checkpoints.db"`**: `pathlib.Path` overrides the `/` operator to join directory and file names safely across Windows (`\`) and Linux/macOS (`/`).

---

## Part 2: Agentic AI Concepts Explained Simply

### 2.1 Why Durable Checkpoints Matter in Production Agents
Without persistence, an AI agent's working memory evaporates the moment a Python process exits. Real-world enterprise agents need SQLite (or Postgres) checkpoints for three reasons:
1. **Multi-turn continuity across sessions:** A user asks a question on Monday, closes their laptop, and replies on Wednesday with the same `thread_id`. Reloading the latest checkpoint restores the full context immediately.
2. **Crash recovery without redoing expensive LLM/API calls:** If step 4 of a 5-step research workflow hits a network outage, restarting from checkpoint `step=3` skips repeating steps 1–3.
3. **Human-in-the-Loop (HITL) pause and resume:** When an agent needs manager approval before issuing a `$49` refund, it saves `{"status": "awaiting_approval", ...}` to SQLite and **exits RAM completely**. Hours later, when the manager clicks Approve, a fresh worker process loads the checkpoint from disk and continues from step 2.

### 2.2 The `CheckpointStore` Pattern (How Frameworks Like LangGraph Work)
Production frameworks such as **LangGraph** (`SqliteSaver`) use the exact architecture you build in `example_16.py`:
- Every workflow has a **`thread_id`** (e.g., `"ticket-901"`) and an incrementing **`step`** counter (`1, 2, 3...`).
- After each agent node finishes, the runtime calls `save(thread_id, step, state)` using `json.dumps(state)` and `INSERT OR REPLACE`.
- Keeping every `step` in `(thread_id, step)` gives you both **latest-state resume** (`ORDER BY step DESC LIMIT 1`) and **time-travel debugging** (inspecting what the agent believed at `step=1` before step `2` ran).

---

## Part 3: Line-by-Line Walkthrough of `example_16.py`

Open [example_16.py](example_16.py) and trace how both parts execute:

1. **Lines 13–16 (Imports):** Brings in `json` (dict <-> JSON text), `sqlite3` (database engine), `tempfile` (auto-cleaned temp directory), and `Path` (OS-safe file paths).
2. **Lines 19–46 (`CheckpointStore.__init__`):**
   - Line 30 opens `sqlite3.connect(db_path)` and stores the handle in `self._conn`.
   - Lines 34–44 enter `with self._conn:` and run `CREATE TABLE IF NOT EXISTS checkpoints (...)` with composite `PRIMARY KEY (thread_id, step)`.
3. **Lines 48–61 (`CheckpointStore.save`):**
   - Converts `state` to a JSON string via `json.dumps(state)` (line 60) and runs `INSERT OR REPLACE INTO checkpoints ... VALUES (?, ?, ?)` inside `with self._conn:` so the write commits atomically.
4. **Lines 63–79 (`CheckpointStore.load_latest`):**
   - Executes `SELECT step, state_json FROM checkpoints WHERE thread_id = ? ORDER BY step DESC LIMIT 1` with 1-item tuple `(thread_id,)` and chains `.fetchone()` (lines 72–75).
   - Lines 76–77 return `None` early if no checkpoint exists for that `thread_id`.
   - Line 79 unpacks `row[0]` as `int` and `row[1]` through `dict(json.loads(row[1]))`.
5. **Lines 81–83 (`CheckpointStore.close`):** Calls `self._conn.close()` to release the file lock.
6. **Lines 91–102 (`Part A — Simple SQLite Basics`):**
   - Connects to `":memory:"`, creates `notes (id INTEGER PRIMARY KEY, title TEXT)`, inserts `("Learn SQLite",)` (1-item tuple!), prints `Fetched row: (1, 'Learn SQLite')`, and calls `mem.close()`.
7. **Lines 107–125 (`Part B — Durable Agent Checkpoints`):**
   - Line 109 creates a temporary directory `tmp`; line 111 builds `db_file = Path(tmp) / "agent_checkpoints.db"`.
   - Lines 114–118 simulate **Process 1**: `store1` saves `step=1` (`"triaged"`) and `step=2` (`"awaiting_approval"`), then closes `store1`.
   - Lines 121–125 simulate **Process 2**: `store2` opens the same `db_file`, calls `load_latest("ticket-901")`, closes `store2`, and prints `(2, {'status': 'awaiting_approval', 'observations': ['tier=enterprise', 'refund=49']})`.

---

## Part 4: Step-by-Step Guide for `exercise_16.py`

Open [exercise_16.py](exercise_16.py). You will implement `SQLiteMemoryStore`, which stores per-thread key-value pairs (`(thread_id, key) -> value`) on disk.

1. **`__init__(self, db_path: Path) -> None`**
   - Open the connection: `self._conn = sqlite3.connect(db_path)`.
   - Inside `with self._conn:`, call `self._conn.execute(...)` to run:
     ```sql
     CREATE TABLE IF NOT EXISTS kv_memory (
         thread_id TEXT NOT NULL,
         key TEXT NOT NULL,
         value TEXT NOT NULL,
         PRIMARY KEY (thread_id, key)
     )
     ```
2. **`put(self, thread_id: str, key: str, value: str) -> None`**
   - Inside `with self._conn:`, execute `"INSERT OR REPLACE INTO kv_memory (thread_id, key, value) VALUES (?, ?, ?)"` with `(thread_id, key, value)`.
   - Why `INSERT OR REPLACE`? `run_checks()` calls `s1.put("t1", "user_tier", "enterprise")` followed by `s1.put("t1", "user_tier", "vip")`—it must overwrite cleanly!
3. **`get(self, thread_id: str, key: str) -> str | None`**
   - Run `row = self._conn.execute("SELECT value FROM kv_memory WHERE thread_id = ? AND key = ?", (thread_id, key)).fetchone()`.
   - Return `None` if `row is None`, otherwise `str(row[0])`.
4. **`close(self) -> None`**
   - Call `self._conn.close()`.
5. **What `run_checks()` verifies:**
   - Saves `"vip"` (overwriting `"enterprise"`) for `"t1"` and `"free"` for `"t2"`, closes `s1`, opens a fresh `s2` on the same `db` file, and asserts `"t1"` -> `"vip"`, `"t2"` -> `"free"`, and `"missing"` -> `None`.

Run both files to check your work:
```bash
python module_06_persistence_and_hybrid_rag/lessons/lesson_16_sqlite_checkpointing_and_memory/example_16.py
python module_06_persistence_and_hybrid_rag/lessons/lesson_16_sqlite_checkpointing_and_memory/exercise_16.py
```

---

## Common Pitfalls

1. **Building SQL strings with f-strings:** Writing `f"... WHERE thread_id = '{thread_id}'"` breaks on apostrophes and opens SQL injection bugs. Always use `?` placeholders.
2. **Forgetting the trailing comma in a 1-item tuple:** `("ticket-901")` evaluates to a `str`, NOT a `tuple`, causing `sqlite3.ProgrammingError`. Write `("ticket-901",)`.
3. **Assuming `with conn:` closes the connection:** Exiting `with conn:` only commits or rolls back the transaction. Leaving `conn` open on Windows causes `PermissionError` when temporary directories delete.
4. **Using plain `INSERT` instead of `INSERT OR REPLACE`:** Updating an existing `(thread_id, key)` or `(thread_id, step)` with `INSERT` raises `sqlite3.IntegrityError`.

### Quick Check Questions
1. Why is `("t1",)` valid for a 1-parameter SQLite query while `("t1")` fails? *(Answer: Without the trailing comma, `("t1")` is a plain `str`, so SQLite iterates over its individual characters instead of binding one string parameter.)*
2. Does exiting a `with conn:` block close the SQLite database connection? *(Answer: No—it only commits on success or rolls back on exception; you must call `conn.close()` explicitly.)*
3. Why does `checkpoints` use a composite `PRIMARY KEY (thread_id, step)` instead of just `thread_id`? *(Answer: One `thread_id` accumulates multiple sequential steps (`1, 2, 3...`), and pairing `(thread_id, step)` uniquely identifies each snapshot.)*
4. How does `INSERT OR REPLACE` simplify updating keys in `SQLiteMemoryStore`? *(Answer: It inserts new `(thread_id, key)` pairs and atomically replaces matching primary keys when values are updated.)*
5. Why does `CheckpointStore` store `state` with `json.dumps(state)` instead of inserting a Python `dict` directly? *(Answer: SQLite columns store scalar types like `TEXT`, so `json.dumps` converts nested Python dicts/lists into a portable JSON string that `json.loads` can reconstruct later.)*
