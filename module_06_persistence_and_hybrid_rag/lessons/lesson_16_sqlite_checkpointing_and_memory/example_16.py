"""Lesson 16 Example: sqlite3 & Transactions -> Durable Agent Checkpointing.

WHAT WE ARE BUILDING:
- Part A: An in-memory SQLite table (`:memory:`) demonstrating table creation,
  transactional inserts (`with conn:`), 1-item parameter tuples `(val,)`, and `.close()`.
- Part B: A durable `CheckpointStore` class backed by a real `.db` file on disk
  that saves agent state snapshots keyed by `(thread_id, step)` and survives
  simulated process restarts (`store1.close()` -> `store2.load_latest()`).

WHY IT MATTERS:
- Python variables in RAM vanish as soon as a script exits or crashes.
- Production AI agents need durable checkpoints to support multi-turn sessions,
  crash recovery without repeating expensive LLM calls, and Human-in-the-Loop
  (HITL) pause/resume workflows.

HOW IT WORKS:
1. `sqlite3.connect(db_path)` opens (or creates) the SQLite database file.
2. `with self._conn:` runs DDL/DML statements inside an atomic transaction
   (auto-commit on success, auto-rollback on error) without closing the connection.
3. `CREATE TABLE IF NOT EXISTS ... PRIMARY KEY (thread_id, step)` guarantees
   safe restarts and at most one snapshot per `(thread_id, step)` pair.
4. `INSERT OR REPLACE` performs an idempotent upsert so retrying a step updates
   the row cleanly instead of raising `IntegrityError`.
5. `json.dumps(state)` / `json.loads(row[1])` serializes nested Python dicts
   into SQLite `TEXT` and reconstructs them on load.

Run this file:
    python module_06_persistence_and_hybrid_rag/lessons/lesson_16_sqlite_checkpointing_and_memory/example_16.py
"""

import json       # Standard-library JSON encoder/decoder (dict <-> JSON text)
import sqlite3    # Built-in Python driver for SQLite relational databases (zero setup)
import tempfile   # Creates temporary directories that clean up automatically on exit
from pathlib import Path  # Cross-platform object-oriented filesystem paths (`/` operator)


class CheckpointStore:
    """SQLite-backed durable checkpoint store keyed by `(thread_id, step)`.

    Each row stores a serialized JSON snapshot of the agent's state at a given
    execution step for a conversation/workflow thread.
    """

    def __init__(self, db_path: Path) -> None:
        """Open (or create) the SQLite file at `db_path` and ensure the table exists."""
        # Leading underscore `_conn` signals an internal attribute managed by this class.
        # `sqlite3.connect` accepts a `Path`, file path `str`, or `":memory:"`.
        self._conn = sqlite3.connect(db_path)

        # `with self._conn:` starts a SQL transaction: commits automatically on success,
        # rolls back on any exception—but does NOT close the connection when exiting.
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
            # `IF NOT EXISTS` prevents crashes on restarts when the table already exists.
            # Composite `PRIMARY KEY (thread_id, step)` allows many steps per thread
            # while guaranteeing each `(thread_id, step)` pair is unique.

    def save(self, thread_id: str, step: int, state: dict[str, object]) -> None:
        """Persist `state` (serialized as JSON) for `(thread_id, step)`.

        Type hint `dict[str, object]` means a dictionary with string keys and
        any JSON-serializable values; `-> None` means this method returns nothing.
        """
        with self._conn:
            # `?` placeholders bind parameters safely (preventing SQL injection).
            # `INSERT OR REPLACE` inserts a new row or atomically overwrites an
            # existing row that shares the same `(thread_id, step)` PRIMARY KEY.
            self._conn.execute(
                "INSERT OR REPLACE INTO checkpoints (thread_id, step, state_json) VALUES (?, ?, ?)",
                (thread_id, step, json.dumps(state)),  # `json.dumps` converts dict -> JSON str
            )

    def load_latest(self, thread_id: str) -> tuple[int, dict[str, object]] | None:
        """Return `(latest_step, state_dict)` for `thread_id`, or `None` if not found.

        Type hint `tuple[...] | None` is a union: returns either a 2-tuple or `None`.
        """
        # `(thread_id,)` MUST have a trailing comma so Python builds a 1-item tuple!
        # Without the comma, `("ticket-901")` is just a `str` and SQLite will fail.
        # `ORDER BY step DESC LIMIT 1` sorts highest step first and keeps only 1 row.
        # `.fetchone()` returns a row tuple `(step, state_json)` or `None`.
        row = self._conn.execute(
            "SELECT step, state_json FROM checkpoints WHERE thread_id = ? ORDER BY step DESC LIMIT 1",
            (thread_id,),
        ).fetchone()
        if row is None:
            return None
        # `row[0]` is `step`, `row[1]` is `state_json`; `json.loads` parses JSON str -> dict.
        return (int(row[0]), dict(json.loads(row[1])))

    def close(self) -> None:
        """Close the underlying SQLite database connection to release OS file locks."""
        self._conn.close()


def main() -> None:
    """Run Part A (in-memory SQLite basics) and Part B (disk checkpoint recovery)."""
    # ------------------------------------------------------------------
    # PART A: Simple SQLite Basics (In-Memory Table & Parameterized SQL)
    # ------------------------------------------------------------------
    print("=== PART A: SIMPLE SQLITE3 BASICS ===")
    # `":memory:"` creates a fast, temporary database purely in RAM.
    mem = sqlite3.connect(":memory:")
    with mem:
        # `INTEGER PRIMARY KEY` auto-assigns 1, 2, 3... when `id` is omitted on INSERT.
        mem.execute("CREATE TABLE notes (id INTEGER PRIMARY KEY, title TEXT)")
        # Note the trailing comma in `("Learn SQLite",)` for a 1-parameter query!
        mem.execute("INSERT INTO notes (title) VALUES (?)", ("Learn SQLite",))
    # `.fetchone()` reads the single matching row as a tuple: `(1, 'Learn SQLite')`.
    print("Fetched row:", mem.execute("SELECT id, title FROM notes").fetchone(), "\n")
    # Always close the connection explicitly when finished (`with mem:` does not close it).
    mem.close()

    # ------------------------------------------------------------------
    # PART B: Durable Agent Checkpointing Across Process Restarts
    # ------------------------------------------------------------------
    print("=== PART B: DURABLE AGENT CHECKPOINTS ===")
    # `tempfile.TemporaryDirectory()` creates an isolated folder and deletes it on exit.
    with tempfile.TemporaryDirectory() as tmp:
        # `Path(tmp) / "agent_checkpoints.db"` joins path segments cleanly on any OS.
        db_file = Path(tmp) / "agent_checkpoints.db"

        # Simulated Process 1: Save two sequential checkpoints to disk and exit
        store1 = CheckpointStore(db_file)
        store1.save("ticket-901", 1, {"status": "triaged", "observations": ["tier=enterprise"]})
        store1.save("ticket-901", 2, {"status": "awaiting_approval", "observations": ["tier=enterprise", "refund=49"]})
        # Closing `store1` releases the DB file lock (essential on Windows before cleanup!)
        store1.close()

        # Simulated Process 2: Re-open the same `.db` file and resume from the latest step
        store2 = CheckpointStore(db_file)
        resumed = store2.load_latest("ticket-901")
        store2.close()

        print("Resumed latest checkpoint:", resumed)


# Run `main()` only when executed directly, not when imported as a module.
if __name__ == "__main__":
    main()
