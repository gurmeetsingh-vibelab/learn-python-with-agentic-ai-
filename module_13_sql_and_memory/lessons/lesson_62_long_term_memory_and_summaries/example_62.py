"""Lesson 62 Example: Long-Term Memory, Rolling Summaries & TTL.

Demonstrates separating episodic memory (time-stamped events) from semantic
memory (durable user facts/preferences), compacting old turns into a rolling
summary to shrink LLM context windows, and pruning expired memories by TTL.
"""

from __future__ import annotations

import sqlite3


def init_memory_db() -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    with conn:
        conn.executescript(
            """
            CREATE TABLE episodic_memory (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                event TEXT NOT NULL,
                created_at REAL NOT NULL,
                expires_at REAL
            );

            CREATE TABLE semantic_memory (
                user_id TEXT NOT NULL,
                fact_key TEXT NOT NULL,
                fact_value TEXT NOT NULL,
                updated_at REAL NOT NULL,
                PRIMARY KEY (user_id, fact_key)
            );

            CREATE TABLE session_summaries (
                session_id TEXT PRIMARY KEY,
                summary TEXT NOT NULL,
                updated_at REAL NOT NULL
            );
            """
        )
    return conn


def remember_fact(
    conn: sqlite3.Connection, user_id: str, key: str, value: str, now: float
) -> None:
    """Upsert a durable semantic fact (e.g., preferred_language=Python)."""
    with conn:
        conn.execute(
            """
            INSERT INTO semantic_memory (user_id, fact_key, fact_value, updated_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(user_id, fact_key) DO UPDATE SET
                fact_value = excluded.fact_value,
                updated_at = excluded.updated_at
            """,
            (user_id, key, value, now),
        )


def log_episode(
    conn: sqlite3.Connection,
    user_id: str,
    event: str,
    now: float,
    ttl_seconds: float | None = None,
) -> None:
    """Store a time-stamped episodic event with optional TTL expiration."""
    expires_at = None if ttl_seconds is None else now + ttl_seconds
    with conn:
        conn.execute(
            """
            INSERT INTO episodic_memory (user_id, event, created_at, expires_at)
            VALUES (?, ?, ?, ?)
            """,
            (user_id, event, now, expires_at),
        )


def prune_expired(conn: sqlite3.Connection, now: float) -> int:
    """Delete episodic memories whose expires_at timestamp is <= now."""
    with conn:
        cur = conn.execute(
            """
            DELETE FROM episodic_memory
            WHERE expires_at IS NOT NULL AND expires_at <= ?
            """,
            (now,),
        )
    return cur.rowcount


def update_rolling_summary(
    conn: sqlite3.Connection,
    session_id: str,
    old_turns: list[str],
    now: float,
    max_chars: int = 120,
) -> str:
    """Fold older conversation turns into a compact rolling summary."""
    row = conn.execute(
        "SELECT summary FROM session_summaries WHERE session_id = ?",
        (session_id,),
    ).fetchone()
    existing = str(row["summary"]) if row is not None else ""
    merged = " | ".join(part for part in [existing, *old_turns] if part)
    if len(merged) > max_chars:
        merged = "..." + merged[-(max_chars - 3) :]
    with conn:
        conn.execute(
            """
            INSERT INTO session_summaries (session_id, summary, updated_at)
            VALUES (?, ?, ?)
            ON CONFLICT(session_id) DO UPDATE SET
                summary = excluded.summary,
                updated_at = excluded.updated_at
            """,
            (session_id, merged, now),
        )
    return merged


def build_prompt_context(
    conn: sqlite3.Connection, user_id: str, session_id: str, recent_turns: list[str]
) -> str:
    facts = conn.execute(
        """
        SELECT fact_key, fact_value
        FROM semantic_memory
        WHERE user_id = ?
        ORDER BY fact_key ASC
        """,
        (user_id,),
    ).fetchall()
    summary_row = conn.execute(
        "SELECT summary FROM session_summaries WHERE session_id = ?",
        (session_id,),
    ).fetchone()
    episodes = conn.execute(
        """
        SELECT event
        FROM episodic_memory
        WHERE user_id = ?
        ORDER BY created_at DESC
        LIMIT 3
        """,
        (user_id,),
    ).fetchall()

    fact_lines = ", ".join(f"{r['fact_key']}={r['fact_value']}" for r in facts)
    summary_text = str(summary_row["summary"]) if summary_row else "(none)"
    episode_lines = "; ".join(str(r["event"]) for r in episodes)
    return (
        f"Facts: {fact_lines}\n"
        f"Summary: {summary_text}\n"
        f"Recent events: {episode_lines}\n"
        f"Latest turns: {' | '.join(recent_turns)}"
    )


def main() -> None:
    conn = init_memory_db()
    try:
        base_t = 1_700_000_000.0
        # Semantic memory (long-lived facts, updated in place)
        remember_fact(conn, "u-7", "tier", "pro", base_t)
        remember_fact(conn, "u-7", "timezone", "IST", base_t)
        remember_fact(conn, "u-7", "reply_style", "concise", base_t)
        remember_fact(conn, "u-7", "reply_style", "bullet_points", base_t + 10)

        # Episodic memory (events with different TTLs)
        log_episode(conn, "u-7", "OTP code sent", base_t, ttl_seconds=300)
        log_episode(conn, "u-7", "Refund #RF-12 approved", base_t + 100, ttl_seconds=86400)
        log_episode(conn, "u-7", "Onboarding completed", base_t + 200, ttl_seconds=None)

        pruned = prune_expired(conn, now=base_t + 600)
        print(f"Pruned expired episodic rows (at +600s): {pruned}")

        # Compact 5 older turns into a small rolling summary
        raw_history = [
            "User asked about invoice INV-9",
            "Agent checked billing status: paid",
            "User requested GST PDF copy",
            "Agent emailed GST PDF to user",
            "User confirmed receipt",
        ]
        summary = update_rolling_summary(
            conn, "sess-99", raw_history, now=base_t + 600, max_chars=110
        )
        print(f"\nRolling summary ({len(summary)} chars vs {len(' | '.join(raw_history))} raw chars):")
        print(f"  {summary}")

        print("\n=== Compact Context Window Sent to LLM ===")
        print(
            build_prompt_context(
                conn,
                user_id="u-7",
                session_id="sess-99",
                recent_turns=["User: Thanks! Can you also pause my renewal?"],
            )
        )
    finally:
        conn.close()


if __name__ == "__main__":
    main()
