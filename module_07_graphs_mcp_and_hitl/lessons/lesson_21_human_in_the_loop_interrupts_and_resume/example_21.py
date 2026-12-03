"""Lesson 21 Example: State Snapshots & Idempotency -> HITL Interrupt & Resume.

Run this file:
    python module_07_graphs_mcp_and_hitl/lessons/lesson_21_human_in_the_loop_interrupts_and_resume/example_21.py
"""

import json
import sqlite3
import tempfile
from pathlib import Path


class HITLWorkflow:
    """Simulated durable workflow supporting pause-before-write and SQLite resume."""

    def __init__(self, db_path: Path) -> None:
        self._conn = sqlite3.connect(db_path)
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
        # Step 1: Low-risk diagnosis runs immediately
        diagnosis = f"Diagnosed '{service}': worker memory leak detected."
        pending = {"tool": "restart_service", "args": {"service": service}, "diagnosis": diagnosis}
        with self._conn:
            self._conn.execute(
                "INSERT OR REPLACE INTO hitl_threads (thread_id, status, pending_action_json, result_text) VALUES (?, ?, ?, ?)",
                (thread_id, "PAUSED_FOR_APPROVAL", json.dumps(pending), ""),
            )
        return {"thread_id": thread_id, "status": "PAUSED_FOR_APPROVAL", "pending_action": pending}

    def resume(self, thread_id: str, approved: bool, reviewer: str) -> dict[str, object]:
        row = self._conn.execute(
            "SELECT status, pending_action_json FROM hitl_threads WHERE thread_id = ?",
            (thread_id,),
        ).fetchone()
        if row is None:
            raise KeyError(f"Unknown thread '{thread_id}'")

        status, pending_json = str(row[0]), str(row[1])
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


if __name__ == "__main__":
    main()
