"""Lesson 59 Example: SQL Basics with sqlite3.

Demonstrates durable CRUD operations for support tickets and agent run logs
using a temporary SQLite database file (cleaned up automatically) and
row_factory = sqlite3.Row for readable dict-like column access.
"""

from __future__ import annotations

from pathlib import Path
import sqlite3
import tempfile


def init_schema(conn: sqlite3.Connection) -> None:
    """Create the tickets and agent_logs tables if they do not exist."""
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer TEXT NOT NULL,
            topic TEXT NOT NULL,
            priority INTEGER NOT NULL,
            status TEXT NOT NULL DEFAULT 'open'
        );

        CREATE TABLE IF NOT EXISTS agent_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            action TEXT NOT NULL,
            detail TEXT NOT NULL
        );
        """
    )


def seed_data(conn: sqlite3.Connection) -> None:
    """Insert sample tickets and agent log rows."""
    conn.executemany(
        "INSERT INTO tickets (customer, topic, priority, status) VALUES (?, ?, ?, ?)",
        [
            ("Asha", "Billing double charge", 1, "open"),
            ("Ben", "Reset MFA device", 2, "open"),
            ("Cleo", "Export invoice PDF", 3, "open"),
            ("Dev", "API 429 rate limit", 1, "open"),
        ],
    )
    conn.executemany(
        "INSERT INTO agent_logs (session_id, action, detail) VALUES (?, ?, ?)",
        [
            ("sess-101", "triage", "Classified Asha as billing priority=1"),
            ("sess-101", "lookup", "Found duplicate charge #CH-88"),
            ("sess-102", "triage", "Classified Dev as api_limit priority=1"),
        ],
    )
    conn.commit()


def main() -> None:
    # TemporaryDirectory deletes the .db file automatically on exit.
    with tempfile.TemporaryDirectory() as tmp_dir:
        db_path = Path(tmp_dir) / "support.db"
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        try:
            init_schema(conn)
            seed_data(conn)

            print("=== Top 2 Open Priority-1 Tickets ===")
            rows = conn.execute(
                """
                SELECT id, customer, topic, priority, status
                FROM tickets
                WHERE status = ? AND priority = ?
                ORDER BY id ASC
                LIMIT 2
                """,
                ("open", 1),
            ).fetchall()
            for row in rows:
                print(
                    f"#{row['id']} [{row['status']}] P{row['priority']} "
                    f"{row['customer']}: {row['topic']}"
                )

            # UPDATE a ticket status after the agent resolves it
            conn.execute(
                "UPDATE tickets SET status = ? WHERE customer = ?",
                ("resolved", "Asha"),
            )
            # DELETE a resolved low-priority cleanup item (Cleo)
            conn.execute("DELETE FROM tickets WHERE customer = ?", ("Cleo",))
            conn.commit()

            print("\n=== Remaining Tickets (Ordered by Priority, then ID) ===")
            remaining = conn.execute(
                """
                SELECT id, customer, topic, priority, status
                FROM tickets
                ORDER BY priority ASC, id ASC
                """
            ).fetchall()
            for row in remaining:
                print(dict(row))

            print("\n=== Agent Logs for sess-101 ===")
            logs = conn.execute(
                """
                SELECT action, detail
                FROM agent_logs
                WHERE session_id = ?
                ORDER BY id ASC
                """,
                ("sess-101",),
            ).fetchall()
            for log in logs:
                print(f"- {log['action']}: {log['detail']}")

            # Verify durability by re-opening the same DB file on disk.
            conn.close()
            reopened = sqlite3.connect(db_path)
            count = reopened.execute("SELECT COUNT(*) FROM tickets").fetchone()[0]
            reopened.close()
            print(f"\nReopened {db_path.name}: {count} tickets persisted on disk.")
        finally:
            conn.close()


if __name__ == "__main__":
    main()
