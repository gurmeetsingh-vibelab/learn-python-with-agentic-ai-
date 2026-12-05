"""Lesson 16 Example: sqlite3 & Transactions -> Durable Agent Checkpointing.

THE BIG PICTURE:
- This lesson is Step 1 of 3 in building the Hybrid RAG Copilot
  (`project_hybrid_rag_copilot`):
    Step 1 (Lesson 16): Durable SQLite persistence for sessions & checkpoints.
    Step 2 (Lesson 17): Overlapping chunking + Hybrid RAG (Keyword + Vector + RRF).
    Step 3 (Lesson 18): Deterministic citation & grounding verification gate.

THE PROBLEM WE ARE SOLVING:
- Python variables in RAM vanish as soon as a script exits or crashes.
- Production AI copilots need durable checkpoints keyed by `(thread_id, step)`
  so multi-turn sessions, crash recovery, and Human-in-the-Loop (HITL)
  pause/resume workflows survive process restarts without repeating LLM calls.

HOW IT WORKS:
- Part A: An in-memory SQLite table (`:memory:`) logging copilot session queries
  to teach `CREATE TABLE`, `with conn:` transactions, 1-item parameter tuples
  `(val,)`, and `.close()`.
- Part B: A disk-backed `CheckpointStore` class that saves JSON state snapshots
  for `(thread_id, step)` and survives simulated restarts (`store1.close()` ->
  `store2.load_latest()`).

Run this file:
    python module_06_persistence_and_hybrid_rag/lessons/lesson_16_sqlite_checkpointing_and_memory/example_16.py
    python module_06_persistence_and_hybrid_rag/lessons/lesson_16_sqlite_checkpointing_and_memory/example_16.py --no-interactive
"""

import json       # Standard-library JSON encoder/decoder (dict <-> JSON text)
import sqlite3    # Built-in Python driver for SQLite relational databases (zero setup)
import sys        # Used to check `sys.stdin.isatty()` and CLI flags like `--no-interactive`
import tempfile   # Creates temporary directories that clean up automatically on exit
from pathlib import Path  # Cross-platform object-oriented filesystem paths (`/` operator)


class CheckpointStore:
    """SQLite-backed durable checkpoint store keyed by `(thread_id, step)`.

    Each row stores a serialized JSON snapshot of the copilot's state at a given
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
        """Persist `state` (serialized as JSON) for `(thread_id, step)`."""
        with self._conn:
            # `?` placeholders bind parameters safely (preventing SQL injection).
            # `INSERT OR REPLACE` inserts a new row or atomically overwrites an
            # existing row that shares the same `(thread_id, step)` PRIMARY KEY.
            self._conn.execute(
                "INSERT OR REPLACE INTO checkpoints (thread_id, step, state_json) VALUES (?, ?, ?)",
                (thread_id, step, json.dumps(state)),  # `json.dumps` converts dict -> JSON str
            )

    def load_latest(self, thread_id: str) -> tuple[int, dict[str, object]] | None:
        """Return `(latest_step, state_dict)` for `thread_id`, or `None` if not found."""
        # `(thread_id,)` MUST have a trailing comma so Python builds a 1-item tuple!
        # Without the comma, `("copilot-101")` is just a `str` and SQLite will fail.
        # `ORDER BY step DESC LIMIT 1` sorts highest step first and keeps only 1 row.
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


def interactive_sandbox() -> None:
    """Let the learner save and reload copilot checkpoints interactively."""
    print("\n--- Interactive Checkpoint Sandbox (press Enter for defaults, 'q' to quit) ---")
    with tempfile.TemporaryDirectory() as tmp:
        db_file = Path(tmp) / "sandbox_checkpoints.db"
        step = 1
        while True:
            try:
                thread = input("Thread ID [copilot-101] (or 'q' to quit): ").strip()
                if thread.lower() == "q":
                    break
                thread = thread or "copilot-101"
                status = input("Checkpoint status [verified]: ").strip()
                if status.lower() == "q":
                    break
                status = status or "verified"
            except (EOFError, KeyboardInterrupt):
                print("\nExiting interactive sandbox.")
                break

            store = CheckpointStore(db_file)
            store.save(thread, step, {"status": status, "step_note": f"saved_at_step_{step}"})
            store.close()  # Simulate process exit before reopening

            reopened = CheckpointStore(db_file)
            loaded = reopened.load_latest(thread)
            reopened.close()
            print(f"  -> Reloaded from disk: {loaded}")
            step += 1


def main() -> None:
    """Run Part A (in-memory copilot log) and Part B (disk checkpoint recovery)."""
    # ------------------------------------------------------------------
    # PART A: Simple SQLite Basics (In-Memory Copilot Query Log)
    # ------------------------------------------------------------------
    print("=== PART A: SQLITE3 BASICS (IN-MEMORY COPILOT LOG) ===")
    # `":memory:"` creates a fast, temporary database purely in RAM.
    mem = sqlite3.connect(":memory:")
    with mem:
        # `INTEGER PRIMARY KEY` auto-assigns 1, 2, 3... when `id` is omitted on INSERT.
        mem.execute("CREATE TABLE session_logs (id INTEGER PRIMARY KEY, thread_id TEXT, query TEXT)")
        mem.execute(
            "INSERT INTO session_logs (thread_id, query) VALUES (?, ?)",
            ("copilot-101", "How do we mitigate ERR_503?"),
        )
    # Note the trailing comma in `("copilot-101",)` for a 1-parameter query!
    row = mem.execute(
        "SELECT id, thread_id, query FROM session_logs WHERE thread_id = ?",
        ("copilot-101",),
    ).fetchone()
    print("Logged copilot query:", row, "\n")
    # Always close the connection explicitly when finished (`with mem:` does not close it).
    mem.close()

    # ------------------------------------------------------------------
    # PART B: Durable Agent Checkpointing Across Process Restarts
    # ------------------------------------------------------------------
    print("=== PART B: DURABLE COPILOT CHECKPOINTS ===")
    with tempfile.TemporaryDirectory() as tmp:
        # `Path(tmp) / "agent_checkpoints.db"` joins path segments cleanly on any OS.
        db_file = Path(tmp) / "agent_checkpoints.db"

        # Simulated Process 1: Save two sequential checkpoints to disk and exit
        store1 = CheckpointStore(db_file)
        store1.save("copilot-101", 1, {"status": "retrieved", "chunks": ["doc_1", "doc_3"]})
        store1.save("copilot-101", 2, {"status": "awaiting_approval", "citations": ["doc_1"]})
        # Closing `store1` releases the DB file lock (essential on Windows before cleanup!)
        store1.close()

        # Simulated Process 2: Re-open the same `.db` file and resume from the latest step
        store2 = CheckpointStore(db_file)
        resumed = store2.load_latest("copilot-101")
        store2.close()

        print("Resumed latest checkpoint:", resumed)

    if (sys.stdin.isatty() and "--no-interactive" not in sys.argv) or "--interactive" in sys.argv:
        interactive_sandbox()


if __name__ == "__main__":
    main()
