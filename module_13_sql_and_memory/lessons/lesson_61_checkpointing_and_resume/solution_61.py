# Lesson 61 Solution: Checkpointing & Crash Recovery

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


def save_checkpoint(conn: sqlite3.Connection, state: AgentState) -> None:
    """Serialize state with json.dumps(asdict(state)) and upsert on (session_id, step)."""
    payload = json.dumps(asdict(state), sort_keys=True)
    with conn:
        conn.execute(
            """
            INSERT INTO checkpoints (session_id, step, state_json)
            VALUES (?, ?, ?)
            ON CONFLICT(session_id, step) DO UPDATE SET
                state_json = excluded.state_json
            """,
            (state.session_id, state.step, payload),
        )


def load_latest(conn: sqlite3.Connection, session_id: str) -> AgentState | None:
    """Return the AgentState with the highest step for session_id, or None."""
    row = conn.execute(
        """
        SELECT state_json
        FROM checkpoints
        WHERE session_id = ?
        ORDER BY step DESC
        LIMIT 1
        """,
        (session_id,),
    ).fetchone()
    if row is None:
        return None
    raw = json.loads(str(row["state_json"]))
    return AgentState(
        session_id=str(raw["session_id"]),
        step=int(raw["step"]),
        status=str(raw["status"]),
        notes=[str(item) for item in raw["notes"]],
    )


def list_steps(conn: sqlite3.Connection, session_id: str) -> list[int]:
    """Return sorted step numbers persisted for session_id."""
    rows = conn.execute(
        "SELECT step FROM checkpoints WHERE session_id = ? ORDER BY step ASC",
        (session_id,),
    ).fetchall()
    return [int(row["step"]) for row in rows]


# ================= CHECKS =================
def _run_checks() -> None:
    print("=== Lesson 61 Solution Checks ===")
    conn = init_db()
    try:
        save_checkpoint(conn, AgentState("s1", 1, "running", ["parsed"]))
        save_checkpoint(conn, AgentState("s1", 2, "running", ["parsed", "drafted"]))
        save_checkpoint(conn, AgentState("s1", 2, "completed", ["parsed", "sent"]))
        save_checkpoint(conn, AgentState("s2", 1, "running", ["other session"]))

        assert (
            conn.execute(
                "SELECT COUNT(*) FROM checkpoints WHERE session_id = 's1'"
            ).fetchone()[0]
            == 2
        )
        print("[PASS] Task 1: save_checkpoint upserted (s1, 2) without duplicating rows.")

        latest = load_latest(conn, "s1")
        assert latest is not None and latest.step == 2
        assert latest.status == "completed" and latest.notes == ["parsed", "sent"]
        assert load_latest(conn, "does-not-exist") is None
        print("[PASS] Task 2: load_latest restored the upserted AgentState.")

        assert list_steps(conn, "s1") == [1, 2]
        print("[PASS] Task 3: list_steps returned [1, 2].")
    finally:
        conn.close()


if __name__ == "__main__":
    _run_checks()
