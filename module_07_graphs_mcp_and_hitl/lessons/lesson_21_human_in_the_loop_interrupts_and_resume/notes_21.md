# Lesson 21: Core Python — Human-in-the-Loop (HITL) Interrupts & Resume

---

## Part 1: Core Python — State Snapshots, Enums & Resume Tokens

### Why `input()` Does Not Work for Real Agents
In a toy CLI script, pausing means calling Python's `input("Approve? (y/n): ")`—which freezes the Python process in RAM while waiting.
In a real web API, Slack bot, or background worker, a human engineer might take **10 minutes or 3 hours** to click "Approve". You cannot keep a server thread frozen for 3 hours!

Instead, production systems model pausing using **state machines + persistent snapshots**:
1. **Explicit Statuses (`Enum` / `Literal`):** `"RUNNING"`, `"PAUSED_FOR_APPROVAL"`, `"COMPLETED"`, `"REJECTED"`.
2. **Saved Snapshot:** Store `{thread_id, next_node, pending_action, state_json}` to disk/SQLite and **exit the function cleanly**.
3. **Resume Call:** Later, a separate `resume(thread_id, approved=True/False, reviewer="...")` call loads the snapshot, verifies the workflow is actually paused, and either executes `next_node` or marks it `"REJECTED"`.
4. **Idempotency Guard:** Once an approval request is resolved (`approved` or `rejected`), clicking "Approve" a second time must **not** refund the customer or restart the server twice!

---

## Part 2: Why This Matters in Agentic AI

Hiring managers specifically ask how you handle **risky tool calls** (SQL `DELETE`/`UPDATE`, billing refunds, PR merges, production restarts).
In LangGraph, this pattern is called `interrupt_before` / `interrupt()`:
- **Low-risk read tools** (`read_logs`, `search_kb`) run automatically.
- **High-risk write tools** (`issue_refund`, `restart_service`) hit an **HITL Interrupt Gate**, save the pending tool call + reasoning to SQLite, and return `"PAUSED_FOR_APPROVAL"` to the UI.
- When an authorized human approves, the agent **resumes from the saved checkpoint** without re-running earlier read steps!

---

## Part 3: Walkthrough of `example_21.py`

In [example_21.py](example_21.py):
1. **Part A (Simple Pause/Resume Snapshot Basics):** Shows a plain dictionary snapshot saving `paused_at_step` and resuming without repeating Step 1.
2. **Part B (HITL Interrupt + SQLite Resume Workflow):**
   - `HITLWorkflow` runs `diagnose` (read-only) -> hits `restart_service` (high-risk) -> saves a snapshot to SQLite and returns `status="PAUSED_FOR_APPROVAL"`.
   - Demonstrates two separate resume scenarios:
     - `thread-1`: Human **approves** -> resumes from the saved checkpoint and executes `restart_service` once (and blocks duplicate resume!).
     - `thread-2`: Human **rejects** -> marks `status="REJECTED"` without ever calling `restart_service`.

---

## Part 4: Guide for `exercise_21.py`

Open [exercise_21.py](exercise_21.py) and implement `HITLGate`:
- `create_request(self, request_id, tool_name, args)`: store `{"status": "PENDING", "tool": tool_name, "args": args}`.
- `resolve(self, request_id, approved, reviewer)`:
  - Raise `KeyError` if `request_id` is unknown.
  - Raise `RuntimeError` if `status != "PENDING"` (prevents duplicate execution!).
  - Set `status` to `"APPROVED"` if `approved` else `"REJECTED"`, save `"reviewer"`, and return the updated dict.

Run `example_21.py` and `exercise_21.py`:
```bash
python module_07_graphs_mcp_and_hitl/lessons/lesson_21_human_in_the_loop_interrupts_and_resume/example_21.py
python module_07_graphs_mcp_and_hitl/lessons/lesson_21_human_in_the_loop_interrupts_and_resume/exercise_21.py
```

---

## Common Pitfalls

1. **Re-running the whole workflow from Step 1 on resume:** Wastes tokens and repeats side effects. Always store `next_node` / `pending_action` in the checkpoint!
2. **Missing idempotency check on approval:** If a user double-clicks "Approve", your code must reject the second call once status is no longer `PENDING`.

### Quick Check Questions
1. Why can't production agents rely on Python's `input()` for human approvals?
2. What fields must be stored in a checkpoint snapshot so an agent can resume hours later?
3. Why is an idempotency check essential when resolving an HITL approval?
