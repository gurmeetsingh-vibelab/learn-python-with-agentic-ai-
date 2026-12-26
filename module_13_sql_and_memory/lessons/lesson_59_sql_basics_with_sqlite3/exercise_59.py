# Lesson 59 Exercise: SQL Basics with sqlite3
# Complete each # TODO section using sqlite3 CRUD queries and sqlite3.Row.
# Run this file until every check at the bottom prints [PASS]!

from __future__ import annotations

import sqlite3


def create_memory_db() -> sqlite3.Connection:
    """Open an in-memory SQLite DB with sqlite3.Row enabled and create tickets table."""
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    # TODO: Create table `tickets` with columns:
    #   id INTEGER PRIMARY KEY AUTOINCREMENT
    #   title TEXT NOT NULL
    #   priority INTEGER NOT NULL
    #   status TEXT NOT NULL DEFAULT 'open'
    return conn


# --- Task 1: Insert a ticket and return its new id ---
def add_ticket(conn: sqlite3.Connection, title: str, priority: int) -> int:
    """Insert a new open ticket and return cursor.lastrowid."""
    # TODO: Execute INSERT INTO tickets (title, priority) VALUES (?, ?) and commit.
    return -1


# --- Task 2: Query top N open tickets sorted by priority ASC, id ASC ---
def list_open_tickets(conn: sqlite3.Connection, limit: int = 5) -> list[dict[str, object]]:
    """Return open tickets ordered by priority ASC, id ASC, capped at limit."""
    # TODO: Execute SELECT ... WHERE status = 'open' ORDER BY priority ASC, id ASC LIMIT ?
    return []


# --- Task 3: Close a ticket by id and return True if a row was updated ---
def close_ticket(conn: sqlite3.Connection, ticket_id: int) -> bool:
    """Set status='closed' for ticket_id; return True if rowcount == 1."""
    # TODO: Execute UPDATE tickets SET status = 'closed' WHERE id = ? and commit.
    return False


# --- Task 4: Delete all closed tickets and return how many were removed ---
def purge_closed_tickets(conn: sqlite3.Connection) -> int:
    """Delete tickets where status='closed' and return cursor.rowcount."""
    # TODO: Execute DELETE FROM tickets WHERE status = 'closed' and commit.
    return -1


# ================= CHECKS (do not edit below) =================
def _run_checks() -> None:
    print("=== Lesson 59 Exercise Checks ===")
    conn = create_memory_db()
    try:
        table = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='tickets'"
        ).fetchone()
        if table is None:
            print("[TODO] Setup: tickets table has not been created yet.")
            return

        id1 = add_ticket(conn, "Docs typo", 3)
        id2 = add_ticket(conn, "Billing outage", 1)
        id3 = add_ticket(conn, "Slow search", 2)
        if id1 > 0 and id2 > id1 and id3 > id2:
            print(f"[PASS] Task 1: add_ticket inserted ids {id1}, {id2}, {id3}.")
        else:
            print(f"[TODO/FAIL] Task 1: unexpected ids {(id1, id2, id3)!r}.")

        top_two = list_open_tickets(conn, limit=2)
        if top_two == []:
            print("[TODO] Task 2: list_open_tickets returned empty list.")
        elif [row["title"] for row in top_two] == ["Billing outage", "Slow search"]:
            print("[PASS] Task 2: list_open_tickets sorted by priority and respected LIMIT.")
        else:
            print(f"[FAIL] Task 2: got {top_two!r}.")

        closed_ok = close_ticket(conn, id2)
        closed_missing = close_ticket(conn, 999)
        if closed_ok is True and closed_missing is False:
            print("[PASS] Task 3: close_ticket updated existing row and ignored missing id.")
        else:
            print(f"[TODO/FAIL] Task 3: got ({closed_ok!r}, {closed_missing!r}).")

        removed = purge_closed_tickets(conn)
        if removed == 1:
            print("[PASS] Task 4: purge_closed_tickets deleted 1 closed ticket.")
        else:
            print(f"[TODO/FAIL] Task 4: expected 1 removed, got {removed!r}.")
    finally:
        conn.close()


if __name__ == "__main__":
    _run_checks()
