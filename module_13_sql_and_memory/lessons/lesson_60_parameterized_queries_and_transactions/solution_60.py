# Lesson 60 Solution: Parameterized Queries & Transactions

from __future__ import annotations

import sqlite3


def create_inventory_db() -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    with conn:
        conn.execute(
            """
            CREATE TABLE items (
                sku TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                stock INTEGER NOT NULL CHECK (stock >= 0)
            )
            """
        )
    return conn


def bulk_add_items(conn: sqlite3.Connection, rows: list[tuple[str, str, int]]) -> None:
    """Insert all (sku, name, stock) tuples atomically using executemany."""
    with conn:
        conn.executemany(
            "INSERT INTO items (sku, name, stock) VALUES (?, ?, ?)",
            rows,
        )


def find_item_by_sku(conn: sqlite3.Connection, sku: str) -> dict[str, object] | None:
    """Return item dict matching sku exactly, or None if not found."""
    row = conn.execute(
        "SELECT sku, name, stock FROM items WHERE sku = ?",
        (sku,),
    ).fetchone()
    return dict(row) if row is not None else None


def move_stock(
    conn: sqlite3.Connection, from_sku: str, to_sku: str, qty: int
) -> bool:
    """Move qty from from_sku to to_sku atomically; return False on IntegrityError."""
    if qty <= 0:
        raise ValueError("qty must be positive")
    try:
        with conn:
            cur1 = conn.execute(
                "UPDATE items SET stock = stock - ? WHERE sku = ?",
                (qty, from_sku),
            )
            cur2 = conn.execute(
                "UPDATE items SET stock = stock + ? WHERE sku = ?",
                (qty, to_sku),
            )
            if cur1.rowcount != 1 or cur2.rowcount != 1:
                raise sqlite3.IntegrityError("Missing source or destination SKU")
        return True
    except sqlite3.IntegrityError:
        return False


# ================= CHECKS =================
def _run_checks() -> None:
    print("=== Lesson 60 Solution Checks ===")
    conn = create_inventory_db()
    try:
        bulk_add_items(
            conn,
            [
                ("KB-01", "Mechanical Keyboard", 10),
                ("MS-02", "Wireless Mouse", 5),
            ],
        )
        assert conn.execute("SELECT COUNT(*) FROM items").fetchone()[0] == 2
        print("[PASS] Task 1: bulk_add_items inserted 2 items atomically.")

        legit = find_item_by_sku(conn, "KB-01")
        injected = find_item_by_sku(conn, "' OR '1'='1")
        assert legit is not None and legit["name"] == "Mechanical Keyboard"
        assert injected is None
        print("[PASS] Task 2: find_item_by_sku matched 'KB-01' and blocked SQL injection.")

        assert move_stock(conn, "KB-01", "MS-02", 4) is True
        assert move_stock(conn, "MS-02", "KB-01", 99) is False
        kb = conn.execute("SELECT stock FROM items WHERE sku = 'KB-01'").fetchone()["stock"]
        ms = conn.execute("SELECT stock FROM items WHERE sku = 'MS-02'").fetchone()["stock"]
        assert kb == 6 and ms == 9
        print("[PASS] Task 3: move_stock committed valid transfer and rolled back overdraft.")
    finally:
        conn.close()


if __name__ == "__main__":
    _run_checks()
