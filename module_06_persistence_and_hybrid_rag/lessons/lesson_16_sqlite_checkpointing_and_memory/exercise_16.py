"""Lesson 16 Exercise: Build a Persistent SQLite Key-Value Memory Store.

THE BIG PICTURE:
- This exercise is Step 1 of 3 in building the Hybrid RAG Copilot
  (`project_hybrid_rag_copilot`).
- You are building `SQLiteMemoryStore`, a durable per-thread key-value store
  keyed by `(thread_id, key) -> value` in a SQLite table `kv_memory`.

THE PROBLEM WE ARE SOLVING:
- Copilots often need durable per-thread facts (e.g. `user_tier = "vip"`,
  `preferred_mode = "hybrid"`) that survive restarts and overwrite cleanly
  when updated—without raising `IntegrityError` or duplicating rows.

HOW IT WORKS:
1. `__init__` opens `sqlite3.connect(db_path)` and runs `CREATE TABLE IF NOT EXISTS`
   inside `with self._conn:` with composite `PRIMARY KEY (thread_id, key)`.
2. `put` uses `INSERT OR REPLACE` with `?` placeholders so updating an existing
   `(thread_id, key)` overwrites the old value cleanly.
3. `get` runs a parameterized `SELECT value ...` with `.fetchone()`, returning
   `None` when `row is None` or `str(row[0])` when found.
4. `close` calls `self._conn.close()` to release OS file locks.

How to solve:
1. Replace `raise NotImplementedError(...)` inside each method of
   `SQLiteMemoryStore` (`__init__`, `put`, `get`, `close`) with your code.
2. Run this file to verify your implementation:
       python module_06_persistence_and_hybrid_rag/lessons/lesson_16_sqlite_checkpointing_and_memory/exercise_16.py
"""

import sqlite3   # Built-in SQLite database driver
import sys       # Used for `sys.exit(1)`, `sys.stdin.isatty()`, and `sys.argv`
import tempfile  # Auto-cleaned temporary folder for test isolation
from pathlib import Path  # Cross-platform file path handling (`/` operator)


class SQLiteMemoryStore:
    """Persistent per-thread key-value memory store backed by SQLite."""

    def __init__(self, db_path: Path) -> None:
        """Connect to `db_path` and create table `kv_memory(thread_id, key, value)`.

        Step-by-step hints:
        1. Open the connection and save it on `self._conn = sqlite3.connect(db_path)`.
        2. Inside `with self._conn:` (commits transaction, keeps connection open), execute:
               CREATE TABLE IF NOT EXISTS kv_memory (
                   thread_id TEXT NOT NULL,
                   key TEXT NOT NULL,
                   value TEXT NOT NULL,
                   PRIMARY KEY (thread_id, key)
               )
        """
        # TODO: Initialize self._conn and create the table with PRIMARY KEY (thread_id, key)
        raise NotImplementedError("Implement SQLiteMemoryStore.__init__()")

    def put(self, thread_id: str, key: str, value: str) -> None:
        """Insert or update `(thread_id, key) -> value` using parameterized SQL.

        Worked Example:
        - `store.put("t1", "user_tier", "enterprise")` inserts `("t1", "user_tier", "enterprise")`.
        - Calling `store.put("t1", "user_tier", "vip")` afterwards overwrites the
          existing row because `(thread_id, key)` is the composite `PRIMARY KEY`.

        Step-by-step hints:
        1. Inside `with self._conn:`, call `self._conn.execute(...)`.
        2. Use `"INSERT OR REPLACE INTO kv_memory (thread_id, key, value) VALUES (?, ?, ?)"`
           with parameter tuple `(thread_id, key, value)`.
        """
        # TODO: Implement put using `with self._conn:` and `?` placeholders
        raise NotImplementedError("Implement SQLiteMemoryStore.put()")

    def get(self, thread_id: str, key: str) -> str | None:
        """Return stored `value` for `(thread_id, key)`, or `None` if not found.

        Worked Examples:
        - `store.get("t1", "user_tier")` -> `"vip"`
        - `store.get("t1", "missing")`   -> `None`

        Step-by-step hints:
        1. Execute `"SELECT value FROM kv_memory WHERE thread_id = ? AND key = ?"`
           with `(thread_id, key)` and chain `.fetchone()`.
        2. If `row is None`, return `None`; otherwise return `str(row[0])`.
        """
        # TODO: Implement get using `.fetchone()`
        raise NotImplementedError("Implement SQLiteMemoryStore.get()")

    def close(self) -> None:
        """Close the SQLite connection so disk/temp files are unlocked cleanly.

        Step-by-step hint:
        - Call `self._conn.close()`.
        """
        # TODO: Implement close
        raise NotImplementedError("Implement SQLiteMemoryStore.close()")


def live_scenario_demo() -> None:
    """Demonstrate the learner's SQLiteMemoryStore in a copilot restart scenario."""
    print("\n--- Live Scenario Demo: Copilot Session Memory ---")
    with tempfile.TemporaryDirectory() as tmp:
        db = Path(tmp) / "copilot_memory.db"
        s1 = SQLiteMemoryStore(db)
        s1.put("copilot-42", "user_tier", "enterprise")
        s1.put("copilot-42", "retrieval_mode", "hybrid_rrf")
        s1.close()

        s2 = SQLiteMemoryStore(db)
        print("Reopened thread 'copilot-42':", s2.get("copilot-42", "user_tier"), s2.get("copilot-42", "retrieval_mode"))
        s2.close()


def interactive_playground() -> None:
    """Interactive playground to test put/get persistence across restarts."""
    print("\n--- Interactive Memory Playground (Enter for defaults, 'q' to quit) ---")
    with tempfile.TemporaryDirectory() as tmp:
        db = Path(tmp) / "playground.db"
        while True:
            try:
                key = input("Memory key [user_tier] (or 'q' to quit): ").strip()
                if key.lower() == "q":
                    break
                key = key or "user_tier"
                val = input("Memory value [vip]: ").strip()
                if val.lower() == "q":
                    break
                val = val or "vip"
            except (EOFError, KeyboardInterrupt):
                print("\nExiting playground.")
                break

            writer = SQLiteMemoryStore(db)
            writer.put("copilot-play", key, val)
            writer.close()

            reader = SQLiteMemoryStore(db)
            print(f"  -> Read back ('copilot-play', {key!r}) = {reader.get('copilot-play', key)!r}")
            reader.close()


def run_checks() -> None:
    """Run friendly [PASS]/[FAIL] checks for SQLiteMemoryStore."""
    checks = [
        ("Overwrite existing key for t1", lambda s: s.get("t1", "user_tier") == "vip"),
        ("Isolate separate thread t2", lambda s: s.get("t2", "user_tier") == "free"),
        ("Return None for missing key", lambda s: s.get("t1", "missing") is None),
    ]
    try:
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "memory.db"
            s1 = SQLiteMemoryStore(db)
            s1.put("t1", "user_tier", "enterprise")
            s1.put("t1", "user_tier", "vip")
            s1.put("t2", "user_tier", "free")
            s1.close()

            s2 = SQLiteMemoryStore(db)
            failed = False
            for label, fn in checks:
                if fn(s2):
                    print(f"[PASS] {label}")
                else:
                    print(f"[FAIL] {label}")
                    failed = True
            s2.close()
            if failed:
                sys.exit(1)
    except NotImplementedError as exc:
        print(f"[TODO] {exc} — complete the TODO methods in SQLiteMemoryStore and re-run.")
        sys.exit(1)

    print("All Lesson 16 checks passed!")
    live_scenario_demo()
    if (sys.stdin.isatty() and "--no-interactive" not in sys.argv) or "--interactive" in sys.argv:
        interactive_playground()


if __name__ == "__main__":
    run_checks()
