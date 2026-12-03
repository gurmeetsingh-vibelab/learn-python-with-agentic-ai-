"""Lesson 16 Example: sqlite3 & Transactions -> Durable Agent Checkpointing.

Run this file:
    python module_06_persistence_and_hybrid_rag/lessons/lesson_16_sqlite_checkpointing_and_memory/example_16.py
"""

import json
import sqlite3
import tempfile
from pathlib import Path


class CheckpointStore:
    """SQLite-backed durable checkpoint store keyed by (thread_id, step)."""

    def __init__(self, db_path: Path) -> None:
        self._conn = sqlite3.connect(db_path)
        with self._conn:
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS checkpoints (
                    thread_id TEXT NOT NULL,
                    step INTEGER NOT NULL,
                    state_json TEXT NOT NULL,
                    PRIMARY KEY (thread_id, step)
                )
                """
            )

    def save(self, thread_id: str, step: int, state: dict[str, object]) -> None:
        with self._conn:
            self._conn.execute(
                "INSERT OR REPLACE INTO checkpoints (thread_id, step, state_json) VALUES (?, ?, ?)",
                (thread_id, step, json.dumps(state)),
            )

    def load_latest(self, thread_id: str) -> tuple[int, dict[str, object]] | None:
        row = self._conn.execute(
            "SELECT step, state_json FROM checkpoints WHERE thread_id = ? ORDER BY step DESC LIMIT 1",
            (thread_id,),
        ).fetchone()
        if row is None:
            return None
        return (int(row[0]), dict(json.loads(row[1])))

    def close(self) -> None:
        self._conn.close()


def main() -> None:
    # ------------------------------------------------------------------
    # PART A: Simple SQLite Basics (In-Memory Table & Parameterized SQL)
    # ------------------------------------------------------------------
    print("=== PART A: SIMPLE SQLITE3 BASICS ===")
    mem = sqlite3.connect(":memory:")
    with mem:
        mem.execute("CREATE TABLE notes (id INTEGER PRIMARY KEY, title TEXT)")
        mem.execute("INSERT INTO notes (title) VALUES (?)", ("Learn SQLite",))
    print("Fetched row:", mem.execute("SELECT id, title FROM notes").fetchone(), "\n")
    mem.close()

    # ------------------------------------------------------------------
    # PART B: Durable Agent Checkpointing Across Process Restarts
    # ------------------------------------------------------------------
    print("=== PART B: DURABLE AGENT CHECKPOINTS ===")
    with tempfile.TemporaryDirectory() as tmp:
        db_file = Path(tmp) / "agent_checkpoints.db"

        # Simulated Process 1: Run 2 steps and exit
        store1 = CheckpointStore(db_file)
        store1.save("ticket-901", 1, {"status": "triaged", "observations": ["tier=enterprise"]})
        store1.save("ticket-901", 2, {"status": "awaiting_approval", "observations": ["tier=enterprise", "refund=49"]})
        store1.close()

        # Simulated Process 2: Re-open DB from disk and resume latest state
        store2 = CheckpointStore(db_file)
        resumed = store2.load_latest("ticket-901")
        store2.close()

        print("Resumed latest checkpoint:", resumed)


if __name__ == "__main__":
    main()
