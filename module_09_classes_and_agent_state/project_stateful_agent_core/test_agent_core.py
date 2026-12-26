# Unit test suite for Module 09 Project: Stateful Agent Core

from dataclasses import FrozenInstanceError
from pathlib import Path
import tempfile
import unittest

from agent_core import (
    AgentSession,
    AgentState,
    AuditEvent,
    BudgetGuard,
    MemoryStore,
    Message,
    ToolRegistry,
    restore_session,
    snapshot_from_json,
    snapshot_to_json,
    update_snapshot_metadata,
)


class TestStatefulAgentCore(unittest.TestCase):
    def setUp(self):
        self.tools = ToolRegistry()
        self.tools.register("echo", lambda text: f"ECHO:{text}")
        self.tools.register("boom", lambda _text: (_ for _ in ()).throw(ValueError("bad input")))
        self.state = AgentState(
            session_id="sess-test",
            goal="Verify stateful agent core",
            metadata={"env": "test"},
        )
        self.budget = BudgetGuard(max_steps=3, token_limit=100)
        self.memory = MemoryStore()

    def test_total_sessions_created_increments_per_instance(self):
        before = AgentSession.total_sessions_created
        s1 = AgentSession(AgentState("a", "g1"), BudgetGuard(), MemoryStore(), self.tools)
        s2 = AgentSession(AgentState("b", "g2"), BudgetGuard(), MemoryStore(), self.tools)
        self.assertEqual(AgentSession.total_sessions_created, before + 2)
        self.assertIsNot(s1.state, s2.state)
        self.assertIsNot(s1.memory, s2.memory)

    def test_budget_guard_validates_limits_and_blocks_bool(self):
        for bad in (0, -2, True, False, "5"):
            with self.assertRaises(ValueError):
                BudgetGuard(max_steps=bad)
            with self.assertRaises(ValueError):
                BudgetGuard(token_limit=bad)
        with self.assertRaises(ValueError):
            self.budget.consume(tokens=-1)

    def test_budget_guard_enforces_token_limit(self):
        self.budget.consume(tokens=60)
        self.assertEqual(self.budget.remaining_steps, 2)
        self.assertEqual(self.budget.remaining_tokens, 40)
        with self.assertRaises(RuntimeError):
            self.budget.consume(tokens=50)

    def test_memory_store_returns_defensive_copy(self):
        self.memory.add("user", "hello", tokens=5)
        leaked = self.memory.messages
        leaked.append(Message("attacker", "injected", tokens=999))
        self.assertEqual(self.memory.count, 1)
        self.assertEqual(self.memory.total_tokens, 5)

    def test_tool_registry_handles_unknown_and_crashing_tools(self):
        ok_res = self.tools.execute("echo", "hi", tokens_cost=10)
        self.assertTrue(ok_res.ok)
        self.assertEqual(ok_res.output, "ECHO:hi")

        unknown = self.tools.execute("missing", "x")
        self.assertFalse(unknown.ok)
        self.assertIn("Unknown tool", unknown.error)

        crashed = self.tools.execute("boom", "x")
        self.assertFalse(crashed.ok)
        self.assertIn("ValueError: bad input", crashed.error)

    def test_agent_state_uses_independent_default_factory_containers(self):
        s_a = AgentState("s-a", "goal a")
        s_b = AgentState("s-b", "goal b")
        s_a.metadata["owner"] = "ops"
        s_a.events.append(AuditEvent(step=1, event_type="init", detail="started"))
        self.assertIsNot(s_a.messages, s_b.messages)
        self.assertIsNot(s_a.results, s_b.results)
        self.assertIsNot(s_a.events, s_b.events)
        self.assertEqual(s_b.metadata, {})

    def test_frozen_audit_event_and_snapshot_block_mutation(self):
        session = AgentSession(self.state, self.budget, self.memory, self.tools)
        ev = AuditEvent(step=1, event_type="test", detail="original")
        with self.assertRaises(FrozenInstanceError):
            ev.detail = "tampered"

        snap = session.snapshot()
        with self.assertRaises(FrozenInstanceError):
            snap.status = "hacked"

    def test_run_tool_updates_budget_memory_state_and_audit(self):
        session = AgentSession(self.state, self.budget, self.memory, self.tools)
        session.record_user_prompt("run echo", tokens=5)
        result = session.run_tool("echo", "ping", tokens_cost=20)
        self.assertTrue(result.ok)
        self.assertEqual(session.budget.steps_used, 1)
        self.assertEqual(session.budget.tokens_used, 20)
        self.assertEqual(session.memory.count, 2)
        self.assertEqual(len(session.state.results), 1)
        self.assertEqual(len(session.state.events), 2)

    def test_run_tool_marks_session_budget_exhausted(self):
        tiny_budget = BudgetGuard(max_steps=1, token_limit=50)
        session = AgentSession(self.state, tiny_budget, self.memory, self.tools)
        first = session.run_tool("echo", "one", tokens_cost=10)
        self.assertTrue(first.ok)
        second = session.run_tool("echo", "two", tokens_cost=10)
        self.assertFalse(second.ok)
        self.assertEqual(session.state.status, "budget_exhausted")
        self.assertEqual(session.state.events[-1].event_type, "budget_blocked")

    def test_snapshot_json_round_trip_and_replace_helper(self):
        session = AgentSession(self.state, self.budget, self.memory, self.tools)
        session.run_tool("echo", "save-me", tokens_cost=15)
        snap = session.snapshot()
        updated = update_snapshot_metadata(snap, "region", "ap-south")
        self.assertEqual(dict(snap.metadata_items), {"env": "test"})
        self.assertEqual(dict(updated.metadata_items), {"env": "test", "region": "ap-south"})

        raw = snapshot_to_json(updated)
        rebuilt = snapshot_from_json(raw)
        self.assertEqual(rebuilt, updated)

    def test_save_and_restore_session_preserves_remaining_budget(self):
        session = AgentSession(self.state, self.budget, self.memory, self.tools)
        session.record_user_prompt("start", tokens=5)
        session.run_tool("echo", "step1", tokens_cost=25)

        with tempfile.TemporaryDirectory() as tmp_dir:
            path = Path(tmp_dir) / "state.json"
            session.save_snapshot(path)
            loaded = snapshot_from_json(path.read_text(encoding="utf-8"))

        resumed = restore_session(loaded, self.tools)
        self.assertEqual(resumed.budget.steps_used, 1)
        self.assertEqual(resumed.budget.remaining_steps, 2)
        self.assertEqual(resumed.budget.tokens_used, 25)
        resumed.run_tool("echo", "step2", tokens_cost=15)
        resumed.finish("done")
        self.assertEqual(resumed.state.status, "completed")
        self.assertEqual(session.state.status, "running")

    def test_finished_session_blocks_further_tool_calls(self):
        session = AgentSession(self.state, self.budget, self.memory, self.tools)
        session.finish("all done")
        with self.assertRaises(RuntimeError):
            session.run_tool("echo", "nope", tokens_cost=10)


if __name__ == "__main__":
    unittest.main(verbosity=2)
