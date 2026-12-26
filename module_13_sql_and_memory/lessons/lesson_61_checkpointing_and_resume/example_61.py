"""Lesson 61 Example: Checkpointing & Crash Recovery.

Demonstrates serializing an `AgentState` dataclass to JSON in SQLite using a
composite primary key `(session_id, step)`, upserts via `ON CONFLICT DO UPDATE`,
and resuming seamlessly after a simulated crash and process restart.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
import json
from pathlib import Path
import sqlite3
import tempfile


@dataclass
class AgentState:
    session_id: str
    step: int
    status: str  # "running" | "completed"
    messages: list[str] = field(default_factory=list)
    tool_outputs: dict[str, str] = field(default_factory=dict)

    def to_json(self) -> str:
        return json.dumps(asdict(self), sort_keys=True)

    @classmethod
    def from_json(cls, payload: str) -> AgentState:
        raw = json.loads(payload)
        return cls(
            session_id=str(raw["session_id"]),
            step=int(raw["step"]),
            status=str(raw["status"]),
            messages=[str(m) for m in raw["messages"]],
            tool_outputs={str(k): str(v) for k, v in raw["tool_outputs"].items()},
        )


def init_checkpoints(conn: sqlite3.Connection) -> None:
    with conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS checkpoints (
                session_id TEXT NOT NULL,
                step INTEGER NOT NULL,
                status TEXT NOT NULL,
                state_json TEXT NOT NULL,
                PRIMARY KEY (session_id, step)
            )
            """
        )


def save_checkpoint(conn: sqlite3.Connection, state: AgentState) -> None:
    """Insert or overwrite the checkpoint for (session_id, step) idempotently."""
    with conn:
        conn.execute(
            """
            INSERT INTO checkpoints (session_id, step, status, state_json)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(session_id, step) DO UPDATE SET
                status = excluded.status,
                state_json = excluded.state_json
            """,
            (state.session_id, state.step, state.status, state.to_json()),
        )


def load_latest_checkpoint(
    conn: sqlite3.Connection, session_id: str
) -> AgentState | None:
    """Load the highest-step checkpoint saved for session_id."""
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
    return AgentState.from_json(str(row["state_json"])) if row is not None else None


def run_workflow(
    db_path: Path, session_id: str, crash_at_step: int | None = None
) -> AgentState:
    """Run a 3-step support workflow, resuming from the latest saved checkpoint."""
    steps = [
        ("lookup_order", "order_status", "shipped"),
        ("check_policy", "refund_window", "30_days"),
        ("draft_reply", "final_reply", "Your shipped order is eligible for return."),
    ]
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        init_checkpoints(conn)
        state = load_latest_checkpoint(conn, session_id)
        if state is None:
            state = AgentState(
                session_id=session_id,
                step=0,
                status="running",
                messages=["User: Can I return my order?"],
            )
            save_checkpoint(conn, state)
            print(f"[start] session={session_id} step=0")
        else:
            print(f"[resume] session={session_id} from step={state.step}")

        while state.step < len(steps):
            next_step = state.step + 1
            if crash_at_step == next_step:
                raise RuntimeError(f"Simulated crash before step {next_step}!")
            tool_name, key, value = steps[state.step]
            state.step = next_step
            state.tool_outputs[key] = value
            state.messages.append(f"Tool({tool_name}) -> {key}={value}")
            state.status = "completed" if state.step == len(steps) else "running"
            save_checkpoint(conn, state)
            print(f"[saved] step={state.step} tool={tool_name} status={state.status}")

        return state
    finally:
        conn.close()


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp_dir:
        db_path = Path(tmp_dir) / "agent_state.db"
        print("=== Attempt 1: Crashes before step 3 ===")
        try:
            run_workflow(db_path, "sess-42", crash_at_step=3)
        except RuntimeError as exc:
            print(f"[CRASH] {exc}")

        print("\n=== Attempt 2: Restarts & Resumes from SQLite ===")
        final_state = run_workflow(db_path, "sess-42", crash_at_step=None)
        print(f"\nFinal state: step={final_state.step}, status={final_state.status}")
        print(f"Tool outputs: {final_state.tool_outputs}")
        print(f"Messages saved: {len(final_state.messages)}")

        # Demonstrate idempotent upsert overwriting step 3
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        final_state.tool_outputs["final_reply"] = "Updated reply after review."
        save_checkpoint(conn, final_state)
        row_count = conn.execute(
            "SELECT COUNT(*) FROM checkpoints WHERE session_id = ?",
            ("sess-42",),
        ).fetchone()[0]
        reloaded = load_latest_checkpoint(conn, "sess-42")
        conn.close()
        assert reloaded is not None
        print(f"\nAfter upsert on (sess-42, 3): total checkpoints={row_count}")
        print(f"Updated final_reply={reloaded.tool_outputs['final_reply']!r}")


if __name__ == "__main__":
    main()
