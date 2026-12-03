# Lesson 16: Core Python — `sqlite3` Checkpointing & Durable Agent Memory

---

## Part 1: Core Python — `sqlite3`, Parameterized SQL & Transactions

### What Is SQLite (`sqlite3`)?
Python ships with **`sqlite3`** built in—a fast, zero-setup SQL database stored inside a single file (like `agent_state.db`) or in memory (`":memory:"`). Unlike Python variables (which vanish when your script exits), SQLite data **persists on disk**.

```python
import sqlite3

with sqlite3.connect(":memory:") as conn:
    conn.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT)")
    conn.execute("INSERT INTO users (name) VALUES (?)", ("Asha",))
    row = conn.execute("SELECT id, name FROM users WHERE name = ?", ("Asha",)).fetchone()
    print(row)  # (1, 'Asha')
```

### Parameterized Queries (`?`) — Critical Security Rule!
**NEVER** build SQL strings with f-strings like `f"... WHERE name = '{user_input}'"`. That opens your app to **SQL Injection** attacks!
Always pass values via `?` placeholders as a tuple: `(value1, value2)`. Notice a 1-item tuple needs a trailing comma: `("Asha",)`.

### Transactions (`with conn:`)
Using `with sqlite3.connect(...) as conn:` automatically commits your changes when the block succeeds, and rolls back if an exception occurs.

---

## Part 2: Why This Matters in Agentic AI

Production agents often run multi-step workflows or pause for human approval. If a server restarts mid-run—or a user returns 3 hours later—in-memory `list` history is gone!
With **SQLite checkpointing** (the exact pattern behind LangGraph's `SqliteSaver`):
- Each session has a `thread_id` (e.g. `"incident-402"`).
- After each step, the agent serializes its state (`json.dumps(state)`) into a `checkpoints` table (`thread_id`, `step`, `state_json`).
- On resume, it queries the latest checkpoint (`ORDER BY step DESC LIMIT 1`) and picks up right where it left off!

---

## Part 3: Walkthrough of `example_16.py`

In [example_16.py](example_16.py):
1. **Part A (Simple Basics):** Creates an in-memory SQLite table, inserts rows safely using `?` placeholders, and reads them back.
2. **Part B (Durable Agent Checkpoint Store):**
   - `CheckpointStore` creates a `checkpoints` table inside a temporary `.db` file on disk.
   - Saves Step 1 and Step 2 for `thread_id="ticket-901"`, closes the connection, opens a **brand-new** `CheckpointStore` pointing to the same `.db` file, and resumes Step 2 cleanly!

---

## Part 4: Guide for `exercise_16.py`

Open [exercise_16.py](exercise_16.py) and implement `SQLiteMemoryStore`:
- `__init__(self, db_path)`: open `sqlite3.connect(db_path)` and create table `kv_memory (thread_id TEXT, key TEXT, value TEXT, PRIMARY KEY (thread_id, key))`.
- `put(self, thread_id, key, value)`: use `INSERT OR REPLACE INTO kv_memory (thread_id, key, value) VALUES (?, ?, ?)`.
- `get(self, thread_id, key)`: query `SELECT value FROM kv_memory WHERE thread_id = ? AND key = ?` and return `row[0]` if found, else `None`.

Run `example_16.py` and `exercise_16.py`:
```bash
python module_06_persistence_and_hybrid_rag/lessons/lesson_16_sqlite_checkpointing_and_memory/example_16.py
python module_06_persistence_and_hybrid_rag/lessons/lesson_16_sqlite_checkpointing_and_memory/exercise_16.py
```

---

## Common Pitfalls

1. **String interpolation in SQL (`f"SELECT ... '{x}'"`):** Vulnerable to SQL injection and breaks on quotes like `O'Reilly`. Always use `?` placeholders.
2. **Forgetting the comma in a 1-element tuple:** `("abc")` is just a string; `("abc",)` is a tuple!
3. **Forgetting to close DB connections on Windows before deleting temp directories:** Call `conn.close()` when done (remember `with conn:` commits/rolls back transactions, it does *not* close the connection!).

### Quick Check Questions
1. Why must SQL queries always use `?` placeholders instead of f-strings?
2. What does `with conn:` do in `sqlite3` (and what does it *not* do)?
3. How does storing `(thread_id, step, state_json)` enable crash recovery and HITL pause/resume?
