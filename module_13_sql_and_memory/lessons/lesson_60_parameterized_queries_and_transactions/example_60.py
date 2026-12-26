"""Lesson 60 Example: Parameterized Queries & Transactions.

Demonstrates why string/f-string SQL enables SQL injection, how `?` placeholders
neutralize malicious inputs, bulk writes with `executemany`, and atomic commit /
rollback via `with conn:` plus `sqlite3.IntegrityError`.
"""

from __future__ import annotations

import sqlite3


def setup_db() -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    with conn:
        conn.execute(
            """
            CREATE TABLE users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                plan TEXT NOT NULL,
                credits INTEGER NOT NULL CHECK (credits >= 0)
            )
            """
        )
        conn.executemany(
            "INSERT INTO users (email, plan, credits) VALUES (?, ?, ?)",
            [
                ("asha@acme.test", "pro", 100),
                ("ben@acme.test", "free", 20),
                ("cleo@acme.test", "enterprise", 500),
            ],
        )
    return conn


def unsafe_lookup(conn: sqlite3.Connection, email: str) -> list[str]:
    """NEVER DO THIS: string interpolation lets input rewrite the SQL logic."""
    sql = f"SELECT email FROM users WHERE email = '{email}'"
    rows = conn.execute(sql).fetchall()
    return [str(r["email"]) for r in rows]


def safe_lookup(conn: sqlite3.Connection, email: str) -> list[str]:
    """SAFE: `?` placeholder treats email strictly as data, never as SQL code."""
    rows = conn.execute("SELECT email FROM users WHERE email = ?", (email,)).fetchall()
    return [str(r["email"]) for r in rows]


def transfer_credits(
    conn: sqlite3.Connection, from_email: str, to_email: str, amount: int
) -> None:
    """Atomically move credits inside `with conn:` so both sides succeed or roll back."""
    with conn:
        conn.execute(
            "UPDATE users SET credits = credits - ? WHERE email = ?",
            (amount, from_email),
        )
        conn.execute(
            "UPDATE users SET credits = credits + ? WHERE email = ?",
            (amount, to_email),
        )


def main() -> None:
    conn = setup_db()
    try:
        attack_input = "' OR '1'='1"
        print("=== SQL Injection Comparison ===")
        print(f"Input: {attack_input!r}")
        print(f"Unsafe f-string lookup leaked: {unsafe_lookup(conn, attack_input)}")
        print(f"Safe '?' lookup returned:      {safe_lookup(conn, attack_input)}")

        print("\n=== Atomic Transaction: Valid Transfer (30 credits) ===")
        transfer_credits(conn, "asha@acme.test", "ben@acme.test", 30)
        for row in conn.execute("SELECT email, credits FROM users ORDER BY id"):
            print(f"  {row['email']}: {row['credits']}")

        print("\n=== Atomic Rollback: Overdraft & Duplicate Email ===")
        try:
            # Fails CHECK (credits >= 0) on sender -> rolls back entire transfer
            transfer_credits(conn, "ben@acme.test", "cleo@acme.test", 999)
        except sqlite3.IntegrityError as exc:
            print(f"Caught IntegrityError (rolled back): {exc}")

        try:
            with conn:
                conn.execute(
                    "INSERT INTO users (email, plan, credits) VALUES (?, ?, ?)",
                    ("asha@acme.test", "free", 10),
                )
        except sqlite3.IntegrityError as exc:
            print(f"Caught duplicate email IntegrityError: {exc}")

        print("\nFinal balances unchanged after failed transactions:")
        for row in conn.execute("SELECT email, credits FROM users ORDER BY id"):
            print(f"  {row['email']}: {row['credits']}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
