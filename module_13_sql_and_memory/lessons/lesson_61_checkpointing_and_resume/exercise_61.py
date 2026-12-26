# Lesson 61 Exercise: Checkpointing & Crash Recovery
# Complete each # TODO section using JSON serialization, composite PK, and upsert.
# Run this file until every check at the bottom prints [PASS]!

from __future__ import annotations

from dataclasses import asdict, dataclass, field
import json
import sqlite3


@dataclass
class AgentState:
    session_id: str
    step: int
    status: str
    notes: list[str] = field(default_factory=list)


def init_db() -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    with conn:
        conn.execute(
            """
            CREATE TABLE checkpoints (
                session_id TEXT NOT NULL,
                step INTEGER NOT NULL,
                state_json TEXT NOT NULL,
                PRIMARY KEY (session_id, step)
            )
            """
        )
    return conn


# --- Task 1: Upsert an AgentState snapshot as JSON ---
def save_checkpoint(conn: sqlite3.Connection, state: AgentState) -> None:
    """Serialize state with json.dumps(asdict(state)) and upsert on (session_id, step)."""
    # TODO: Use INSERT ... ON CONFLICT(session_id, step) DO UPDATE SET state_json = excluded.state_json
    return None


# --- Task 2: Load the latest checkpoint for a session_id ---
def load_latest(conn: sqlite3.Connection, session_id: str) -> AgentState | None:
    """Return the AgentState with the highest step for session_id, or None."""
    # TODO: SELECT state_json FROM checkpoints WHERE session_id = ? ORDER BY step DESC LIMIT 1
    return None


# --- Task 3: List all saved steps in ascending order for a session ---
def list_steps(conn: sqlite3.Connection, session_id: str) -> list[int]:
    """Return sorted step numbers persisted for session_id."""
    # TODO: SELECT step FROM checkpoints WHERE session_id = ? ORDER BY step ASC
    return []


# ================= CHECKS (do not edit below) =================
def _run_checks() -> None:
    print("=== Lesson 61 Exercise Checks ===")
    conn = init_db()
    try:
        save_checkpoint(conn, AgentState("s1", 1, "running", ["parsed"]))
        save_checkpoint(conn, AgentState("s1", 2, "running", ["parsed", "drafted"]))
        save_checkpoint(conn, AgentState("s1", 2, "completed", ["parsed", "sent"]))
        save_checkpoint(conn, AgentState("s2", 1, "running", ["other session"]))

        count = conn.execute(
            "SELECT COUNT(*) FROM checkpoints WHERE session_id = 's1'"
        ).fetchone()[0]
        if count == 0:
            print("[TODO] Task 1: save_checkpoint saved 0 rows.")
        elif count == 2:
            print("[PASS] Task 1: save_checkpoint upserted (s1, 2) without duplicating rows.")
        else:
            print(f"[FAIL] Task 1: expected 2 rows for s1, got {count}.")

        latest = load_latest(conn, "s1")
        missing = load_latest(conn, "does-not-exist")
        if latest is None:
            print("[TODO] Task 2: load_latest returned None for s1.")
        elif (
            latest.step == 2
            and latest.status == "completed"
            and latest.notes == ["parsed", "sent"]
            and missing is None
        ):
            print("[PASS] Task 2: load_latest restored the upserted AgentState.")
        else:
            print(f"[FAIL] Task 2: latest={latest!r}, missing={missing!r}.")

        steps = list_steps(conn, "s1")
        if steps == []:
            print("[TODO] Task 3: list_steps returned empty list.")
        elif steps == [1, 2]:
            print("[PASS] Task 3: list_steps returned [1, 2].")
        else:
            print(f"[FAIL] Task 3: expected [1, 2], got {steps!r}.")
    finally:
        conn.close()


if __name__ == "__main__":
    _run_checks()
