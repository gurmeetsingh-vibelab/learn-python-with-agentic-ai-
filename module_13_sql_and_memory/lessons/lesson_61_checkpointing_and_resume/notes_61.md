# Lesson 61: Checkpointing & Crash Recovery

**Lesson Goal:** Serialize `AgentState` dataclasses to JSON inside SQLite using a composite `(session_id, step)` primary key, write idempotent checkpoints via `INSERT ... ON CONFLICT DO UPDATE`, and resume workflows cleanly after a crash.  
**Estimated Time:** 30–35 minutes  
**Prerequisites:** Modules 07 & 09 (`json`, `@dataclass`, `asdict`) & Lessons 59–60 (`sqlite3`, `?`, `with conn:`)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| **Checkpoint** | A saved snapshot of an agent's exact state after completing a step. | A video-game save point right before the boss room. | `save_checkpoint(conn, state)` |
| `dataclasses.asdict()` | Converts a dataclass instance (and nested fields) into a plain `dict`. | Packing a labeled toolbox into a flat shipping box. | `json.dumps(asdict(state))` |
| **Composite primary key** | A primary key spanning two columns together: `PRIMARY KEY (session_id, step)`. | A page number that is unique *within* each notebook. | `PRIMARY KEY (session_id, step)` |
| **Upsert** | "Insert if new; update if that key already exists" in one atomic SQL statement. | Overwriting your latest sticky note instead of piling up duplicates. | `ON CONFLICT(session_id, step) DO UPDATE ...` |
| `excluded.<col>` | Special SQLite alias pointing to the *new* row values during an upsert conflict. | The fresh replacement text you're about to write onto the card. | `state_json = excluded.state_json` |
| **Idempotent** | Running the same save twice produces the exact same database state (no duplicate rows). | Pressing the elevator button five times still calls one elevator. | `save_checkpoint(conn, s); save_checkpoint(conn, s)` |
| **Latest checkpoint query** | Reads the highest `step` saved for one `session_id`. | Opening your notebook to the very last written page. | `WHERE session_id = ? ORDER BY step DESC LIMIT 1` |

---

## Part 1: Core Python — Step by Step

### 1.1 Serializing a Dataclass to JSON (and Back)
`json.dumps()` cannot serialize a raw dataclass directly—convert it with `asdict()` first, then rebuild it with `cls(**json.loads(...))`:

```python
from dataclasses import asdict, dataclass, field
import json

@dataclass
class State:
    session_id: str
    step: int
    messages: list[str] = field(default_factory=list)

s = State("s1", 2, ["hi", "checked order"])
blob = json.dumps(asdict(s), sort_keys=True)
restored = State(**json.loads(blob))
print(blob)
print(restored == s)
```

**Exact output:**
```text
{"messages": ["hi", "checked order"], "session_id": "s1", "step": 2}
True
```

### 1.2 Composite Primary Key `(session_id, step)`
Using `PRIMARY KEY (session_id, step)` lets dozens of concurrent agent sessions store step `1`, `2`, `3` in the **same table** without colliding, while guaranteeing each `(session_id, step)` pair appears at most once.

### 1.3 Atomic Upsert (`INSERT ... ON CONFLICT DO UPDATE`)
If a worker retries step `2` after a network blip, a plain `INSERT` crashes with `IntegrityError`. Upsert overwrites the snapshot cleanly in one SQL statement:

```python
import sqlite3

conn = sqlite3.connect(":memory:")
with conn:
    conn.execute(
        "CREATE TABLE cp (sid TEXT, step INT, state TEXT, PRIMARY KEY (sid, step))"
    )
sql = """
INSERT INTO cp (sid, step, state) VALUES (?, ?, ?)
ON CONFLICT(sid, step) DO UPDATE SET state = excluded.state
"""
with conn:
    conn.execute(sql, ("s1", 2, '{"status": "running"}'))
    conn.execute(sql, ("s1", 2, '{"status": "completed"}'))

print(conn.execute("SELECT COUNT(*), state FROM cp").fetchone())
conn.close()
```

**Exact output:**
```text
(1, '{"status": "completed"}')
```

### 1.4 Loading the Latest Checkpoint to Resume
Sorting `ORDER BY step DESC LIMIT 1` fetches the highest completed step so the agent skips work it already finished:

```python
import sqlite3

conn = sqlite3.connect(":memory:")
with conn:
    conn.execute("CREATE TABLE cp (sid TEXT, step INT, PRIMARY KEY (sid, step))")
    conn.executemany("INSERT INTO cp VALUES (?, ?)", [("s1", 0), ("s1", 1), ("s1", 2), ("s2", 5)])

latest = conn.execute(
    "SELECT step FROM cp WHERE sid = ? ORDER BY step DESC LIMIT 1", ("s1",)
).fetchone()[0]
print("Resume s1 from step:", latest)
conn.close()
```

**Exact output:**
```text
Resume s1 from step: 2
```

---

## Part 2: Agentic AI Connection

Multi-turn agents call slow, expensive, or side-effectful tools (billing APIs, refund checks, LLM synthesis). Without checkpoints, a crash at step 3 forces the agent to **re-run steps 1 and 2 from scratch**—wasting tokens and risking duplicate side effects!

With SQLite checkpointing:
1. **Before work starts:** Check `load_latest_checkpoint(conn, session_id)`.
2. **If found:** Restore `AgentState` and resume at `state.step + 1`.
3. **After every step:** Upsert the updated `AgentState` JSON inside `with conn:`.
4. **On crash & restart:** Reconnect to the same `.db` file and pick up right where the agent left off.

```python
# Pseudocode loop matching example_61.py
# state = load_latest_checkpoint(conn, session_id) or AgentState(session_id, 0, "running")
# while state.step < len(steps):
#     state = execute_next_step(state)
#     save_checkpoint(conn, state)   # durable before moving on!
```

This is the exact pattern behind production durable agent runtimes (like LangGraph's SQLite checkpointer and Temporal workflows)—built here in ~40 lines of pure Python!

---

## Part 3: Line-by-Line Walkthrough of `example_61.py`

1. **`AgentState` (lines 18–39):** Dataclass holding `session_id`, `step`, `status`, `messages`, and `tool_outputs`, with explicit `to_json()` and `from_json()` helpers using `asdict()` and typed reconstruction.
2. **`init_checkpoints(conn)` (lines 42–54):** Creates `checkpoints` with `PRIMARY KEY (session_id, step)` and a `state_json` column.
3. **`save_checkpoint(conn, state)` (lines 57–69):** Executes `INSERT ... ON CONFLICT(session_id, step) DO UPDATE SET status = excluded.status, state_json = excluded.state_json` inside `with conn:`.
4. **`load_latest_checkpoint(conn, session_id)` (lines 72–85):** Queries `ORDER BY step DESC LIMIT 1` and returns `AgentState.from_json(...)` or `None`.
5. **`run_workflow(db_path, session_id, crash_at_step)` (lines 88–124):** Runs a 3-step support pipeline (`lookup_order` → `check_policy` → `draft_reply`). When `crash_at_step == 3`, it raises `RuntimeError` right after saving step 2. On Attempt 2, it reopens `agent_state.db`, resumes at step 2, and runs *only* step 3.
6. **`main()` (lines 127–156):** Uses `TemporaryDirectory()` to prove crash recovery across two separate calls, then upserts `(sess-42, 3)` again and verifies total row count stayed at `4` (steps 0, 1, 2, 3).

**Verified output from `example_61.py`:**
```text
=== Attempt 1: Crashes before step 3 ===
[start] session=sess-42 step=0
[saved] step=1 tool=lookup_order status=running
[saved] step=2 tool=check_policy status=running
[CRASH] Simulated crash before step 3!

=== Attempt 2: Restarts & Restumes from SQLite ===
[resume] session=sess-42 from step=2
[saved] step=3 tool=draft_reply status=completed

Final state: step=3, status=completed
Tool outputs: {'order_status': 'shipped', 'refund_window': '30_days', 'final_reply': 'Your shipped order is eligible for return.'}
Messages saved: 4

After upsert on (sess-42, 3): total checkpoints=4
Updated final_reply='Updated reply after review.'
```

---

## Part 4: Common Errors & Fixes

All four errors below were reproduced verbatim on Python 3.12.16 (SQLite 3.45.1):

### 1. Passing a dataclass directly to `json.dumps()`
```text
TypeError: Object of type S is not JSON serializable
```
**Fix:** Convert the dataclass to a dictionary first: `json.dumps(asdict(state))`.

### 2. Re-saving the same `(session_id, step)` with plain `INSERT`
```text
IntegrityError: UNIQUE constraint failed: cp.sid, cp.step
```
**Fix:** Add `ON CONFLICT(session_id, step) DO UPDATE SET state_json = excluded.state_json` so retries overwrite cleanly.

### 3. `ON CONFLICT(...)` columns don't match the table's primary key
```text
OperationalError: ON CONFLICT clause does not match any PRIMARY KEY or UNIQUE constraint
```
**Fix:** List the **exact** composite key columns inside `ON CONFLICT(session_id, step)`, not just `(session_id)`.

### 4. Corrupt or invalid JSON stored in `state_json`
```text
JSONDecodeError: Expecting property name enclosed in double quotes: line 1 column 2 (char 1)
```
**Fix:** Always serialize state with `json.dumps(...)` (never `str(dict)`) so double quotes and valid JSON syntax are guaranteed.

---

## Part 5: Quick Check Quiz & Mini Extension Challenge

1. **Why use `PRIMARY KEY (session_id, step)` instead of `PRIMARY KEY (step)`?**
   <details><summary>Show Answer</summary>So multiple sessions can each have steps 0, 1, 2 in the same table without colliding on step number.</details>

2. **What does the `excluded` prefix refer to inside `DO UPDATE SET ...`?**
   <details><summary>Show Answer</summary>The proposed new row values from the <code>INSERT</code> that triggered the primary-key conflict.</details>

3. **Why convert an `AgentState` dataclass with `asdict()` before calling `json.dumps()`?**
   <details><summary>Show Answer</summary><code>json.dumps()</code> raises <code>TypeError</code> on custom dataclass objects; <code>asdict()</code> converts them into standard JSON-serializable dicts/lists.</details>

4. **How do you query only the most recent checkpoint for one session?**
   <details><summary>Show Answer</summary><code>SELECT state_json FROM checkpoints WHERE session_id = ? ORDER BY step DESC LIMIT 1</code>.</details>

### Mini Extension Challenge
Add a `created_at REAL` timestamp column to `checkpoints` in `example_61.py` and write a helper `delete_old_checkpoints(conn, session_id, keep_last=2)` to prune intermediate steps once a session finishes!

---

## Run Commands

Run from the repository root (`learn-python-with-agentic-ai-`):

```bash
python3 module_13_sql_and_memory/lessons/lesson_61_checkpointing_and_resume/example_61.py
python3 module_13_sql_and_memory/lessons/lesson_61_checkpointing_and_resume/exercise_61.py
python3 module_13_sql_and_memory/lessons/lesson_61_checkpointing_and_resume/solution_61.py
```
