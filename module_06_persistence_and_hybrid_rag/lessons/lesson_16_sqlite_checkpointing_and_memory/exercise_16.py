"""Lesson 16 Exercise: Build a Persistent SQLite Key-Value Memory Store.

Goal:
Practice `sqlite3` table creation, parameterized `INSERT OR REPLACE`, and `SELECT`
queries with safe `.close()` cleanup.

How to solve:
1. Complete `SQLiteMemoryStore` (`__init__`, `put`, `get`, `close`).
2. Run this file to verify:
       python module_06_persistence_and_hybrid_rag/lessons/lesson_16_sqlite_checkpointing_and_memory/exercise_16.py
"""

import sqlite3
import tempfile
from pathlib import Path


class SQLiteMemoryStore:
    def __init__(self, db_path: Path) -> None:
        """Connect to `db_path` and create table `kv_memory(thread_id, key, value)`."""
        # TODO: Initialize self._conn and create the table with PRIMARY KEY (thread_id, key)
        raise NotImplementedError("Implement SQLiteMemoryStore.__init__()")

    def put(self, thread_id: str, key: str, value: str) -> None:
        """Insert or update `(thread_id, key) -> value` using parameterized SQL."""
        # TODO: Implement put using `with self._conn:` and `?` placeholders
        raise NotImplementedError("Implement SQLiteMemoryStore.put()")

    def get(self, thread_id: str, key: str) -> str | None:
        """Return stored `value` for `(thread_id, key)`, or None if not found."""
        # TODO: Implement get using `.fetchone()`
        raise NotImplementedError("Implement SQLiteMemoryStore.get()")

    def close(self) -> None:
        """Close the SQLite connection."""
        # TODO: Implement close
        raise NotImplementedError("Implement SQLiteMemoryStore.close()")


def run_checks() -> None:
    """Self-test checks: do not modify these assertions."""
    with tempfile.TemporaryDirectory() as tmp:
        db = Path(tmp) / "memory.db"
        s1 = SQLiteMemoryStore(db)
        s1.put("t1", "user_tier", "enterprise")
        s1.put("t1", "user_tier", "vip")  # overwrite test
        s1.put("t2", "user_tier", "free")
        s1.close()

        # Re-open to verify durability on disk
        s2 = SQLiteMemoryStore(db)
        assert s2.get("t1", "user_tier") == "vip"
        assert s2.get("t2", "user_tier") == "free"
        assert s2.get("t1", "missing") is None
        s2.close()
    print("All Lesson 16 checks passed!")


if __name__ == "__main__":
    run_checks()
