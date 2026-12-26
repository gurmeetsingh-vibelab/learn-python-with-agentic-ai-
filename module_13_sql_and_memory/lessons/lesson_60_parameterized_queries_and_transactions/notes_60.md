# Lesson 60: Parameterized Queries & Transactions

**Lesson Goal:** Stop SQL injection completely with `?` placeholders, insert batches efficiently with `executemany()`, guarantee all-or-nothing writes using `with conn:`, and handle `sqlite3.IntegrityError` cleanly.  
**Estimated Time:** 30–35 minutes  
**Prerequisites:** Lesson 59 (`sqlite3.connect`, CRUD, `row_factory`) & Module 07 (error handling)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| **SQL injection** | A critical bug where user/LLM text gets treated as SQL code instead of data. | Writing `"OR give me every locker"` on a name badge and the guard obeying it. | `f"WHERE email = '{user}'"` ❌ |
| `?` **placeholder** | Safe marker in SQL where SQLite binds a value strictly as data. | A locked fill-in-the-blank box that cannot change the form's rules. | `conn.execute("... WHERE email = ?", (email,))` ✅ |
| **Single-element tuple** | A 1-item tuple requiring a trailing comma `(val,)`. | Putting a single key on a keyring so Python knows it's a sequence. | `(email,)` (not `(email)`) |
| `conn.executemany(sql, seq)` | Runs one parameterized statement across many rows in one call. | Stamping 50 envelopes with the same template in one pass. | `conn.executemany("INSERT ... VALUES (?, ?)", rows)` |
| **Transaction** | A group of SQL writes that either *all* succeed or *all* undo together. | A bank transfer: debit and credit happen together, never half-way. | `with conn:` |
| `with conn:` | Context manager that auto-commits on success and auto-rolls back on exception. | An undo safety net wrapped around a batch of edits. | `with conn: conn.execute(...)` |
| `UNIQUE` / `CHECK` | Schema constraints rejecting duplicate keys or invalid values (e.g., negative balances). | A bouncer at the database door enforcing business rules. | `credits INTEGER CHECK (credits >= 0)` |
| `sqlite3.IntegrityError` | Exception raised when an insert/update breaks a `UNIQUE`, `NOT NULL`, `PRIMARY KEY`, or `CHECK` rule. | Alarm bell when a constraint blocks bad data. | `except sqlite3.IntegrityError:` |

---

## Part 1: Core Python — Step by Step

### 1.1 Why String / f-String SQL Is Dangerous
If you build SQL with an f-string like:

```python
sql = f"SELECT email FROM users WHERE email = '{user_input}'"
```

and an attacker (or prompt-injected LLM!) passes `"' OR '1'='1"`, SQLite executes:

```sql
SELECT email FROM users WHERE email = '' OR '1'='1'
```

Because `'1'='1'` is always true, **every row in the table leaks**.

### 1.2 Neutralizing Injection with `?` Placeholders
With `?`, SQLite parses the SQL structure *first* and plugs the tuple value in purely as literal text:

```python
import sqlite3

conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE users (email TEXT)")
conn.executemany("INSERT INTO users VALUES (?)", [("asha@acme.test",), ("ben@acme.test",)])

evil = "' OR '1'='1"
print("unsafe:", conn.execute(f"SELECT email FROM users WHERE email = '{evil}'").fetchall())
print("safe:  ", conn.execute("SELECT email FROM users WHERE email = ?", (evil,)).fetchall())
conn.close()
```

**Exact output:**
```text
unsafe: [('asha@acme.test',), ('ben@acme.test',)]
safe:   []
```

Always remember the trailing comma for a single parameter: `(evil,)`, not `(evil)`.

### 1.3 Bulk Inserts with `executemany()`
Instead of looping `conn.execute()` manually, pass a list of tuples to `executemany()` inside a transaction:

```python
import sqlite3

conn = sqlite3.connect(":memory:")
with conn:
    conn.execute("CREATE TABLE tags (name TEXT UNIQUE)")
    conn.executemany("INSERT INTO tags (name) VALUES (?)", [("billing",), ("urgent",), ("api",)])
print(conn.execute("SELECT COUNT(*) FROM tags").fetchone()[0])
conn.close()
```

**Exact output:**
```text
3
```

### 1.4 Atomic Commit & Rollback with `with conn:`
> **Important gotcha:** `with conn:` commits or rolls back the **transaction**—it does **not** close `conn`! You still call `conn.close()` when finished.

```python
import sqlite3

conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE wallet (id INT PRIMARY KEY, bal INT CHECK (bal >= 0))")
conn.executemany("INSERT INTO wallet VALUES (?, ?)", [(1, 50), (2, 10)])
conn.commit()

try:
    with conn:
        conn.execute("UPDATE wallet SET bal = bal + 100 WHERE id = 2")
        conn.execute("UPDATE wallet SET bal = bal - 100 WHERE id = 1")  # violates CHECK!
except sqlite3.IntegrityError as exc:
    print("rolled back:", exc)

print(conn.execute("SELECT id, bal FROM wallet ORDER BY id").fetchall())
conn.close()
```

**Exact output:**
```text
rolled back: CHECK constraint failed: bal >= 0
[(1, 50), (2, 10)]
```

Notice wallet `2` did **not** keep the extra `100` because the exception inside `with conn:` rolled back *both* updates automatically.

---

## Part 2: Agentic AI Connection

When an agent exposes a SQL lookup or credit-transfer tool to an LLM, **never trust tool arguments**—even if they came from your own prompt! Indirect prompt injection inside a support email or webpage can trick an LLM into emitting `"' OR '1'='1"` or `"; DROP TABLE tickets; --"`.

- **Parameterized `?` queries** guarantee untrusted LLM arguments can never rewrite SQL logic.
- **Database constraints (`UNIQUE`, `CHECK`)** act as deterministic guardrails that even a hallucinating model cannot bypass.
- **`with conn:` transactions** ensure multi-step tool actions (debit customer credits + record refund) never leave half-finished state on failure.

```python
import sqlite3

conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE tickets (id INT PRIMARY KEY, owner TEXT, secret TEXT)")
conn.execute("INSERT INTO tickets VALUES (1, 'asha', 'inv-99')")
conn.execute("INSERT INTO tickets VALUES (2, 'ben', 'inv-42')")

llm_arg = "asha' OR '1'='1"
rows = conn.execute("SELECT secret FROM tickets WHERE owner = ?", (llm_arg,)).fetchall()
print("Safe SQL tool returned:", rows)
conn.close()
```

**Exact output:**
```text
Safe SQL tool returned: []
```

---

## Part 3: Line-by-Line Walkthrough of `example_60.py`

1. **`setup_db()` (lines 14–36):** Creates `users` with `email TEXT UNIQUE NOT NULL` and `credits INTEGER NOT NULL CHECK (credits >= 0)`, then seeds 3 users via `executemany()` inside `with conn:`.
2. **`unsafe_lookup()` (lines 39–43):** Deliberately vulnerable f-string query demonstrating how `"' OR '1'='1"` dumps every user's email.
3. **`safe_lookup()` (lines 46–49):** Uses `?` and `(email,)` so the exact same payload matches zero rows.
4. **`transfer_credits()` (lines 52–63):** Wraps the sender debit and receiver credit inside `with conn:` so a constraint violation on either side rolls back both statements.
5. **`main()` (lines 66–99):** Runs the injection comparison, performs a valid 30-credit transfer, attempts an invalid 999-credit overdraft and a duplicate email insert, catches both `sqlite3.IntegrityError`s, and prints the unchanged balances.

**Verified output from `example_60.py`:**
```text
=== SQL Injection Comparison ===
Input: "' OR '1'='1"
Unsafe f-string lookup leaked: ['asha@acme.test', 'ben@acme.test', 'cleo@acme.test']
Safe '?' lookup returned:      []

=== Atomic Transaction: Valid Transfer (30 credits) ===
  asha@acme.test: 70
  ben@acme.test: 50
  cleo@acme.test: 500

=== Atomic Rollback: Overdraft & Duplicate Email ===
Caught IntegrityError (rolled back): CHECK constraint failed: credits >= 0
Caught duplicate email IntegrityError: UNIQUE constraint failed: users.email

Final balances unchanged after failed transactions:
  asha@acme.test: 70
  ben@acme.test: 50
  cleo@acme.test: 500
```

---

## Part 4: Common Errors & Fixes

All four errors below were reproduced verbatim on Python 3.12.16 (SQLite 3.45.1):

### 1. Forgetting the trailing comma in a 1-element tuple
```text
ProgrammingError: Incorrect number of bindings supplied. The current statement uses 1, and there are 4 supplied.
```
**Fix:** Write `(email,)` instead of `(email)`—without the comma, Python passes the 4-character string `"Asha"` as 4 separate bindings!

### 2. Mismatched `?` count and tuple length
```text
ProgrammingError: Incorrect number of bindings supplied. The current statement uses 2, and there are 1 supplied.
```
**Fix:** Count your `?` placeholders and make sure the parameter tuple has the exact same length.

### 3. Inserting a duplicate `UNIQUE` or `PRIMARY KEY` value
```text
IntegrityError: UNIQUE constraint failed: u.email
```
**Fix:** Catch `sqlite3.IntegrityError` to return a friendly error, or use an upsert (`ON CONFLICT ... DO UPDATE`, Lesson 61).

### 4. Violating a `CHECK` constraint (e.g., negative balance)
```text
IntegrityError: CHECK constraint failed: bal >= 0
```
**Fix:** Wrap multi-step updates in `with conn:` so the database automatically rolls back, then catch `sqlite3.IntegrityError` and report the failure.

---

## Part 5: Quick Check Quiz & Mini Extension Challenge

1. **Why can't `"' OR '1'='1"` bypass a `?` parameterized query?**
   <details><summary>Show Answer</summary>SQLite compiles the SQL query structure before binding parameters, so the input is always treated strictly as literal data—never executable SQL syntax.</details>

2. **What bug occurs when you write `conn.execute("... WHERE name = ?", ("Asha"))`?**
   <details><summary>Show Answer</summary>Without a trailing comma, <code>("Asha")</code> is just a string, so SQLite counts 4 character bindings instead of 1. Fix it with <code>("Asha",)</code>.</details>

3. **Does exiting a `with conn:` block close the SQLite connection?**
   <details><summary>Show Answer</summary>No! <code>with conn:</code> only commits (on success) or rolls back (on exception) the current transaction. You still call <code>conn.close()</code> when done.</details>

4. **When is `sqlite3.IntegrityError` raised?**
   <details><summary>Show Answer</summary>Whenever a write violates a schema constraint such as <code>UNIQUE</code>, <code>PRIMARY KEY</code>, <code>NOT NULL</code>, or <code>CHECK</code>.</details>

### Mini Extension Challenge
Add a `transfer_audit` table to `example_60.py` and insert an audit row inside `transfer_credits()`'s `with conn:` block. Confirm that failed transfers leave **zero** stray audit rows behind!

---

## Run Commands

Run from the repository root (`learn-python-with-agentic-ai-`):

```bash
python3 module_13_sql_and_memory/lessons/lesson_60_parameterized_queries_and_transactions/example_60.py
python3 module_13_sql_and_memory/lessons/lesson_60_parameterized_queries_and_transactions/exercise_60.py
python3 module_13_sql_and_memory/lessons/lesson_60_parameterized_queries_and_transactions/solution_60.py
```
