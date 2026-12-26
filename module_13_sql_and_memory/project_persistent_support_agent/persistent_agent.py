"""Persistent SQLite-Checkpointed Support Agent (Module 13 Capstone).

100% Python standard library (`sqlite3`, `dataclasses`, `json`, `tempfile`, `time`).
Combines:
- Durable tickets and audit logs in SQLite (`row_factory = sqlite3.Row`)
- Strictly parameterized `?` queries (immune to SQL injection)
- Atomic transactions (`with self.conn:`) with automatic rollback on `IntegrityError`
- Composite-key `(session_id, step)` JSON checkpointing and crash recovery via upsert
- Long-term semantic facts, TTL-expiring episodic events, and bounded rolling summaries
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import asdict, dataclass, field
import json
from pathlib import Path
import sqlite3
import tempfile
import time


@dataclass
class AgentState:
    """Serializable snapshot persisted at each workflow step."""

    session_id: str
    user_id: str
    step: int
    status: str  # "running" | "completed"
    intent: str = ""
    ticket_id: int | None = None
    messages: list[str] = field(default_factory=list)
    tool_outputs: dict[str, str] = field(default_factory=dict)
    completed_steps: list[str] = field(default_factory=list)

    def to_json(self) -> str:
        return json.dumps(asdict(self), sort_keys=True)

    @classmethod
    def from_json(cls, payload: str) -> AgentState:
        raw = json.loads(payload)
        raw_ticket = raw.get("ticket_id")
        return cls(
            session_id=str(raw["session_id"]),
            user_id=str(raw["user_id"]),
            step=int(raw["step"]),
            status=str(raw["status"]),
            intent=str(raw.get("intent", "")),
            ticket_id=int(raw_ticket) if raw_ticket is not None else None,
            messages=[str(m) for m in raw.get("messages", [])],
            tool_outputs={str(k): str(v) for k, v in raw.get("tool_outputs", {}).items()},
            completed_steps=[str(s) for s in raw.get("completed_steps", [])],
        )


def fold_rolling_summary(
    existing: str, new_turns: list[str], max_chars: int = 240
) -> str:
    """Compact conversation history into a bounded rolling summary string."""
    if max_chars <= 3:
        raise ValueError("max_chars must be greater than 3")
    parts = [p.strip() for p in [existing, *new_turns] if p and p.strip()]
    merged = " | ".join(parts)
    if len(merged) <= max_chars:
        return merged
    return "..." + merged[-(max_chars - 3) :]


class SupportStore:
    """Injection-proof SQLite persistence layer for tickets, checkpoints, and memory."""

    def __init__(
        self,
        db_path: str | Path = ":memory:",
        clock: Callable[[], float] = time.time,
    ) -> None:
        self.db_path = str(db_path)
        self._clock = clock
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self.init_schema()

    def __enter__(self) -> SupportStore:
        return self

    def __exit__(self, exc_type: object, exc: object, tb: object) -> None:
        self.close()

    def close(self) -> None:
        self.conn.close()

    def init_schema(self) -> None:
        """Create all tables idempotently with CHECK/PRIMARY KEY guardrails."""
        self.conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                subject TEXT NOT NULL,
                priority INTEGER NOT NULL CHECK (priority BETWEEN 1 AND 5),
                status TEXT NOT NULL DEFAULT 'open'
                    CHECK (status IN ('open', 'in_progress', 'resolved', 'closed')),
                created_at REAL NOT NULL
            );

            CREATE TABLE IF NOT EXISTS checkpoints (
                session_id TEXT NOT NULL,
                step INTEGER NOT NULL,
                status TEXT NOT NULL,
                state_json TEXT NOT NULL,
                updated_at REAL NOT NULL,
                PRIMARY KEY (session_id, step)
            );

            CREATE TABLE IF NOT EXISTS semantic_memory (
                user_id TEXT NOT NULL,
                fact_key TEXT NOT NULL,
                fact_value TEXT NOT NULL,
                updated_at REAL NOT NULL,
                PRIMARY KEY (user_id, fact_key)
            );

            CREATE TABLE IF NOT EXISTS episodic_memory (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                event TEXT NOT NULL,
                created_at REAL NOT NULL,
                expires_at REAL
            );

            CREATE TABLE IF NOT EXISTS session_summaries (
                session_id TEXT PRIMARY KEY,
                summary TEXT NOT NULL,
                updated_at REAL NOT NULL
            );

            CREATE TABLE IF NOT EXISTS agent_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                action TEXT NOT NULL,
                detail TEXT NOT NULL,
                created_at REAL NOT NULL
            );
            """
        )
        self.conn.commit()

    # ---------------- Tickets & Audit Logs ----------------
    def create_ticket_with_log(
        self,
        session_id: str,
        user_id: str,
        subject: str,
        priority: int,
    ) -> int:
        """Atomically insert a ticket and an audit log entry inside one transaction."""
        now = self._clock()
        with self.conn:
            cur = self.conn.execute(
                """
                INSERT INTO tickets (user_id, subject, priority, status, created_at)
                VALUES (?, ?, ?, 'open', ?)
                """,
                (user_id, subject, priority, now),
            )
            assert cur.lastrowid is not None
            ticket_id = int(cur.lastrowid)
            self.conn.execute(
                """
                INSERT INTO agent_logs (session_id, action, detail, created_at)
                VALUES (?, ?, ?, ?)
                """,
                (
                    session_id,
                    "create_ticket",
                    f"ticket_id={ticket_id} user_id={user_id} priority={priority}",
                    now,
                ),
            )
        return ticket_id

    def update_ticket_status(
        self, session_id: str, ticket_id: int, new_status: str
    ) -> bool:
        """Atomically update a ticket status and record an audit log entry."""
        now = self._clock()
        with self.conn:
            cur = self.conn.execute(
                "UPDATE tickets SET status = ? WHERE id = ?",
                (new_status, ticket_id),
            )
            if cur.rowcount == 0:
                return False
            self.conn.execute(
                """
                INSERT INTO agent_logs (session_id, action, detail, created_at)
                VALUES (?, ?, ?, ?)
                """,
                (
                    session_id,
                    "update_ticket",
                    f"ticket_id={ticket_id} status={new_status}",
                    now,
                ),
            )
        return True

    def find_tickets_by_user(self, user_id: str) -> list[dict[str, object]]:
        """Injection-safe lookup returning all tickets for an exact user_id."""
        rows = self.conn.execute(
            """
            SELECT id, user_id, subject, priority, status, created_at
            FROM tickets
            WHERE user_id = ?
            ORDER BY priority ASC, id ASC
            """,
            (user_id,),
        ).fetchall()
        return [dict(row) for row in rows]

    def get_open_tickets(self, limit: int = 10) -> list[dict[str, object]]:
        rows = self.conn.execute(
            """
            SELECT id, user_id, subject, priority, status, created_at
            FROM tickets
            WHERE status = 'open'
            ORDER BY priority ASC, id ASC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
        return [dict(row) for row in rows]

    def log_action(self, session_id: str, action: str, detail: str) -> None:
        with self.conn:
            self.conn.execute(
                """
                INSERT INTO agent_logs (session_id, action, detail, created_at)
                VALUES (?, ?, ?, ?)
                """,
                (session_id, action, detail, self._clock()),
            )

    def get_logs(self, session_id: str) -> list[dict[str, object]]:
        rows = self.conn.execute(
            """
            SELECT id, session_id, action, detail, created_at
            FROM agent_logs
            WHERE session_id = ?
            ORDER BY id ASC
            """,
            (session_id,),
        ).fetchall()
        return [dict(row) for row in rows]

    # ---------------- Checkpoints ----------------
    def save_checkpoint(self, state: AgentState) -> None:
        """Upsert an AgentState snapshot by composite primary key (session_id, step)."""
        with self.conn:
            self.conn.execute(
                """
                INSERT INTO checkpoints (session_id, step, status, state_json, updated_at)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(session_id, step) DO UPDATE SET
                    status = excluded.status,
                    state_json = excluded.state_json,
                    updated_at = excluded.updated_at
                """,
                (
                    state.session_id,
                    state.step,
                    state.status,
                    state.to_json(),
                    self._clock(),
                ),
            )

    def load_latest_checkpoint(self, session_id: str) -> AgentState | None:
        row = self.conn.execute(
            """
            SELECT state_json
            FROM checkpoints
            WHERE session_id = ?
            ORDER BY step DESC
            LIMIT 1
            """,
            (session_id,),
        ).fetchone()
        return AgentState.from_json(str(row["state_json"])) if row is not None else None

    def count_checkpoints(self, session_id: str) -> int:
        row = self.conn.execute(
            "SELECT COUNT(*) FROM checkpoints WHERE session_id = ?",
            (session_id,),
        ).fetchone()
        return int(row[0])

    # ---------------- Long-Term Memory & Summaries ----------------
    def remember_fact(self, user_id: str, key: str, value: str) -> None:
        """Upsert a durable semantic user fact or preference."""
        if not user_id or not key:
            raise ValueError("user_id and key must be non-empty")
        with self.conn:
            self.conn.execute(
                """
                INSERT INTO semantic_memory (user_id, fact_key, fact_value, updated_at)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(user_id, fact_key) DO UPDATE SET
                    fact_value = excluded.fact_value,
                    updated_at = excluded.updated_at
                """,
                (user_id, key, value, self._clock()),
            )

    def get_facts(self, user_id: str) -> dict[str, str]:
        rows = self.conn.execute(
            """
            SELECT fact_key, fact_value
            FROM semantic_memory
            WHERE user_id = ?
            ORDER BY fact_key ASC
            """,
            (user_id,),
        ).fetchall()
        return {str(row["fact_key"]): str(row["fact_value"]) for row in rows}

    def record_episode(
        self, user_id: str, event: str, ttl_seconds: float | None = None
    ) -> None:
        """Append a time-stamped episodic event with optional TTL expiration."""
        if ttl_seconds is not None and ttl_seconds < 0:
            raise ValueError("ttl_seconds cannot be negative")
        now = self._clock()
        expires_at = None if ttl_seconds is None else now + ttl_seconds
        with self.conn:
            self.conn.execute(
                """
                INSERT INTO episodic_memory (user_id, event, created_at, expires_at)
                VALUES (?, ?, ?, ?)
                """,
                (user_id, event, now, expires_at),
            )

    def get_recent_episodes(self, user_id: str, limit: int = 5) -> list[str]:
        rows = self.conn.execute(
            """
            SELECT event
            FROM episodic_memory
            WHERE user_id = ?
            ORDER BY created_at DESC, id DESC
            LIMIT ?
            """,
            (user_id, limit),
        ).fetchall()
        return [str(row["event"]) for row in rows]

    def prune_expired_episodes(self, now: float | None = None) -> int:
        """Delete episodic memories whose expires_at timestamp is <= now."""
        cutoff = self._clock() if now is None else now
        with self.conn:
            cur = self.conn.execute(
                """
                DELETE FROM episodic_memory
                WHERE expires_at IS NOT NULL AND expires_at <= ?
                """,
                (cutoff,),
            )
        return cur.rowcount

    def get_summary(self, session_id: str) -> str:
        row = self.conn.execute(
            "SELECT summary FROM session_summaries WHERE session_id = ?",
            (session_id,),
        ).fetchone()
        return str(row["summary"]) if row is not None else ""

    def update_summary(
        self, session_id: str, new_turns: list[str], max_chars: int = 240
    ) -> str:
        existing = self.get_summary(session_id)
        updated = fold_rolling_summary(existing, new_turns, max_chars=max_chars)
        with self.conn:
            self.conn.execute(
                """
                INSERT INTO session_summaries (session_id, summary, updated_at)
                VALUES (?, ?, ?)
                ON CONFLICT(session_id) DO UPDATE SET
                    summary = excluded.summary,
                    updated_at = excluded.updated_at
                """,
                (session_id, updated, self._clock()),
            )
        return updated


class PersistentSupportAgent:
    """Multi-step support agent that survives crashes and remembers users across days."""

    def __init__(
        self,
        store: SupportStore,
        *,
        max_summary_chars: int = 240,
        recent_turns_window: int = 2,
        episode_ttl_seconds: float = 86_400.0 * 7,
    ) -> None:
        if max_summary_chars <= 3:
            raise ValueError("max_summary_chars must be > 3")
        if recent_turns_window < 1:
            raise ValueError("recent_turns_window must be >= 1")
        self.store = store
        self.max_summary_chars = max_summary_chars
        self.recent_turns_window = recent_turns_window
        self.episode_ttl_seconds = episode_ttl_seconds
        self.executed_steps_log: list[str] = []

    @staticmethod
    def _classify_intent(message: str) -> tuple[str, int]:
        low = message.lower()
        if any(word in low for word in ("refund", "billing", "charge", "invoice")):
            return ("billing", 1)
        if any(word in low for word in ("mfa", "password", "login", "locked")):
            return ("account_access", 2)
        return ("general_support", 3)

    def build_context(self, session_id: str, user_id: str, messages: list[str]) -> str:
        """Assemble a compact prompt context from facts, summary, episodes, and latest turns."""
        facts = self.store.get_facts(user_id)
        summary = self.store.get_summary(session_id) or "(none)"
        episodes = self.store.get_recent_episodes(user_id, limit=3)
        recent = messages[-self.recent_turns_window :]
        facts_str = ", ".join(f"{k}={v}" for k, v in facts.items()) or "(none)"
        episodes_str = "; ".join(episodes) or "(none)"
        return (
            f"Facts: {facts_str}\n"
            f"Summary: {summary}\n"
            f"Episodes: {episodes_str}\n"
            f"Recent: {' | '.join(recent)}"
        )

    def extract_preferences(self, user_id: str, message: str) -> None:
        """Simple deterministic preference extraction into semantic memory."""
        low = message.lower()
        if "bullet" in low:
            self.store.remember_fact(user_id, "reply_style", "bullet_points")
        elif "concise" in low or "short" in low:
            self.store.remember_fact(user_id, "reply_style", "concise")
        if "timezone" in low and "ist" in low:
            self.store.remember_fact(user_id, "timezone", "IST")

    def run_support_workflow(
        self,
        session_id: str,
        user_id: str,
        user_message: str,
        *,
        crash_at_step: int | None = None,
    ) -> AgentState:
        """Execute a 4-step checkpointed workflow; resumes seamlessly after a crash."""
        self.store.prune_expired_episodes()
        state = self.store.load_latest_checkpoint(session_id)
        if state is None:
            state = AgentState(
                session_id=session_id,
                user_id=user_id,
                step=0,
                status="running",
                messages=[f"User: {user_message}"],
            )
            self.store.save_checkpoint(state)
            self.store.log_action(session_id, "start", f"user_id={user_id}")
        else:
            self.store.log_action(session_id, "resume", f"from_step={state.step}")

        step_defs = [
            "classify_intent",
            "load_memory",
            "open_ticket",
            "compose_reply",
        ]

        while state.step < len(step_defs):
            next_step = state.step + 1
            step_name = step_defs[state.step]
            if crash_at_step == next_step:
                self.store.log_action(session_id, "crash", f"before_step={next_step}")
                raise RuntimeError(
                    f"Simulated crash in session={session_id} before step {next_step} ({step_name})"
                )

            if step_name == "classify_intent":
                intent, priority = self._classify_intent(user_message)
                state.intent = intent
                state.tool_outputs["priority"] = str(priority)
                self.extract_preferences(user_id, user_message)
            elif step_name == "load_memory":
                context = self.build_context(session_id, user_id, state.messages)
                state.tool_outputs["context"] = context
            elif step_name == "open_ticket":
                priority = int(state.tool_outputs.get("priority", "3"))
                ticket_id = self.store.create_ticket_with_log(
                    session_id=session_id,
                    user_id=user_id,
                    subject=f"[{state.intent}] {user_message[:60]}",
                    priority=priority,
                )
                state.ticket_id = ticket_id
                self.store.record_episode(
                    user_id,
                    f"Opened ticket #{ticket_id} ({state.intent})",
                    ttl_seconds=self.episode_ttl_seconds,
                )
            elif step_name == "compose_reply":
                facts = self.store.get_facts(user_id)
                style = facts.get("reply_style", "standard")
                reply = (
                    f"Ticket #{state.ticket_id} created for {state.intent} "
                    f"(style={style}). We are on it."
                )
                state.tool_outputs["reply"] = reply
                state.messages.append(f"Agent: {reply}")
                # Fold older turns into rolling summary so history stays bounded.
                overflow = state.messages[: -self.recent_turns_window]
                if overflow:
                    self.store.update_summary(
                        session_id, overflow, max_chars=self.max_summary_chars
                    )
                else:
                    self.store.update_summary(
                        session_id,
                        [f"Resolved intake for ticket #{state.ticket_id}"],
                        max_chars=self.max_summary_chars,
                    )
                state.status = "completed"

            state.step = next_step
            state.completed_steps.append(step_name)
            self.executed_steps_log.append(step_name)
            self.store.save_checkpoint(state)
            self.store.log_action(session_id, "step_saved", f"step={next_step}:{step_name}")

        return state


def main() -> None:
    """Demonstrate durability, crash recovery, SQL injection safety, and long-term memory."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        db_path = Path(tmp_dir) / "support_agent.db"

        # Seed long-term semantic preference in Session 1
        with SupportStore(db_path) as store:
            store.remember_fact("user-asha", "tier", "pro")
            store.record_episode("user-asha", "Temporary OTP sent", ttl_seconds=0)
            agent = PersistentSupportAgent(store, max_summary_chars=140)

            print("=== Run 1: Crashes before step 3 (open_ticket) ===")
            try:
                agent.run_support_workflow(
                    "sess-900",
                    "user-asha",
                    "Billing double charge! Please reply in concise style.",
                    crash_at_step=3,
                )
            except RuntimeError as exc:
                print(f"[CRASH] {exc}")
            print(f"Executed before crash: {agent.executed_steps_log}")

        # Process "restarts" with a brand-new connection & agent instance
        with SupportStore(db_path) as store:
            agent = PersistentSupportAgent(store, max_summary_chars=140)
            print("\n=== Run 2: Restarts & Resumes from SQLite ===")
            final_state = agent.run_support_workflow(
                "sess-900",
                "user-asha",
                "Billing double charge! Please reply in concise style.",
            )
            print(f"Executed on resume:    {agent.executed_steps_log}")
            print(f"Final status:          {final_state.status} (ticket #{final_state.ticket_id})")
            print(f"Final reply:           {final_state.tool_outputs['reply']}")
            print(f"Semantic facts:        {store.get_facts('user-asha')}")
            print(f"Rolling summary:       {store.get_summary('sess-900')}")
            print(f"Checkpoints stored:    {store.count_checkpoints('sess-900')}")

            print("\n=== SQL Injection Defense Check ===")
            leaked = store.find_tickets_by_user("' OR '1'='1")
            print(f"Injected lookup leaked: {leaked}")


if __name__ == "__main__":
    main()
