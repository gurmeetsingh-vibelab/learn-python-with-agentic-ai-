# Lesson 21: Human-in-the-Loop (HITL) Interrupts & Resume

In Lesson 20, you attached `risk="low"` and `risk="high"` metadata to MCP tools. Why does that matter? Because in real organizations, an autonomous agent can freely read logs or query metrics (`risk="low"`), **but it must never restart a production service, issue a $250 refund, or drop a cache (`risk="high"`) without explicit human approval.**

In this lesson, you will learn how to pause an agent mid-workflow, persist a durable **HITL snapshot** to SQLite, resume cleanly hours later when a human approves or rejects, and block duplicate approval clicks with an **idempotency guard**.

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
| `interrupt_before` | LangGraph's built-in HITL hook that pauses execution right before a high-risk node and saves state to a checkpointer. | Equivalent to `HITLWorkflow.start(...)` pausing before execution |

---

## Part 1: Core Python — Every Concept & Syntax Used in Lesson 21

### 1.1 Why Synchronous `input()` Fails in Real Agent Systems
In a toy terminal script, asking a human looks like:
```python
choice = input("Restart checkout-api? (y/n): ")
```
In production web backends, Slack bots, or background workers, `input()` breaks completely:
- Approvals might arrive **minutes or hours later**—often handled by a completely different server process or container!
- Blocking a thread in RAM freezes HTTP workers and loses all diagnosis progress the moment a server restarts or redeploys.

Instead, we store a **snapshot** in a database (`SQLite`), return immediately, and let a separate `resume()` call pick up later.

### 1.2 SQLite Connections, `with self._conn:` Transactions, and `.close()`
Python ships with `sqlite3` in the standard library. Notice the critical distinction between **transactions** and **connection lifetime**:

```python
self._conn = sqlite3.connect(db_path)

with self._conn:
    self._conn.execute("UPDATE hitl_threads SET status = ? WHERE thread_id = ?", ("COMPLETED", "inc-101"))

# Still open! You can run more queries, then close explicitly when done:
self._conn.close()
```

- **`with self._conn:`** manages a **transaction**, NOT the connection itself. If the indented block succeeds, SQLite runs `COMMIT`; if an exception occurs, SQLite runs `ROLLBACK`.
- **`self._conn.close()`** actually closes the database file handle (important on Windows so temporary directories can clean up cleanly without a file-lock error!).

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
- Adding the trailing comma `(thread_id,)` creates a **1-element tuple** (`tuple[str]`), which `sqlite3` requires.
- **`.fetchone()`** returns either `None` (no row matched) or a tuple of column values matching the `SELECT` list, which we unpack explicitly:
  `status, pending_json = str(row[0]), str(row[1])`.

### 1.4 Storing Structured Dicts in SQLite via `json.dumps` & `json.loads`
SQLite columns store scalar types (`TEXT`, `INTEGER`, `REAL`, `BLOB`), not Python `dict` objects. To persist `pending = {"tool": "restart_service", "args": {"service": "checkout-api"}, "diagnosis": ...}` inside a `TEXT` column:
1. On `start()`: `json.dumps(pending)` turns the dict into a JSON string before `INSERT OR REPLACE`.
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

- **`KeyError`**: The requested `thread_id` was never created (bad identifier / lookup miss).
- **`RuntimeError`**: The `thread_id` exists, *and* we intentionally refuse to run it because its current state is already `"COMPLETED"` or `"REJECTED"`. That one `if` check is an **idempotency guard**—it makes duplicate clicks or retried webhooks safe.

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
- **`with tempfile.TemporaryDirectory() as tmp:`**: Guarantees the temporary folder is deleted once the block ends (closing `wf.close()` first ensures the SQLite file lock is released before cleanup!).
- **`except RuntimeError as err:`**: Catches the expected idempotency error, binds the exception object to `err`, and prints it cleanly instead of crashing the demo.

### 1.7 Conditional Expression (Ternary) & Defensive Copy (`dict(args)`)
In `exercise_21.py`, two compact idioms appear:
- **Conditional expression:** `record["status"] = "APPROVED" if approved else "REJECTED"` picks one of two strings inline based on the boolean `approved`.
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

---

## Part 3: Line-by-Line Walkthrough of `example_21.py`

1. **Lines 14–20 (Imports):** Imports `json`, `sqlite3`, `tempfile`, and `Path`.
2. **Lines 23–41 (`HITLWorkflow.__init__`):** Connects to SQLite at `db_path` and uses `with self._conn:` to execute `CREATE TABLE IF NOT EXISTS hitl_threads` with `thread_id` as `TEXT PRIMARY KEY`, plus `status`, `pending_action_json`, and `result_text`.
3. **Lines 43–56 (`HITLWorkflow.start`):**
   - **Lines 46–48:** Runs the simulated low-risk diagnosis step and packages `pending` (`tool`, `args`, `diagnosis`).
   - **Lines 49–55:** Persists `(thread_id, "PAUSED_FOR_APPROVAL", json.dumps(pending), "")` using `INSERT OR REPLACE` and `?` placeholders.
   - **Line 56:** Returns immediately with status `"PAUSED_FOR_APPROVAL"`—no blocking `input()`!
4. **Lines 58–92 (`HITLWorkflow.resume`):**
   - **Lines 62–68:** Queries `status, pending_action_json` for `(thread_id,)` via `.fetchone()`; raises `KeyError` if `row is None`.
   - **Lines 71–75:** Unpacks `status, pending_json` and enforces the idempotency guard (`if status != "PAUSED_FOR_APPROVAL": raise RuntimeError(...)`).
   - **Lines 78–85:** Parses `pending = json.loads(pending_json)`. If `not approved`, sets `new_status = "REJECTED"`; otherwise extracts `pending["args"]["service"]`, runs the approved action message, and sets `new_status = "COMPLETED"`.
   - **Lines 87–92:** Updates `status` and `result_text` in SQLite inside `with self._conn:` and returns the resolved summary dict.
5. **Lines 94–96 (`HITLWorkflow.close`):** Explicitly closes `self._conn`.
6. **Lines 99–133 (`main`):**
   - **Part A (Lines 103–105):** Prints a minimal in-memory snapshot dict showing `step`, `completed`, and `next_action`.
   - **Part B (Lines 110–133):** Opens a `TemporaryDirectory`, creates `Path(tmp) / "hitl.db"`, starts and approves `"inc-101"` (`oncall-alice`), demonstrates the idempotency guard catching a duplicate `resume("inc-101", ...)` call, starts and rejects `"inc-102"` (`oncall-bob`), and closes the DB connection cleanly.

---

## Part 4: Step-by-Step Guide for `exercise_21.py`

In [exercise_21.py](exercise_21.py), complete `HITLGate` so all 4 checks in `run_checks()` pass without modifying the test assertions.

1. **`create_request(self, request_id: str, tool_name: str, args: dict[str, object]) -> dict[str, object]`:**
   - Build the record dictionary:
     `record: dict[str, object] = {"request_id": request_id, "status": "PENDING", "tool": tool_name, "args": dict(args)}`
   - Store it: `self._requests[request_id] = record`.
   - Return `record`.
2. **`resolve(self, request_id: str, approved: bool, reviewer: str) -> dict[str, object]`:**
   - Check existence first: `if request_id not in self._requests: raise KeyError(request_id)`.
   - Fetch the stored dict: `record = self._requests[request_id]`.
   - Enforce idempotency: `if record["status"] != "PENDING": raise RuntimeError("Already resolved")`.
   - Update status and reviewer attribution:
     `record["status"] = "APPROVED" if approved else "REJECTED"`
     `record["reviewer"] = reviewer`
   - Return `record`.
3. **What `run_checks()` verifies:**
   - Check 1 creates `"req-1"` for `"issue_refund"` and asserts `req["status"] == "PENDING"`.
   - Check 2 resolves `"req-1"` with `approved=True, reviewer="lead-eng"` and asserts `"APPROVED"` and `"lead-eng"`.
   - Check 3 calls `gate.resolve("req-1", ...)` a second time and asserts `RuntimeError` is raised by the idempotency guard.
   - Check 4 creates `"req-2"` and resolves with `approved=False, reviewer="sec-ops"`, asserting `"REJECTED"`.

Run both files to verify:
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
