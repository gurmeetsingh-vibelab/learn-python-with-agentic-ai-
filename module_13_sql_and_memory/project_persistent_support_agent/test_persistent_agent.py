"""Unit tests for the Persistent SQLite-Checkpointed Support Agent."""

from __future__ import annotations

from pathlib import Path
import sqlite3
import tempfile
import unittest

from persistent_agent import (
    AgentState,
    PersistentSupportAgent,
    SupportStore,
    fold_rolling_summary,
)


class FakeClock:
    def __init__(self, start: float = 1_700_000_000.0) -> None:
        self.now = start

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


class TestPersistentSupportAgent(unittest.TestCase):
    def test_crash_and_resume_skips_completed_steps(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            db_path = Path(tmp_dir) / "agent.db"

            # Attempt 1 crashes before step 3
            with SupportStore(db_path) as store1:
                agent1 = PersistentSupportAgent(store1)
                with self.assertRaises(RuntimeError):
                    agent1.run_support_workflow(
                        "sess-1",
                        "u-1",
                        "Need a refund for duplicate charge, keep it concise.",
                        crash_at_step=3,
                    )
                self.assertEqual(agent1.executed_steps_log, ["classify_intent", "load_memory"])
                self.assertEqual(store1.find_tickets_by_user("u-1"), [])

            # Attempt 2 reopens the DB on disk and resumes at step 3
            with SupportStore(db_path) as store2:
                agent2 = PersistentSupportAgent(store2)
                final = agent2.run_support_workflow(
                    "sess-1",
                    "u-1",
                    "Need a refund for duplicate charge, keep it concise.",
                )
                self.assertEqual(agent2.executed_steps_log, ["open_ticket", "compose_reply"])
                self.assertEqual(final.status, "completed")
                self.assertEqual(final.step, 4)
                self.assertIsNotNone(final.ticket_id)
                self.assertEqual(len(store2.find_tickets_by_user("u-1")), 1)
                self.assertEqual(store2.get_facts("u-1")["reply_style"], "concise")
                self.assertIn("style=concise", final.tool_outputs["reply"])
                # Step 0..4 saved = 5 total checkpoints
                self.assertEqual(store2.count_checkpoints("sess-1"), 5)

    def test_resume_after_completion_is_noop(self) -> None:
        with SupportStore(":memory:") as store:
            agent = PersistentSupportAgent(store)
            first = agent.run_support_workflow("sess-done", "u-1", "Reset my MFA please.")
            agent.executed_steps_log.clear()
            second = agent.run_support_workflow("sess-done", "u-1", "Reset my MFA please.")
            self.assertEqual(agent.executed_steps_log, [])
            self.assertEqual(first.ticket_id, second.ticket_id)
            self.assertEqual(len(store.find_tickets_by_user("u-1")), 1)

    def test_checkpoint_upsert_is_idempotent(self) -> None:
        with SupportStore(":memory:") as store:
            state = AgentState(
                session_id="s-upsert",
                user_id="u-9",
                step=2,
                status="running",
                messages=["hello"],
            )
            store.save_checkpoint(state)
            state.status = "completed"
            state.messages.append("done")
            store.save_checkpoint(state)

            self.assertEqual(store.count_checkpoints("s-upsert"), 1)
            loaded = store.load_latest_checkpoint("s-upsert")
            assert loaded is not None
            self.assertEqual(loaded.status, "completed")
            self.assertEqual(loaded.messages, ["hello", "done"])

    def test_sql_injection_is_blocked(self) -> None:
        with SupportStore(":memory:") as store:
            store.create_ticket_with_log("s1", "alice", "Private billing issue", priority=1)
            store.create_ticket_with_log("s2", "bob", "Login issue", priority=2)

            payloads = [
                "' OR '1'='1",
                "alice' OR 1=1 --",
                "'; DROP TABLE tickets; --",
            ]
            for payload in payloads:
                self.assertEqual(store.find_tickets_by_user(payload), [])

            # Original rows and table are completely untouched
            self.assertEqual(len(store.get_open_tickets()), 2)
            self.assertEqual(len(store.find_tickets_by_user("alice")), 1)

    def test_transaction_rolls_back_on_integrity_error(self) -> None:
        with SupportStore(":memory:") as store:
            # Priority CHECK allows 1..5 only; 99 must fail and leave zero audit logs
            with self.assertRaises(sqlite3.IntegrityError):
                store.create_ticket_with_log("s-bad", "u-1", "Invalid priority", priority=99)
            self.assertEqual(store.get_open_tickets(), [])
            self.assertEqual(store.get_logs("s-bad"), [])

            tid = store.create_ticket_with_log("s-ok", "u-1", "Valid ticket", priority=2)
            with self.assertRaises(sqlite3.IntegrityError):
                store.update_ticket_status("s-bad-status", tid, "invalid_status")
            self.assertEqual(store.find_tickets_by_user("u-1")[0]["status"], "open")
            self.assertEqual(store.get_logs("s-bad-status"), [])

    def test_semantic_memory_persists_across_sessions_and_updates(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            db_path = Path(tmp_dir) / "mem.db"
            with SupportStore(db_path) as store1:
                store1.remember_fact("u-7", "tier", "pro")
                store1.remember_fact("u-7", "reply_style", "concise")
                store1.remember_fact("u-7", "reply_style", "bullet_points")

            with SupportStore(db_path) as store2:
                facts = store2.get_facts("u-7")
                self.assertEqual(facts, {"reply_style": "bullet_points", "tier": "pro"})

    def test_episodic_ttl_pruning(self) -> None:
        clock = FakeClock(1000.0)
        with SupportStore(":memory:", clock=clock) as store:
            store.record_episode("u-1", "otp_sent", ttl_seconds=60.0)
            store.record_episode("u-1", "refund_approved", ttl_seconds=3600.0)
            store.record_episode("u-1", "account_created", ttl_seconds=None)

            clock.advance(60.0)
            removed = store.prune_expired_episodes()
            self.assertEqual(removed, 1)
            remaining = store.get_recent_episodes("u-1", limit=10)
            self.assertEqual(set(remaining), {"refund_approved", "account_created"})

    def test_rolling_summary_bounds_length(self) -> None:
        summary = fold_rolling_summary(
            "Turn 1: asked about invoice INV-100",
            ["Turn 2: checked billing status", "Turn 3: sent PDF receipt"],
            max_chars=50,
        )
        self.assertLessEqual(len(summary), 50)
        self.assertTrue(summary.startswith("..."))
        self.assertTrue(summary.endswith("sent PDF receipt"))

        with SupportStore(":memory:") as store:
            store.update_summary("sess-sum", ["alpha", "beta"], max_chars=40)
            updated = store.update_summary(
                "sess-sum", ["gamma long message", "final turn"], max_chars=30
            )
            self.assertLessEqual(len(updated), 30)
            self.assertTrue(updated.endswith("final turn"))

    def test_validation_and_missing_records(self) -> None:
        with SupportStore(":memory:") as store:
            self.assertIsNone(store.load_latest_checkpoint("missing"))
            self.assertFalse(store.update_ticket_status("s1", 999, "closed"))
            with self.assertRaises(ValueError):
                store.remember_fact("", "k", "v")
            with self.assertRaises(ValueError):
                store.record_episode("u-1", "bad", ttl_seconds=-5.0)
            with self.assertRaises(ValueError):
                PersistentSupportAgent(store, max_summary_chars=2)
            with self.assertRaises(ValueError):
                PersistentSupportAgent(store, recent_turns_window=0)


if __name__ == "__main__":
    unittest.main()
