# Lesson 59: SQL Basics with `sqlite3`

**Lesson Goal:** Store, query, update, and delete structured agent data durably using Python's built-in `sqlite3` module (`:memory:` and temporary `.db` files) with `row_factory = sqlite3.Row`.  
**Estimated Time:** 30–35 minutes  
**Prerequisites:** Modules 01–12 (dictionaries, functions, `with` context managers, `pathlib.Path`, `tempfile`)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| `sqlite3` | Python's built-in SQL database library (zero installs). | A filing cabinet that lives inside a single `.db` file. | `import sqlite3` |
| `sqlite3.connect(":memory:")` | Opens a fast, temporary database in RAM that disappears when closed. | Writing notes on a whiteboard for a single test run. | `conn = sqlite3.connect(":memory:")` |
| `tempfile.TemporaryDirectory()` | Creates a real folder on disk and deletes it automatically when the `with` block exits. | Renting a locker for one demo that empties itself afterward. | `with tempfile.TemporaryDirectory() as d:` |
| `CREATE TABLE IF NOT EXISTS` | Defines a table's columns and types only if it does not already exist. | Printing a blank spreadsheet tab once if it's missing. | `conn.execute("CREATE TABLE IF NOT EXISTS ...")` |
| **Primary key** | Unique ID column identifying each row (`INTEGER PRIMARY KEY AUTOINCREMENT`). | A ticket number stamped on every support request. | `id INTEGER PRIMARY KEY AUTOINCREMENT` |
| `INSERT` / `SELECT` / `UPDATE` / `DELETE` | The four CRUD operations: create, read, edit, and remove rows. | Adding, finding, editing, and shredding rows in a ledger. | `conn.execute("DELETE FROM tickets WHERE id = ?", (1,))` |
| `WHERE` / `ORDER BY` / `LIMIT` | SQL clauses that filter, sort, and cap how many rows come back. | "Show only open rows, highest priority first, top 2." | `WHERE status='open' ORDER BY priority ASC LIMIT 2` |
| `conn.commit()` | Permanently saves pending writes to the database file. | Clicking **Save** so a restart doesn't lose changes. | `conn.commit()` |
| `conn.row_factory = sqlite3.Row` | Makes fetched rows behave like dicts (access columns by name, not index). | Labeling columns `row["customer"]` instead of counting `row[1]`. | `conn.row_factory = sqlite3.Row` |
| `cur.lastrowid` / `cur.rowcount` | ID of the row just inserted / count of rows updated or deleted. | Receipt number / "3 items crossed off." | `return int(cur.lastrowid)` |

---

## Part 1: Core Python — Step by Step

### 1.1 Connecting to `:memory:` vs. a File on Disk
Use `:memory:` for fast unit tests and real file paths (or `TemporaryDirectory()` in demos) when data must survive closing and reopening the connection:

```python
import sqlite3

conn = sqlite3.connect(":memory:")
conn.row_factory = sqlite3.Row
conn.execute(
    "CREATE TABLE tickets (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL)"
)
cur = conn.execute("INSERT INTO tickets (title) VALUES (?)", ("Reset MFA",))
conn.commit()
print(cur.lastrowid, dict(conn.execute("SELECT * FROM tickets").fetchone()))
conn.close()
```

**Exact output:**
```text
1 {'id': 1, 'title': 'Reset MFA'}
```

### 1.2 Reading Rows by Name with `sqlite3.Row`
Without `row_factory`, `fetchone()` returns a plain tuple like `(1, 'Reset MFA')`, forcing fragile numeric indexes (`row[1]`). Setting `conn.row_factory = sqlite3.Row` unlocks both name access (`row["title"]`) and one-line dictionary conversion (`dict(row)`).

### 1.3 Filtering, Sorting, and Capping Results (`WHERE`, `ORDER BY`, `LIMIT`)
```python
import sqlite3

conn = sqlite3.connect(":memory:")
conn.row_factory = sqlite3.Row
conn.execute("CREATE TABLE t (id INTEGER PRIMARY KEY, priority INTEGER, status TEXT)")
conn.executemany(
    "INSERT INTO t (priority, status) VALUES (?, ?)",
    [(3, "open"), (1, "closed"), (2, "open"), (1, "open")],
)
rows = conn.execute(
    "SELECT id, priority FROM t WHERE status = 'open' ORDER BY priority ASC LIMIT 2"
).fetchall()
print([dict(r) for r in rows])
conn.close()
```

**Exact output:**
```text
[{'id': 4, 'priority': 1}, {'id': 3, 'priority': 2}]
```

### 1.4 `UPDATE`, `DELETE`, and Checking `rowcount`
Always include a `WHERE` clause on `UPDATE` and `DELETE`—without it, SQLite modifies or deletes **every** row in the table. Inspect `cur.rowcount` to verify whether a row actually matched:

```python
import sqlite3

conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE t (id INTEGER PRIMARY KEY, status TEXT)")
conn.execute("INSERT INTO t (status) VALUES ('open')")
print("updated existing:", conn.execute("UPDATE t SET status='closed' WHERE id=1").rowcount)
print("updated missing: ", conn.execute("UPDATE t SET status='closed' WHERE id=99").rowcount)
print("deleted closed:  ", conn.execute("DELETE FROM t WHERE status='closed'").rowcount)
conn.close()
```

**Exact output:**
```text
updated existing: 1
updated missing:  0
deleted closed:   1
```

### 1.5 Multi-Statement Setup with `executescript()`
`conn.execute(...)` accepts **one** SQL statement at a time. When initializing multiple tables together, use `conn.executescript(...)` (which runs multiple semicolon-separated statements in one call).

---

## Part 2: Agentic AI Connection

Python lists and dicts vanish the instant an agent process restarts, crashes, or scales to a second worker. Storing structured state in SQLite gives your agent:

1. **Durable Tickets & Work Queues:** Query the top urgent items (`WHERE status='open' ORDER BY priority ASC LIMIT 2`) so the agent always tackles the highest-impact request first.
2. **Audit Logs (`agent_logs`):** Record every `session_id`, `action`, and `detail` so engineers can debug why an agent refunded a charge or escalated a ticket days later.
3. **Real Disk Persistence:** Closing and reopening the same `.db` file returns the exact same tickets and counts—zero lost work.

```python
import sqlite3

conn = sqlite3.connect(":memory:")
conn.row_factory = sqlite3.Row
conn.execute("CREATE TABLE agent_logs (session_id TEXT, action TEXT, detail TEXT)")
conn.execute(
    "INSERT INTO agent_logs VALUES (?, ?, ?)",
    ("sess-101", "triage", "Classified Asha as billing priority=1"),
)
row = conn.execute("SELECT action, detail FROM agent_logs WHERE session_id='sess-101'").fetchone()
print(f"[{row['action']}] {row['detail']}")
conn.close()
```

**Exact output:**
```text
[triage] Classified Asha as billing priority=1
```

---

## Part 3: Line-by-Line Walkthrough of `example_59.py`

1. **`init_schema(conn)` (lines 16–36):** Uses `conn.executescript(...)` with `CREATE TABLE IF NOT EXISTS` to define `tickets` (with `status TEXT NOT NULL DEFAULT 'open'`) and `agent_logs`.
2. **`seed_data(conn)` (lines 39–58):** Inserts 4 tickets and 3 log entries using `conn.executemany(...)` and `?` placeholders, then calls `conn.commit()`.
3. **`TemporaryDirectory` & `row_factory` (lines 63–66):** Opens a real file `support.db` inside a temp folder (so zero `.db` files linger in the repo) and sets `conn.row_factory = sqlite3.Row`.
4. **Filtered Query (lines 71–85):** Runs `SELECT ... WHERE status = ? AND priority = ? ORDER BY id ASC LIMIT 2` to pull the top 2 open priority-1 tickets and prints them by column name.
5. **`UPDATE` & `DELETE` (lines 88–94):** Marks Asha's ticket `resolved`, deletes Cleo's ticket, and commits.
6. **Durability Check (lines 118–123):** Closes `conn`, reopens `support.db` from disk with a brand-new connection, and verifies all 3 remaining tickets persisted.

**Verified output from `example_59.py`:**
```text
=== Top 2 Open Priority-1 Tickets ===
#1 [open] P1 Asha: Billing double charge
#4 [open] P1 Dev: API 429 rate limit

=== Remaining Tickets (Ordered by Priority, then ID) ===
{'id': 1, 'customer': 'Asha', 'topic': 'Billing double charge', 'priority': 1, 'status': 'resolved'}
{'id': 4, 'customer': 'Dev', 'topic': 'API 429 rate limit', 'priority': 1, 'status': 'open'}
{'id': 2, 'customer': 'Ben', 'topic': 'Reset MFA device', 'priority': 2, 'status': 'open'}

=== Agent Logs for sess-101 ===
- triage: Classified Asha as billing priority=1
- lookup: Found duplicate charge #CH-88

Reopened support.db: 3 tickets persisted on disk.
```

---

## Part 4: Common Errors & Fixes

All four errors below were reproduced verbatim on Python 3.12.16 (SQLite 3.45.1):

### 1. Querying a table before creating it
```text
OperationalError: no such table: tickets
```
**Fix:** Run `CREATE TABLE IF NOT EXISTS tickets (...)` during database initialization before any `SELECT`/`INSERT`.

### 2. Indexing a row by column name without `row_factory`
```text
TypeError: tuple indices must be integers or slices, not str
```
**Fix:** Set `conn.row_factory = sqlite3.Row` immediately after calling `sqlite3.connect(...)`.

### 3. Passing multiple SQL statements to `execute()`
```text
ProgrammingError: You can only execute one statement at a time.
```
**Fix:** Call `conn.executescript(...)` when running multiple semicolon-separated statements, or run one `conn.execute(...)` per statement.

### 4. Reusing a connection after closing it
```text
ProgrammingError: Cannot operate on a closed database.
```
**Fix:** Only run queries while the connection is open (use `try ... finally: conn.close()`), or open a fresh connection to the file path.

---

## Part 5: Quick Check Quiz & Mini Extension Challenge

1. **When should you use `sqlite3.connect(":memory:")` instead of a file path?**
   <details><summary>Show Answer</summary>For fast, isolated tests and throwaway experiments where data does not need to survive after the connection closes.</details>

2. **What does `conn.row_factory = sqlite3.Row` change?**
   <details><summary>Show Answer</summary>It lets you access columns by name (<code>row["customer"]</code>) and convert rows cleanly via <code>dict(row)</code> instead of using fragile integer tuple indices.</details>

3. **Why should `UPDATE` and `DELETE` almost always include a `WHERE` clause?**
   <details><summary>Show Answer</summary>Without <code>WHERE</code>, SQLite updates or deletes every single row in the table.</details>

4. **Which method lets you run two `CREATE TABLE` statements in a single call?**
   <details><summary>Show Answer</summary><code>conn.executescript(...)</code> (<code>conn.execute(...)</code> only allows one SQL statement per call).</details>

5. **How do you confirm whether an `UPDATE` actually matched a row?**
   <details><summary>Show Answer</summary>Check <code>cursor.rowcount</code> (it returns <code>0</code> if no row matched the <code>WHERE</code> condition).</details>

### Mini Extension Challenge
Add an `agent_logs` summary query to `example_59.py` using `GROUP BY session_id` and `COUNT(*)` to print how many actions the agent performed per session.

---

## Run Commands

Run from the repository root (`learn-python-with-agentic-ai-`):

```bash
python3 module_13_sql_and_memory/lessons/lesson_59_sql_basics_with_sqlite3/example_59.py
python3 module_13_sql_and_memory/lessons/lesson_59_sql_basics_with_sqlite3/exercise_59.py
python3 module_13_sql_and_memory/lessons/lesson_59_sql_basics_with_sqlite3/solution_59.py
```
