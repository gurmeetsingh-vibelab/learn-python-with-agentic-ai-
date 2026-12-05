"""Lesson 21 Example: State Snapshots & Idempotency -> HITL Interrupt & Resume.

WHAT WE ARE BUILDING:
  A durable Human-in-the-Loop workflow (`HITLWorkflow`) backed by SQLite:
  - Part A: What a minimal pause/resume snapshot dictionary looks like in memory.
  - Part B: A SQLite-backed workflow that runs low-risk diagnosis, pauses before
    a high-risk tool call (`PAUSED_FOR_APPROVAL`), resumes on human approval or
    rejection, and blocks duplicate resume clicks with an idempotency guard.

WHY IT MATTERS:
  Production agents cannot block on terminal `input()` calls. Persisting state
  to SQLite lets an approval arrive hours later in a different process without
  re-running diagnosis or executing a risky action twice.

HOW IT WORKS:
  1. `start()` runs diagnosis, serializes `pending` via `json.dumps()`, and saves
     status `"PAUSED_FOR_APPROVAL"` in SQLite using `?` placeholders.
  2. `resume()` loads the row, raises `KeyError` if missing, raises `RuntimeError`
     if already resolved (idempotency guard), and otherwise transitions to
     `"COMPLETED"` or `"REJECTED"`.

Run this file:
    python module_07_graphs_mcp_and_hitl/lessons/lesson_21_human_in_the_loop_interrupts_and_resume/example_21.py
"""

# `json` serializes the structured `pending` dict into a SQLite TEXT column and back.
import json
# `sqlite3` is Python's built-in file-backed relational database engine.
import sqlite3
# `tempfile` creates isolated scratch directories that clean themselves up on exit.
import tempfile
# `Path` provides cross-platform filesystem paths and the `/` join operator.
from pathlib import Path


class HITLWorkflow:
    """Simulated durable workflow supporting pause-before-write and SQLite resume."""

    def __init__(self, db_path: Path) -> None:
        # Open (or create) the SQLite database file at `db_path`.
        self._conn = sqlite3.connect(db_path)
        # `with self._conn:` starts a transaction: commits on clean exit, rolls back on error.
        # Note: `with self._conn:` does NOT close the connection—`close()` does that later.
        with self._conn:
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS hitl_threads (
                    thread_id TEXT PRIMARY KEY,
                    status TEXT NOT NULL,
                    pending_action_json TEXT NOT NULL,
                    result_text TEXT NOT NULL
                )
                """
            )

    def start(self, thread_id: str, service: str) -> dict[str, object]:
        """Run low-risk diagnosis, then persist an HITL pause snapshot to SQLite."""
        # Step 1: Low-risk diagnosis runs immediately without waiting for approval.
        diagnosis = f"Diagnosed '{service}': worker memory leak detected."
        # Capture the proposed high-risk tool call + prior evidence so resume won't repeat Step 1.
        pending = {"tool": "restart_service", "args": {"service": service}, "diagnosis": diagnosis}
        with self._conn:
            # `INSERT OR REPLACE` performs an upsert keyed by `thread_id` (PRIMARY KEY).
            # Always use `?` placeholders instead of f-strings to prevent SQL injection/quoting bugs.
            self._conn.execute(
                "INSERT OR REPLACE INTO hitl_threads (thread_id, status, pending_action_json, result_text) VALUES (?, ?, ?, ?)",
                (thread_id, "PAUSED_FOR_APPROVAL", json.dumps(pending), ""),
            )
        return {"thread_id": thread_id, "status": "PAUSED_FOR_APPROVAL", "pending_action": pending}

    def resume(self, thread_id: str, approved: bool, reviewer: str) -> dict[str, object]:
        """Reload a paused thread from SQLite, enforce idempotency, and finalize it."""
        # `(thread_id,)` has a trailing comma because Python requires it for a 1-item tuple!
        # `.fetchone()` returns a single row tuple, or `None` if no matching row exists.
        row = self._conn.execute(
            "SELECT status, pending_action_json FROM hitl_threads WHERE thread_id = ?",
            (thread_id,),
        ).fetchone()
        # Distinguish "missing ID" (KeyError) from "wrong state" (RuntimeError).
        if row is None:
            raise KeyError(f"Unknown thread '{thread_id}'")

        # Unpack the 2-column tuple returned by `SELECT status, pending_action_json`.
        status, pending_json = str(row[0]), str(row[1])
        # Idempotency guard: only a paused thread may transition to COMPLETED or REJECTED.
        # Prevents double-clicks or duplicate webhooks from executing `restart_service` twice!
        if status != "PAUSED_FOR_APPROVAL":
            raise RuntimeError(f"Idempotency guard: thread '{thread_id}' already resolved ({status})")

        # Rehydrate the saved JSON payload back into a Python dict.
        pending = json.loads(pending_json)
        if not approved:
            new_status = "REJECTED"
            result = f"Action rejected by {reviewer}. No changes applied."
        else:
            new_status = "COMPLETED"
            svc = pending["args"]["service"]
            result = f"Approved by {reviewer} -> Executed restart_service({svc})."

        with self._conn:
            self._conn.execute(
                "UPDATE hitl_threads SET status = ?, result_text = ? WHERE thread_id = ?",
                (new_status, result, thread_id),
            )
        return {"thread_id": thread_id, "status": new_status, "result": result}

    def close(self) -> None:
        """Close the underlying SQLite connection explicitly."""
        self._conn.close()


def main() -> None:
    # ------------------------------------------------------------------
    # PART A: Simple Snapshot Basics
    # ------------------------------------------------------------------
    print("=== PART A: SIMPLE PAUSE / RESUME SNAPSHOT BASICS ===")
    snapshot = {"step": 1, "completed": ["read_logs"], "next_action": "restart_worker"}
    print("Saved snapshot:", snapshot, "\n")

    # ------------------------------------------------------------------
    # PART B: HITL Interrupt, Approve, Reject & Duplicate-Resume Guard
    # ------------------------------------------------------------------
    print("=== PART B: HITL INTERRUPT & RESUME WORKFLOW ===")
    # `with tempfile.TemporaryDirectory() as tmp:` creates a temp folder and deletes
    # it automatically when the `with` block finishes.
    with tempfile.TemporaryDirectory() as tmp:
        # `Path(tmp) / "hitl.db"` joins folder + filename safely on Windows, macOS, and Linux.
        wf = HITLWorkflow(Path(tmp) / "hitl.db")

        # Thread 1: Pause -> Approve -> Verify duplicate resume is blocked.
        paused_1 = wf.start("inc-101", "checkout-api")
        print("Paused 1:", paused_1["status"], "->", paused_1["pending_action"])
        resumed_1 = wf.resume("inc-101", approved=True, reviewer="oncall-alice")
        print("Resumed 1:", resumed_1)

        try:
            # Simulates an accidental double-click or retry webhook on the same thread.
            wf.resume("inc-101", approved=True, reviewer="oncall-alice")
        except RuntimeError as err:
            print("Duplicate click blocked:", err)

        # Thread 2: Pause -> Reject cleanly without executing the risky tool.
        wf.start("inc-102", "billing-db")
        rejected_2 = wf.resume("inc-102", approved=False, reviewer="oncall-bob")
        print("Rejected 2:", rejected_2)
        wf.close()


if __name__ == "__main__":
    main()
