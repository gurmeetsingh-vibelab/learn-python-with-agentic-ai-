# Lesson 16: `sqlite3` Checkpointing & Durable Agent Memory

---

## Part 1: Core Python — `sqlite3`, Parameterized SQL, Transactions & Cleanup

### 1.1 Why Persistence Matters (RAM vs. Disk)
Every `list`, `dict`, and `@dataclass` you create in Python lives in **RAM**. The instant your script finishes—or your server restarts—all of it disappears.
Python's built-in **`sqlite3`** module stores relational tables directly in a single file on disk (e.g. `agent_state.db`) or in RAM (`":memory:"` for fast tests)—with zero database server setup!

### 1.2 Creating Tables, Inserting, Updating & Querying
```python
import sqlite3

conn = sqlite3.connect("demo.db")
with conn:   # Automatically commits on success, rolls back on exception!
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            tier TEXT NOT NULL
        )
    """)
    # INSERT OR REPLACE updates existing rows matching a PRIMARY KEY / UNIQUE column
    conn.execute(
        "INSERT OR REPLACE INTO users (email, tier) VALUES (?, ?)",
        ("alice@acme.io", "enterprise"),
    )

# Fetch one row -> tuple or None
row = conn.execute("SELECT tier FROM users WHERE email = ?", ("alice@acme.io",)).fetchone()
print(row[0] if row else None)   # 'enterprise'

# Fetch all matching rows -> list of tuples
all_rows = conn.execute("SELECT email, tier FROM users ORDER BY id ASC").fetchall()
conn.close()
```

### 1.3 Parameterized Queries (`?`) — Never Build SQL with F-Strings!
Look closely at why `?` placeholders are mandatory:
```python
# DANGEROUS (SQL Injection vulnerability!):
conn.execute(f"SELECT * FROM users WHERE email = '{user_input}'")

# SAFE (SQLite binds user_input strictly as a literal data value):
conn.execute("SELECT * FROM users WHERE email = ?", (user_input,))
```
If `user_input` is `"' OR '1'='1"`, an f-string breaks your query and exposes every user row; `?` treats the entire string harmlessly as a literal email value.
*(Remember: a 1-element tuple in Python needs a trailing comma: `(user_input,)`—without the comma, `(user_input)` is just a plain string and raises `ProgrammingError`!)*

### 1.4 Important `sqlite3` Subtlety: `with conn:` vs `conn.close()`
Unlike `with open(...)` which closes the file, **`with conn:` only commits or rolls back the SQL transaction—it does NOT close the database connection!** Always call `conn.close()` when your store is finished (especially on Windows, where open DB handles block deleting temp directories).

---

## Part 2: Why This Matters in Agentic AI

Long-running enterprise agents cannot keep state only in Python memory:
1. **Multi-turn continuity:** A user closes their browser tab and returns 2 days later on the same `thread_id`.
2. **Crash recovery:** If step 3 of a 5-step workflow restarts, the agent shouldn't repeat expensive steps 1 and 2.
3. **Human-in-the-Loop (HITL) pause/resume:** An agent pausing for manager sign-off saves its serialized state (`json.dumps(state)`) to SQLite and exits RAM completely—consuming zero resources while waiting!

### The `CheckpointStore` Pattern (Used by LangGraph's `SqliteSaver`)
- Table schema: `checkpoints (thread_id TEXT, step INTEGER, state_json TEXT, PRIMARY KEY (thread_id, step))`
- After every node executes, `save(thread_id, step, state)` writes a snapshot.
- On resume, `ORDER BY step DESC LIMIT 1` reloads the latest snapshot cleanly.

---

## Part 3: Walkthrough of `example_16.py`

In [example_16.py](example_16.py):
1. **Part A (`Simple sqlite3 Basics`):** Connects to `":memory:"`, creates a `notes` table, inserts `("Learn SQLite",)` safely with `?`, prints the fetched tuple, and closes the connection.
2. **Part B (`Durable Agent Checkpoints`):**
   - `CheckpointStore` creates the `checkpoints` table inside a real file (`agent_checkpoints.db`) on disk.
   - `store1` saves `step=1` and `step=2` for `"ticket-901"` and calls `store1.close()` (simulating Process 1 shutting down).
   - `store2` opens a brand-new connection to the same file, calls `load_latest("ticket-901")`, and recovers `(2, {'status': 'awaiting_approval', ...})` intact!

---

## Part 4: Guide for `exercise_16.py`

In [exercise_16.py](exercise_16.py), complete `SQLiteMemoryStore`:

1. **`__init__(self, db_path)`**
   - `self._conn = sqlite3.connect(db_path)`
   - Inside `with self._conn:`, execute `CREATE TABLE IF NOT EXISTS kv_memory (thread_id TEXT NOT NULL, key TEXT NOT NULL, value TEXT NOT NULL, PRIMARY KEY (thread_id, key))`.
2. **`put(self, thread_id, key, value)`**
   - Inside `with self._conn:`, run `"INSERT OR REPLACE INTO kv_memory (thread_id, key, value) VALUES (?, ?, ?)"` with `(thread_id, key, value)`.
3. **`get(self, thread_id, key)`**
   - Query `"SELECT value FROM kv_memory WHERE thread_id = ? AND key = ?"` with `(thread_id, key)` and call `.fetchone()`.
   - Return `str(row[0])` if `row is not None` else `None`.
4. **`close(self)`**
   - Call `self._conn.close()`.

Run both files:
```bash
python module_06_persistence_and_hybrid_rag/lessons/lesson_16_sqlite_checkpointing_and_memory/example_16.py
python module_06_persistence_and_hybrid_rag/lessons/lesson_16_sqlite_checkpointing_and_memory/exercise_16.py
```

---

## Common Pitfalls

1. **String formatting in SQL queries:** Always pass values via `(val1, val2)` + `?` placeholders, never f-strings.
2. **Missing trailing comma on 1-arg tuple:** `("ticket-1")` is a `str`, NOT a tuple—write `("ticket-1",)`.
3. **Forgetting `.close()`:** On Windows, leaving a `sqlite3` connection open causes `PermissionError` when cleaning up temporary directories.

### Quick Check Questions
1. Why is `("t1",)` valid for a 1-parameter SQLite query while `("t1")` fails? *(Answer: Without a comma, `("t1")` is a plain `str`, not a 1-element tuple.)*
2. Does exiting `with conn:` close the SQLite database connection? *(Answer: No—it only commits/rolls back the transaction; call `conn.close()` to close.)*
3. How does `INSERT OR REPLACE` simplify updating a `(thread_id, key)` memory store? *(Answer: It inserts new keys and overwrites existing matching primary keys in one atomic statement.)*
