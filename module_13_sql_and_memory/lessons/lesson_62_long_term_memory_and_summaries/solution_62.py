# Lesson 62 Solution: Long-Term Memory, Rolling Summaries & TTL

from __future__ import annotations

import sqlite3


def init_memory_db() -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    with conn:
        conn.executescript(
            """
            CREATE TABLE semantic_memory (
                user_id TEXT NOT NULL,
                fact_key TEXT NOT NULL,
                fact_value TEXT NOT NULL,
                PRIMARY KEY (user_id, fact_key)
            );
            CREATE TABLE episodic_memory (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                event TEXT NOT NULL,
                expires_at REAL
            );
            """
        )
    return conn


def upsert_fact(
    conn: sqlite3.Connection, user_id: str, key: str, value: str
) -> None:
    """Insert or overwrite (user_id, key) in semantic_memory."""
    with conn:
        conn.execute(
            """
            INSERT INTO semantic_memory (user_id, fact_key, fact_value)
            VALUES (?, ?, ?)
            ON CONFLICT(user_id, fact_key) DO UPDATE SET
                fact_value = excluded.fact_value
            """,
            (user_id, key, value),
        )


def prune_expired_events(conn: sqlite3.Connection, now: float) -> int:
    """Delete rows with expires_at IS NOT NULL AND expires_at <= now."""
    with conn:
        cur = conn.execute(
            """
            DELETE FROM episodic_memory
            WHERE expires_at IS NOT NULL AND expires_at <= ?
            """,
            (now,),
        )
    return cur.rowcount


def fold_summary(existing: str, new_turns: list[str], max_chars: int = 80) -> str:
    """Join existing + new_turns with ' | ' and keep the newest max_chars (prefixed with '...')."""
    parts = [part.strip() for part in [existing, *new_turns] if part and part.strip()]
    merged = " | ".join(parts)
    if len(merged) <= max_chars:
        return merged
    if max_chars <= 3:
        return "." * max_chars
    return "..." + merged[-(max_chars - 3) :]


# ================= CHECKS =================
def _run_checks() -> None:
    print("=== Lesson 62 Solution Checks ===")
    conn = init_memory_db()
    try:
        upsert_fact(conn, "u1", "lang", "en")
        upsert_fact(conn, "u1", "lang", "hi")
        upsert_fact(conn, "u1", "plan", "pro")
        rows = conn.execute(
            "SELECT fact_key, fact_value FROM semantic_memory WHERE user_id='u1' ORDER BY fact_key"
        ).fetchall()
        facts = {r["fact_key"]: r["fact_value"] for r in rows}
        assert facts == {"lang": "hi", "plan": "pro"}
        print("[PASS] Task 1: upsert_fact updated 'lang' and kept 'plan'.")

        with conn:
            conn.executemany(
                "INSERT INTO episodic_memory (user_id, event, expires_at) VALUES (?, ?, ?)",
                [
                    ("u1", "expired_otp", 100.0),
                    ("u1", "borderline_cache", 200.0),
                    ("u1", "fresh_ticket", 500.0),
                    ("u1", "permanent_signup", None),
                ],
            )
        removed = prune_expired_events(conn, now=200.0)
        remaining = [
            r["event"]
            for r in conn.execute("SELECT event FROM episodic_memory ORDER BY id").fetchall()
        ]
        assert removed == 2 and remaining == ["fresh_ticket", "permanent_signup"]
        print("[PASS] Task 2: prune_expired_events removed expired rows and kept NULL TTL.")

        short = fold_summary("", ["User asked billing", "Refund issued"], max_chars=80)
        long_sum = fold_summary(
            "Turn 1: asked about order #12345",
            ["Turn 2: carrier delayed shipment", "Turn 3: credit applied"],
            max_chars=45,
        )
        assert short == "User asked billing | Refund issued"
        assert len(long_sum) <= 45 and long_sum.startswith("...") and long_sum.endswith("credit applied")
        print("[PASS] Task 3: fold_summary kept recent context within max_chars.")
    finally:
        conn.close()


if __name__ == "__main__":
    _run_checks()
