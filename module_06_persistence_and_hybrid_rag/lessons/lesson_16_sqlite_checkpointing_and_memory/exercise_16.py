"""Lesson 16 Exercise: Build a Persistent SQLite Key-Value Memory Store.

WHAT WE ARE BUILDING:
- `SQLiteMemoryStore`: A disk-backed per-thread key-value memory store keyed by
  `(thread_id, key) -> value` in a SQLite table `kv_memory`.

WHY IT MATTERS:
- Agents often need durable key-value facts per conversation thread (e.g.,
  `user_tier = "vip"`, `preferred_language = "en"`) that survive restarts and
  can be overwritten cleanly as user details change.

HOW IT WORKS:
1. `__init__` opens `sqlite3.connect(db_path)` and runs `CREATE TABLE IF NOT EXISTS`
   inside `with self._conn:` with composite `PRIMARY KEY (thread_id, key)`.
2. `put` uses `INSERT OR REPLACE` with `?` placeholders so updating an existing
   `(thread_id, key)` overwrites the old value without raising `IntegrityError`.
3. `get` runs a parameterized `SELECT value ...` with `.fetchone()`, returning
   `None` when `row is None` or `str(row[0])` when found.
4. `close` calls `self._conn.close()` to release OS file locks.

How to solve:
1. Replace `raise NotImplementedError(...)` inside each method of
   `SQLiteMemoryStore` (`__init__`, `put`, `get`, `close`) with your code.
2. Run this file to verify your implementation against the built-in `assert` checks:
       python module_06_persistence_and_hybrid_rag/lessons/lesson_16_sqlite_checkpointing_and_memory/exercise_16.py
"""

import sqlite3   # Built-in SQLite database driver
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

        (`-> str | None` is a union type hint: returns either a `str` or `None`.)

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


def run_checks() -> None:
    """Self-test checks: `assert cond` raises AssertionError if `cond` is False."""
    with tempfile.TemporaryDirectory() as tmp:
        db = Path(tmp) / "memory.db"
        s1 = SQLiteMemoryStore(db)
        s1.put("t1", "user_tier", "enterprise")
        s1.put("t1", "user_tier", "vip")  # Must overwrite, not fail or duplicate
        s1.put("t2", "user_tier", "free") # Separate thread_id keeps its own key
        s1.close()                        # Close before opening a second handle & before temp cleanup

        # Re-open from disk to prove data survived closing `s1`
        s2 = SQLiteMemoryStore(db)
        assert s2.get("t1", "user_tier") == "vip", "Expected overwritten value 'vip' for t1"
        assert s2.get("t2", "user_tier") == "free", "Expected isolated value 'free' for t2"
        assert s2.get("t1", "missing") is None, "Expected None for non-existent key"
        s2.close()
    print("All Lesson 16 checks passed!")


if __name__ == "__main__":
    run_checks()
