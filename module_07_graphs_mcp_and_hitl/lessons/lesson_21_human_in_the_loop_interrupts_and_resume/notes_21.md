# Lesson 21: Human-in-the-Loop (HITL) Interrupts & Resume

In Lesson 20, you attached `risk="low"` and `risk="high"` metadata to MCP tools. Why does that matter? Because in real organizations, an autonomous agent can freely read logs or query metrics (`risk="low"`), **but it must never restart a production service, issue a $250 refund, or drop a cache (`risk="high"`) without explicit human approval.**

In this lesson, you will learn how to pause an agent mid-workflow, persist a durable **HITL snapshot** to SQLite, resume cleanly hours later (even in a brand-new server process!) when a human approves or rejects, and block duplicate approval clicks with an **idempotency guard**.

---

## Glossary: Key Terms Used in This Lesson (With Explanations & Examples)

| Term | Plain-English Explanation | Concrete Example |
| :--- | :--- | :--- |
| HITL Snapshot | A persisted dictionary/row capturing prior observations, status, and the exact `pending_action` needed to resume without redoing earlier steps. | `{"tool": "restart_service", "args": {...}, "diagnosis": ...}` |
| Idempotency Guard | A state check run before executing a side effect so repeating the same approval request cannot execute the risky action twice. | `if status != "PAUSED_FOR_APPROVAL": raise RuntimeError(...)` |
| `KeyError` vs. `RuntimeError` | `KeyError` means the requested `thread_id` or `request_id` does not exist; `RuntimeError` means it exists, but its current state forbids this transition. | `if row is None: raise KeyError(...)` vs. `raise RuntimeError(...)` |
| Finite State Machine | A workflow modeled as explicit named states (`PAUSED_FOR_APPROVAL`, `COMPLETED`, `REJECTED`) with strictly allowed transitions between them. | `PAUSED_FOR_APPROVAL` -> `COMPLETED` or `REJECTED` |
| `sqlite3.connect(db_path)` | Opens (or creates) a SQLite database file on disk and returns a `Connection` object for running SQL statements. | `self._conn = sqlite3.connect(db_path)` |
| `with self._conn:` Transaction | A context manager on a SQLite connection that commits changes on clean exit and rolls back on exception—it does **not** close the connection. | `with self._conn: self._conn.execute("UPDATE ...")` |
| `CREATE TABLE IF NOT EXISTS` | SQL statement that creates a table on first run and safely does nothing if the table already exists. | `CREATE TABLE IF NOT EXISTS hitl_threads (...)` |
| `PRIMARY KEY` & `INSERT OR REPLACE` | `PRIMARY KEY` enforces unique IDs per row; `INSERT OR REPLACE` inserts a new row or overwrites an existing row with the same primary key. | `"INSERT OR REPLACE INTO hitl_threads (...) VALUES (?, ?, ?, ?)"` |
| `?` Parameterized SQL & `(x,)` | `?` placeholders bind Python values safely (preventing SQL injection); a 1-item tuple requires a trailing comma `(thread_id,)`. | `execute("SELECT ... WHERE thread_id = ?", (thread_id,))` |
| `.fetchone()` | Fetches the next matching row from a SQLite `SELECT` query as a tuple, or returns `None` if no row matched. | `row = self._conn.execute(...).fetchone()` |
| `json.dumps` / `json.loads` | Converts a nested Python `dict` into a JSON string for storage in a SQLite `TEXT` column (`dumps`) and parses it back on resume (`loads`). | `json.dumps(pending)` / `json.loads(pending_json)` |
| `tempfile.TemporaryDirectory()` | A context manager that creates an isolated temporary folder on disk and automatically deletes it when the `with` block exits. | `with tempfile.TemporaryDirectory() as tmp:` |
| `pathlib.Path` (`/` Operator) | Cross-platform object representing filesystem paths; `/` joins directory and filename segments cleanly on Windows, macOS, and Linux. | `Path(tmp) / "hitl.db"` |
| `dict(args)` Defensive Copy | Creates a shallow copy of an incoming dictionary so later mutations by the caller cannot silently alter the stored record. | `"args": dict(args)` |
| Ternary Expression (`a if cond else b`) | A compact one-line conditional expression that picks `a` when `cond` is truthy or `b` otherwise. | `record["status"] = "APPROVED" if approved else "REJECTED"` |
| `interrupt_before` | LangGraph's built-in HITL hook that pauses execution right before a high-risk node and saves state to a checkpointer. | Equivalent to `HITLWorkflow.start(...)` pausing before execution |

---

## Part 1: Core Python — Every Concept & Syntax Used in Lesson 21

### 1.1 Why Synchronous `input()` Fails in Real Agent Systems
In a toy terminal script, asking a human for confirmation looks like:
```python
choice = input("Restart checkout-api? (y/n): ")
```
In production web backends, Slack bots, or background workers, `input()` breaks completely:
- Approvals might arrive **minutes or hours later**—often handled by a completely different server process or container!
- Blocking a thread in RAM freezes HTTP workers and loses all diagnosis progress the moment a server restarts or redeploys.

Instead, we store a **snapshot** in a database (`SQLite`), return immediately, and let a separate `resume()` call pick up later.

### 1.2 SQLite Connections, `with self._conn:` Transactions, and `.close()`
Python ships with `sqlite3` in the standard library—no external database server required. Notice the critical distinction between **transactions** and **connection lifetime**:

```python
self._conn = sqlite3.connect(db_path)

with self._conn:
    self._conn.execute(
        "UPDATE hitl_threads SET status = ? WHERE thread_id = ?",
        ("COMPLETED", "inc-101"),
    )

# Still open! You can run more queries, then close explicitly when done:
self._conn.close()
```

- **`with self._conn:`** manages a **transaction**, NOT the connection itself. If the indented block succeeds, SQLite runs `COMMIT`; if an exception occurs, SQLite runs `ROLLBACK` so partial writes never corrupt your database.
- **`self._conn.close()`** actually closes the database file handle. On Windows especially, closing the connection before exiting `TemporaryDirectory()` is essential so the OS releases the file lock and can delete the temp folder cleanly.

### 1.3 Parameterized Queries (`?`) and the 1-Item Tuple Trap `(thread_id,)`
Never build SQL strings with f-strings like `f"... WHERE thread_id = '{thread_id}'"`. Always pass `?` placeholders and a tuple of parameters as the second argument to `.execute(...)`:

```python
row = self._conn.execute(
    "SELECT status, pending_action_json FROM hitl_threads WHERE thread_id = ?",
    (thread_id,),
).fetchone()
```

Look closely at **`(thread_id,)`**:
- In Python, `("inc-101")` without a comma is just a grouped string (`str`), NOT a tuple!
- Adding the trailing comma `(thread_id,)` creates a **1-element tuple** (`tuple[str]`), which `sqlite3` requires for parameter binding.
- **`.fetchone()`** returns either `None` (no row matched) or a tuple of column values matching the `SELECT` list, which we unpack explicitly:
  `status, pending_json = str(row[0]), str(row[1])`.

### 1.4 Storing Structured Dicts in SQLite via `json.dumps` & `json.loads`
SQLite columns store scalar types (`TEXT`, `INTEGER`, `REAL`, `BLOB`), not Python `dict` objects. To persist `pending = {"tool": "restart_service", "args": {"service": "checkout-api"}, "diagnosis": ...}` inside a `TEXT` column:
1. On `start()`: `json.dumps(pending)` turns the nested dict into a JSON string before `INSERT OR REPLACE`.
2. On `resume()`: `json.loads(pending_json)` reconstructs the exact Python dict so `pending["args"]["service"]` works immediately.

### 1.5 `KeyError` vs. `RuntimeError` and Idempotency Guards
Notice how `resume()` checks two different failure conditions with two distinct built-in exception types:

```python
if row is None:
    raise KeyError(f"Unknown thread '{thread_id}'")

status, pending_json = str(row[0]), str(row[1])
if status != "PAUSED_FOR_APPROVAL":
    raise RuntimeError(f"Idempotency guard: thread '{thread_id}' already resolved ({status})")
```

- **`KeyError`**: The requested `thread_id` was never created (a lookup miss—bad identifier).
- **`RuntimeError`**: The `thread_id` *does* exist, and we intentionally refuse to run it because its current state is already `"COMPLETED"` or `"REJECTED"`. That one `if` check is an **idempotency guard**—it makes double-clicks in a Slack UI or retried HTTP webhooks completely safe.

### 1.6 `tempfile.TemporaryDirectory()`, `pathlib.Path`, and `try / except`
In `main()`, `example_21.py` creates a throwaway SQLite file cleanly across any operating system:

```python
with tempfile.TemporaryDirectory() as tmp:
    wf = HITLWorkflow(Path(tmp) / "hitl.db")
    ...
    try:
        wf.resume("inc-101", approved=True, reviewer="oncall-alice")
    except RuntimeError as err:
        print("Duplicate click blocked:", err)
    ...
    wf.close()
```

- **`Path(tmp) / "hitl.db"`**: `pathlib.Path` overloads the `/` operator to join path segments safely without worrying about `\` vs `/` on Windows vs Linux.
- **`with tempfile.TemporaryDirectory() as tmp:`**: Guarantees the temporary folder is deleted once the block ends.
- **`except RuntimeError as err:`**: Catches the expected idempotency error, binds the exception object to `err`, and prints it cleanly instead of crashing the demo.

### 1.7 Ternary Conditional Expression & Defensive Copy (`dict(args)`)
In `exercise_21.py`, two compact idioms appear:
- **Ternary conditional expression:** `record["status"] = "APPROVED" if approved else "REJECTED"` picks one of two strings inline based on the boolean `approved`.
- **Defensive copy:** `"args": dict(args)` stores a fresh shallow copy of `args` rather than aliasing the caller's dictionary reference.

---

## Part 2: Agentic AI Concepts Explained Simply

### 2.1 Risk-Tiered Autonomy & Durable Pause/Resume
Enterprise AI deployments balance speed with safety by classifying tools into risk tiers:
- **Low-risk / read-only tools** (`read_logs`, `read_metrics`, `lookup_order`): Execute automatically so the agent gathers all diagnosis evidence fast.
- **High-risk / state-mutating tools** (`restart_service`, `issue_refund`, `delete_rows`): Trigger an **HITL Interrupt** before execution.

```text
[start()] ──▶ runs read-only diagnosis ──▶ saves snapshot ("PAUSED_FOR_APPROVAL") to SQLite
                                                │
           ┌────────────────────────────────────┴────────────────────────────────────┐
           ▼ (Human clicks Approve)                                                  ▼ (Human clicks Reject)
  resume(approved=True, reviewer)                                           resume(approved=False, reviewer)
           │                                                                         │
           ▼                                                                         ▼
  Executes pending tool ──▶ "COMPLETED"                                    Skips tool ──▶ "REJECTED"
           │
           └──▶ Second resume() click? Blocked by Idempotency Guard (RuntimeError)!
```

### 2.2 Why Snapshots + Audit Attribution Matter
1. **Zero wasted tokens or repeated reads:** Because `diagnosis` and `pending_action` are saved in `pending_action_json`, resuming jumps straight to executing (or skipping) the proposed action without re-running LLM reasoning or diagnostic tool calls.
2. **Auditability (`reviewer`):** Recording who approved or rejected (`"oncall-alice"`, `"oncall-bob"`) answers the compliance question: *"Who authorized this production change?"*
3. **Production mapping to LangGraph:** In LangGraph, passing `interrupt_before=["execute_tool"]` alongside a SQLite checkpointer works the same way—the graph pauses right before the sensitive node, persists state under a `thread_id`, and resumes when invoked again with the same `thread_id`.

### 2.3 Runnable Examples in Action

**Example 1: Cross-Process Durable Pause & Resume (`wf1` Closes, `wf2` Resumes)**
```python
import tempfile
from pathlib import Path
from example_21 import HITLWorkflow

with tempfile.TemporaryDirectory() as tmp:
    db_path = Path(tmp) / "hitl.db"

    # Process 1: Agent diagnoses and pauses before high-risk restart
    wf1 = HITLWorkflow(db_path)
    paused = wf1.start("inc-205", "payments-api")
    print("Process 1 paused:", paused["status"], "| tool:", paused["pending_action"]["tool"])
    wf1.close()

    # Process 2: Hours later, a separate worker resumes from SQLite
    wf2 = HITLWorkflow(db_path)
    resumed = wf2.resume("inc-205", approved=True, reviewer="sre-maya")
    print("Process 2 resumed:", resumed)
    wf2.close()
```
Output:
```text
Process 1 paused: PAUSED_FOR_APPROVAL | tool: restart_service
Process 2 resumed: {'thread_id': 'inc-205', 'status': 'COMPLETED', 'result': 'Approved by sre-maya -> Executed restart_service(payments-api).'}
```

**Example 2: Idempotency Guard (`RuntimeError`) vs. Unknown Thread (`KeyError`)**
```python
    # Continuing inside `with tempfile.TemporaryDirectory() as tmp:` with `wf2` still open:
    try:
        wf2.resume("inc-205", approved=True, reviewer="sre-maya")
    except RuntimeError as err:
        print("Duplicate blocked:", err)

    try:
        wf2.resume("missing-id", approved=True, reviewer="sre-maya")
    except KeyError as err:
        print("Missing ID error :", err)
```
Output:
```text
Duplicate blocked: Idempotency guard: thread 'inc-205' already resolved (COMPLETED)
Missing ID error : "Unknown thread 'missing-id'"
```

---

## Practice: Run the Example & Exercise

Run the worked example first to see SQLite pause/resume, rejection, and duplicate-click protection in action, then complete `HITLGate` in the exercise file until all 4 checks pass:

```bash
python module_07_graphs_mcp_and_hitl/lessons/lesson_21_human_in_the_loop_interrupts_and_resume/example_21.py
python module_07_graphs_mcp_and_hitl/lessons/lesson_21_human_in_the_loop_interrupts_and_resume/exercise_21.py
```

---

## Common Pitfalls

1. **Omitting the trailing comma in a 1-item SQL parameter tuple:** Writing `(thread_id)` instead of `(thread_id,)` passes a bare string to `sqlite3.execute`, raising `sqlite3.ProgrammingError` (wrong number of bindings).
2. **Checking `record["status"]` before checking `request_id not in self._requests`:** Trying to read `self._requests[request_id]` without guarding raises `KeyError` only by accident or masks clean lookup handling—check existence explicitly first.
3. **Skipping the idempotency guard (`status != "PAUSED_FOR_APPROVAL"` / `!= "PENDING"`):** Allows double-clicks or retried webhooks to execute high-risk actions like refunds or restarts multiple times.
4. **Assuming `with self._conn:` closes the SQLite connection:** It only commits/rolls back the transaction; always call `wf.close()` before leaving `TemporaryDirectory` on Windows.

### Quick Check Questions
1. Why is `input()` unsuitable for Human-in-the-Loop approvals in production web or Slack agents? *(Answer: It blocks the server thread in memory, cannot survive process restarts or multi-worker deployments, and times out HTTP requests.)*
2. What does the idempotency guard protect against during `resume()` or `resolve()`? *(Answer: Double-clicks, retries, or duplicate webhooks executing a high-risk action more than once.)*
3. Why must `(thread_id,)` include a trailing comma when passed to `self._conn.execute(..., (thread_id,))`? *(Answer: Without the comma, Python treats `(thread_id)` as a plain string rather than a 1-element tuple required by `sqlite3` parameter binding.)*
4. Why does `HITLWorkflow.start()` serialize `diagnosis` inside `pending_action_json`? *(Answer: So `resume()` can restore full prior context directly from SQLite without re-running diagnostic tools or spending extra LLM tokens.)*
5. When `HITLGate.resolve()` is called, why do we raise `KeyError` for a missing `request_id` but `RuntimeError` for an already-resolved request? *(Answer: `KeyError` signals an unknown dictionary/record lookup key, whereas `RuntimeError` signals an illegal state transition caught by the idempotency guard.)*
