# Lesson 21: Human-in-the-Loop (HITL) Interrupts & Resume

---

## Part 1: Core Python — State Machines, Persistence & Idempotency

### 1.1 Why Synchronous `input()` Fails in Real Systems
In a terminal script, pausing for human approval looks like `choice = input("Approve? y/n: ")`.
In real backends (FastAPI, Slack bots, background queues):
- Approvals can take **hours** or happen on a different machine/worker process.
- Keeping an HTTP request or Python process blocked in memory while waiting crashes servers and loses state on deploy!

### 1.2 Designing a Pause / Resume State Machine
Instead of blocking in RAM, model the pause explicitly using **finite states + database snapshots**:

```text
[start()] ──▶ PAUSED_FOR_APPROVAL (saved to SQLite; process exits cleanly!)
                   │
                   ├──▶ resume(approved=True)  ──▶ COMPLETED
                   └──▶ resume(approved=False) ──▶ REJECTED
```

Every durable HITL workflow stores 4 things:
1. **`thread_id`** (unique workflow key, e.g. `"inc-101"`).
2. **`status`** (`"PAUSED_FOR_APPROVAL"`, `"COMPLETED"`, `"REJECTED"`).
3. **`pending_action` / `next_node`** (exactly what was about to run when paused).
4. **`state_json`** (prior observations/evidence so resume does **not** repeat earlier steps!).

### 1.3 Idempotency Guards (Preventing Double Execution!)
What happens if a manager clicks **"Approve Refund"** twice on a slow dashboard?
Without an idempotency check, your agent sends **$250 twice** (`$500` total)!
Before executing, `resume()` **must** check:
```python
if status != "PAUSED_FOR_APPROVAL":
    raise RuntimeError(f"Already resolved (status={status})")
```
Only a thread currently in `"PAUSED_FOR_APPROVAL"` may transition to `"COMPLETED"` or `"REJECTED"`.

---

## Part 2: Why This Matters in Agentic AI

No enterprise team gives an autonomous LLM unrestricted authority to `DELETE` database rows, issue large refunds, merge PRs, or restart production clusters!
**Human-in-the-Loop (HITL)** splits tools by risk:
- **Read-only / low-risk (`read_logs`, `lookup_order`):** Auto-executed immediately.
- **High-risk / state-mutating (`restart_service`, `issue_refund > $100`):** Trigger an **HITL Interrupt** (`interrupt_before` in LangGraph).

When the human reviews the agent's diagnosis + proposed tool call and clicks **Approve**, the runtime loads the SQLite checkpoint and resumes straight at the execution step—zero wasted tokens, zero repeated read calls, and a full audit log showing *who* approved *what*.

---

## Part 3: Walkthrough of `example_21.py`

In [example_21.py](example_21.py):
1. **Part A (`Simple Pause / Resume Snapshot Basics`):** Shows the minimal fields needed inside a snapshot dict (`step`, `completed`, `next_action`).
2. **Part B (`HITLWorkflow` with SQLite):**
   - `start("inc-101", "checkout-api")` runs the diagnostic phase, builds `pending = {"tool": "restart_service", ...}`, writes `"PAUSED_FOR_APPROVAL"` to SQLite, and returns immediately.
   - `resume("inc-101", approved=True, reviewer="oncall-alice")` reloads the snapshot from SQLite, verifies `status == "PAUSED_FOR_APPROVAL"`, runs the restart, updates status to `"COMPLETED"`, and returns the result.
   - Calling `resume("inc-101", ...)` a **second time** raises `RuntimeError` (`"Duplicate click blocked"`).
   - Thread `"inc-102"` demonstrates `approved=False` transitioning cleanly to `"REJECTED"` without executing `restart_service`.

---

## Part 4: Guide for `exercise_21.py`

In [exercise_21.py](exercise_21.py), complete `HITLGate`:
1. **`create_request(self, request_id, tool_name, args)`**
   - Build `record = {"request_id": request_id, "status": "PENDING", "tool": tool_name, "args": dict(args)}`.
   - Save in `self._requests[request_id] = record` and return `record`.
2. **`resolve(self, request_id, approved, reviewer)`**
   - Raise `KeyError(request_id)` if `request_id not in self._requests`.
   - Raise `RuntimeError("Already resolved")` if `record["status"] != "PENDING"`.
   - Update `record["status"] = "APPROVED" if approved else "REJECTED"`, set `record["reviewer"] = reviewer`, and return `record`.

Run both files:
```bash
python module_07_graphs_mcp_and_hitl/lessons/lesson_21_human_in_the_loop_interrupts_and_resume/example_21.py
python module_07_graphs_mcp_and_hitl/lessons/lesson_21_human_in_the_loop_interrupts_and_resume/exercise_21.py
```

---

## Common Pitfalls

1. **Re-running the whole graph from node 1 on resume:** Always persist `next_node` / `pending_action` so resume jumps directly to the paused step.
2. **Missing idempotency check:** Allowing `"COMPLETED"` threads to be approved again causes duplicate refunds or restarts.
3. **Not recording *who* approved/rejected:** Enterprise compliance audits always require `reviewer` attribution.

### Quick Check Questions
1. Why is `input()` unsuitable for HITL approvals in production web or Slack agents? *(Answer: It blocks the server process in memory and loses state if the server restarts.)*
2. What does an idempotency guard protect against during `resume()`? *(Answer: Double-clicks or duplicate webhooks executing a risky action twice.)*
3. What happens to prior diagnostic observations when an agent pauses at an HITL gate? *(Answer: They are serialized into SQLite so resume continues with full context without re-running read tools.)*
