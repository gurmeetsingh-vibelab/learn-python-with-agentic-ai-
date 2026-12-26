# Lesson 60 Exercise: Parameterized Queries & Transactions
# Complete each # TODO section using '?' placeholders, executemany, and `with conn:`.
# Run this file until every check at the bottom prints [PASS]!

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


# --- Task 1: Bulk insert items using executemany inside `with conn:` ---
def bulk_add_items(conn: sqlite3.Connection, rows: list[tuple[str, str, int]]) -> None:
    """Insert all (sku, name, stock) tuples atomically using executemany."""
    # TODO: Use `with conn:` and `conn.executemany(...)` with `?` placeholders.
    return None


# --- Task 2: Safe lookup by SKU using a `?` placeholder ---
def find_item_by_sku(conn: sqlite3.Connection, sku: str) -> dict[str, object] | None:
    """Return item dict matching sku exactly, or None if not found."""
    # TODO: Use a parameterized SELECT query with (sku,) single-element tuple.
    return None


# --- Task 3: Atomic stock transfer that rolls back on IntegrityError ---
def move_stock(
    conn: sqlite3.Connection, from_sku: str, to_sku: str, qty: int
) -> bool:
    """Move qty from from_sku to to_sku atomically; return False on IntegrityError."""
    # TODO: Wrap both UPDATE statements in `with conn:`.
    # Catch sqlite3.IntegrityError and return False (with conn: rolls back automatically).
    return False


# ================= CHECKS (do not edit below) =================
def _run_checks() -> None:
    print("=== Lesson 60 Exercise Checks ===")
    conn = create_inventory_db()
    try:
        bulk_add_items(
            conn,
            [
                ("KB-01", "Mechanical Keyboard", 10),
                ("MS-02", "Wireless Mouse", 5),
            ],
        )
        count = conn.execute("SELECT COUNT(*) FROM items").fetchone()[0]
        if count == 0:
            print("[TODO] Task 1: bulk_add_items inserted 0 rows.")
        elif count == 2:
            print("[PASS] Task 1: bulk_add_items inserted 2 items atomically.")
        else:
            print(f"[FAIL] Task 1: expected 2 rows, got {count}.")

        legit = find_item_by_sku(conn, "KB-01")
        injected = find_item_by_sku(conn, "' OR '1'='1")
        if legit is None:
            print("[TODO] Task 2: find_item_by_sku returned None for 'KB-01'.")
        elif legit["name"] == "Mechanical Keyboard" and injected is None:
            print("[PASS] Task 2: find_item_by_sku matched 'KB-01' and blocked SQL injection.")
        else:
            print(f"[FAIL] Task 2: legit={legit!r}, injected={injected!r}.")

        ok = move_stock(conn, "KB-01", "MS-02", 4)
        bad = move_stock(conn, "MS-02", "KB-01", 99)
        kb = conn.execute("SELECT stock FROM items WHERE sku = 'KB-01'").fetchone()
        ms = conn.execute("SELECT stock FROM items WHERE sku = 'MS-02'").fetchone()
        if kb is None or ms is None:
            print("[TODO] Task 3: items missing.")
        elif ok is True and bad is False and kb["stock"] == 6 and ms["stock"] == 9:
            print("[PASS] Task 3: move_stock committed valid transfer and rolled back overdraft.")
        else:
            print(f"[TODO/FAIL] Task 3: ok={ok}, bad={bad}, kb={kb['stock']}, ms={ms['stock']}.")
    finally:
        conn.close()


if __name__ == "__main__":
    _run_checks()
