"""Lesson 21 Example: State Snapshots & Idempotency -> HITL Interrupt & Resume.

THE BIG PICTURE:
  This is Step 3 of 3 for Module 07's **MCP & HITL Ops Agent** (`project_mcp_hitl_ops_agent`).
  Step 1 built the cyclic graph; Step 2 decoupled ops tools via MCP; Step 3 (here)
  pauses before high-risk MCP actions, persists state to SQLite, and resumes safely.

THE PROBLEM WE ARE SOLVING:
  Production agents cannot block on terminal `input()` calls. Persisting state
  to SQLite lets an approval arrive hours later in another process without
  re-running diagnosis or executing a risky action twice on duplicate clicks.

HOW IT WORKS:
  - Part A: Serializing an ops pause snapshot with `json.dumps`/`json.loads` and
    creating a transitioned copy.
  - Part B: `HITLWorkflow` storing `"PAUSED_FOR_APPROVAL"` in SQLite (`?`
    placeholders) and enforcing an idempotency guard on `resume()`.

Run:
    python module_07_graphs_mcp_and_hitl/lessons/lesson_21_human_in_the_loop_interrupts_and_resume/example_21.py
"""

import json  # Serializes structured `pending` dict into a SQLite TEXT column and back.
import sqlite3  # Python's built-in file-backed relational database engine.
import sys
import tempfile  # Creates isolated scratch directories cleaned up on exit.
from pathlib import Path  # Cross-platform filesystem paths with `/` join operator.


class HITLWorkflow:
    """Simulated durable workflow supporting pause-before-write and SQLite resume."""

    def __init__(self, db_path: Path) -> None:
        self._conn = sqlite3.connect(db_path)
        # `with self._conn:` commits on clean exit or rolls back on error (does not close).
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
        diagnosis = f"Diagnosed '{service}': worker memory leak detected."
        pending = {"tool": "restart_service", "args": {"service": service}, "diagnosis": diagnosis}
        with self._conn:
            # Always use `?` placeholders instead of f-strings to prevent SQL quoting/injection bugs.
            self._conn.execute(
                "INSERT OR REPLACE INTO hitl_threads (thread_id, status, pending_action_json, result_text) VALUES (?, ?, ?, ?)",
                (thread_id, "PAUSED_FOR_APPROVAL", json.dumps(pending), ""),
            )
        return {"thread_id": thread_id, "status": "PAUSED_FOR_APPROVAL", "pending_action": pending}

    def resume(self, thread_id: str, approved: bool, reviewer: str) -> dict[str, object]:
        """Reload a paused thread from SQLite, enforce idempotency, and finalize it."""
        # `(thread_id,)` needs a trailing comma so Python treats it as a 1-item tuple.
        row = self._conn.execute(
            "SELECT status, pending_action_json FROM hitl_threads WHERE thread_id = ?",
            (thread_id,),
        ).fetchone()
        if row is None:
            raise KeyError(f"Unknown thread '{thread_id}'")

        status, pending_json = str(row[0]), str(row[1])
        # Idempotency guard: only a paused thread may transition to COMPLETED or REJECTED.
        if status != "PAUSED_FOR_APPROVAL":
            raise RuntimeError(f"Idempotency guard: thread '{thread_id}' already resolved ({status})")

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


def interactive_sandbox() -> None:
    """Let the learner test pause/approve/reject and duplicate-click guard interactively."""
    print("\n--- INTERACTIVE HITL SANDBOX (Enter for defaults, 'q' to quit) ---")
    with tempfile.TemporaryDirectory() as tmp:
        wf = HITLWorkflow(Path(tmp) / "sandbox_hitl.db")
        counter = 200
        while True:
            try:
                svc = input("Service to diagnose [checkout-api]: ").strip()
                if svc.lower() == "q":
                    break
                svc = svc or "checkout-api"
                counter += 1
                tid = f"inc-{counter}"
                paused = wf.start(tid, svc)
                print(f"Paused {tid}: {paused['pending_action']}")
                choice = input("Decision ([a]pprove / [r]eject) [a]: ").strip().lower()
                if choice == "q":
                    break
                approved = choice != "r"
                print("Resume result:", wf.resume(tid, approved=approved, reviewer="oncall-you"))
                dup = input("Simulate duplicate click? (y/N): ").strip().lower()
                if dup == "y":
                    try:
                        wf.resume(tid, approved=approved, reviewer="oncall-you")
                    except RuntimeError as err:
                        print("Duplicate blocked:", err)
            except (EOFError, KeyboardInterrupt):
                print("\nExiting sandbox.")
                break
        wf.close()


def main() -> None:
    # PART A: Ops Pause/Resume Snapshot Serialization Basics
    print("=== PART A: OPS PAUSE / RESUME SNAPSHOT BASICS ===")
    snapshot = {"service": "checkout-api", "status": "PAUSED_FOR_APPROVAL", "next_tool": "restart_service"}
    wire_json = json.dumps(snapshot)  # Serialized string ready for SQLite TEXT storage.
    restored = json.loads(wire_json)
    completed = {**restored, "status": "COMPLETED"}
    print("Saved JSON :", wire_json)
    print("Transition :", completed, "\n")

    # PART B: HITL Interrupt, Approve, Reject & Duplicate-Resume Guard
    print("=== PART B: HITL INTERRUPT & RESUME WORKFLOW ===")
    with tempfile.TemporaryDirectory() as tmp:
        wf = HITLWorkflow(Path(tmp) / "hitl.db")
        paused_1 = wf.start("inc-101", "checkout-api")
        print("Paused 1:", paused_1["status"], "->", paused_1["pending_action"])
        resumed_1 = wf.resume("inc-101", approved=True, reviewer="oncall-alice")
        print("Resumed 1:", resumed_1)

        try:
            wf.resume("inc-101", approved=True, reviewer="oncall-alice")
        except RuntimeError as err:
            print("Duplicate click blocked:", err)

        wf.start("inc-102", "billing-db")
        rejected_2 = wf.resume("inc-102", approved=False, reviewer="oncall-bob")
        print("Rejected 2:", rejected_2)
        wf.close()

    if (sys.stdin.isatty() and "--no-interactive" not in sys.argv) or "--interactive" in sys.argv:
        interactive_sandbox()


if __name__ == "__main__":
    main()
