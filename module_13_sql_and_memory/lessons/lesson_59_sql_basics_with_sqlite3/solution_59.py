# Lesson 59 Solution: SQL Basics with sqlite3

from __future__ import annotations

import sqlite3


def create_memory_db() -> sqlite3.Connection:
    """Open an in-memory SQLite DB with sqlite3.Row enabled and create tickets table."""
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            priority INTEGER NOT NULL,
            status TEXT NOT NULL DEFAULT 'open'
        )
        """
    )
    conn.commit()
    return conn


def add_ticket(conn: sqlite3.Connection, title: str, priority: int) -> int:
    """Insert a new open ticket and return cursor.lastrowid."""
    cur = conn.execute(
        "INSERT INTO tickets (title, priority) VALUES (?, ?)",
        (title, priority),
    )
    conn.commit()
    assert cur.lastrowid is not None
    return int(cur.lastrowid)


def list_open_tickets(conn: sqlite3.Connection, limit: int = 5) -> list[dict[str, object]]:
    """Return open tickets ordered by priority ASC, id ASC, capped at limit."""
    rows = conn.execute(
        """
        SELECT id, title, priority, status
        FROM tickets
        WHERE status = 'open'
        ORDER BY priority ASC, id ASC
        LIMIT ?
        """,
        (limit,),
    ).fetchall()
    return [dict(row) for row in rows]


def close_ticket(conn: sqlite3.Connection, ticket_id: int) -> bool:
    """Set status='closed' for ticket_id; return True if rowcount == 1."""
    cur = conn.execute(
        "UPDATE tickets SET status = 'closed' WHERE id = ?",
        (ticket_id,),
    )
    conn.commit()
    return cur.rowcount == 1


def purge_closed_tickets(conn: sqlite3.Connection) -> int:
    """Delete tickets where status='closed' and return cursor.rowcount."""
    cur = conn.execute("DELETE FROM tickets WHERE status = 'closed'")
    conn.commit()
    return cur.rowcount


# ================= CHECKS =================
def _run_checks() -> None:
    print("=== Lesson 59 Solution Checks ===")
    conn = create_memory_db()
    try:
        id1 = add_ticket(conn, "Docs typo", 3)
        id2 = add_ticket(conn, "Billing outage", 1)
        id3 = add_ticket(conn, "Slow search", 2)
        assert id1 > 0 and id2 > id1 and id3 > id2
        print(f"[PASS] Task 1: add_ticket inserted ids {id1}, {id2}, {id3}.")

        top_two = list_open_tickets(conn, limit=2)
        assert [row["title"] for row in top_two] == ["Billing outage", "Slow search"]
        print("[PASS] Task 2: list_open_tickets sorted by priority and respected LIMIT.")

        assert close_ticket(conn, id2) is True
        assert close_ticket(conn, 999) is False
        print("[PASS] Task 3: close_ticket updated existing row and ignored missing id.")

        assert purge_closed_tickets(conn) == 1
        print("[PASS] Task 4: purge_closed_tickets deleted 1 closed ticket.")
    finally:
        conn.close()


if __name__ == "__main__":
    _run_checks()
