# Comprehensive unittest suite for Module 15 Project: MCP + HITL Ops Graph Agent.

from __future__ import annotations

import io
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ops_graph_agent import (  # noqa: E402
    INVALID_PARAMS,
    METHOD_NOT_FOUND,
    PARSE_ERROR,
    DoubleResumeError,
    MCPClient,
    OpsGraphAgent,
    OpsMCPServer,
    OpsState,
    RecursionLimitError,
    SQLiteCheckpointStore,
    UnknownResumeTokenError,
    encode_frame,
)


class TestOpsGraphAgent(unittest.TestCase):
    def setUp(self) -> None:
        self.server = OpsMCPServer()
        self.client = MCPClient(transport=self.server.handle_frame)
        self.store = SQLiteCheckpointStore(":memory:")
        self.agent = OpsGraphAgent(mcp_client=self.client, store=self.store)

    def tearDown(self) -> None:
        self.store.close()

    def test_read_only_auto_executes_without_interrupt(self) -> None:
        res = self.agent.start("s-ro", "Check latency metrics", service="auth")
        self.assertEqual(res.status, "completed")
        self.assertIsNone(res.interrupt)
        self.assertEqual(res.state.history, ("diagnose", "plan", "execute_tool", "verify", "finish"))
        self.assertIn("error_rate=0.1%", res.state.final_summary)
        self.assertEqual(len(self.store.list_audit()), 0)

    def test_write_action_interrupts_then_approves_and_executes(self) -> None:
        paused = self.agent.start("s-rw", "Restart degraded payments", service="payments")
        self.assertEqual(paused.status, "interrupted")
        self.assertIsNotNone(paused.interrupt)
        assert paused.interrupt is not None
        self.assertEqual(paused.interrupt.tool_name, "restart_service")
        self.assertEqual(paused.interrupt.risk_level, "write")
        # Only read-only diagnose call ran before approval.
        self.assertEqual([name for name, _ in self.server.executed_calls], ["check_service"])

        done = self.agent.resume(
            paused.interrupt.resume_token,
            approved=True,
            reviewer="alice",
            note="Approved restart",
        )
        self.assertEqual(done.status, "completed")
        self.assertIn("Restarted payments", done.state.final_summary)
        self.assertEqual(
            [name for name, _ in self.server.executed_calls],
            ["check_service", "restart_service"],
        )
        audit = self.store.list_audit()
        self.assertEqual(len(audit), 1)
        self.assertEqual(audit[0].decision, "approved")
        self.assertEqual(audit[0].reviewer, "alice")

    def test_destructive_action_reject_skips_execution_and_audits(self) -> None:
        paused = self.agent.start("s-del", "Deploy release to prod", service="payments")
        assert paused.interrupt is not None
        self.assertEqual(paused.interrupt.risk_level, "destructive")

        done = self.agent.resume(
            paused.interrupt.resume_token,
            approved=False,
            reviewer="bob",
            note="Freeze window",
        )
        self.assertEqual(done.status, "completed")
        self.assertIn("Rejected deploy_prod by bob", done.state.final_summary)
        self.assertEqual([name for name, _ in self.server.executed_calls], ["check_service"])
        audit = self.store.list_audit()
        self.assertEqual(audit[0].decision, "rejected")
        self.assertEqual(audit[0].note, "Freeze window")

    def test_double_resume_and_unknown_token_blocked(self) -> None:
        paused = self.agent.start("s-dup", "Issue refund for order", service="payments")
        assert paused.interrupt is not None
        token = paused.interrupt.resume_token

        self.agent.resume(token, approved=True, reviewer="carol")
        with self.assertRaises(DoubleResumeError):
            self.agent.resume(token, approved=True, reviewer="carol")

        with self.assertRaises(UnknownResumeTokenError):
            self.agent.resume("tok_does_not_exist", approved=True, reviewer="carol")

    def test_sqlite_cross_instance_crash_recovery(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "ops_state.db")

            # Process 1 pauses and exits.
            store1 = SQLiteCheckpointStore(db_path)
            agent1 = OpsGraphAgent(MCPClient(self.server.handle_frame), store1)
            paused = agent1.start("s-crash", "Issue refund", service="payments")
            assert paused.interrupt is not None
            token = paused.interrupt.resume_token
            store1.close()

            # Process 2 boots fresh against the same SQLite DB and resumes.
            store2 = SQLiteCheckpointStore(db_path)
            agent2 = OpsGraphAgent(MCPClient(self.server.handle_frame), store2)
            done = agent2.resume(token, approved=True, reviewer="dave", note="Recovered")
            store2.close()

            self.assertEqual(done.status, "completed")
            self.assertIn("Refunded $120.00", done.state.final_summary)

    def test_cyclic_self_correction_and_recursion_limit(self) -> None:
        attempts_seen: list[int] = []

        def flaky_planner(state: OpsState) -> tuple[str, dict[str, object]]:
            attempts_seen.append(state.attempts)
            return "query_metrics", {"service": state.service}

        def verify_second_try(state: OpsState) -> bool:
            return state.attempts >= 2

        cyclic_agent = OpsGraphAgent(
            mcp_client=self.client,
            store=self.store,
            planner=flaky_planner,
            verifier=verify_second_try,
        )
        res = cyclic_agent.start("s-cycle", "Check metrics", service="auth", max_attempts=3)
        self.assertEqual(res.status, "completed")
        self.assertEqual(res.state.attempts, 2)
        self.assertTrue(res.state.verified)
        self.assertEqual(attempts_seen, [0, 1])

        with self.assertRaises(RecursionLimitError):
            cyclic_agent.start("s-guard", "Check metrics", service="auth", max_attempts=5, max_steps=3)

    def test_jsonrpc_and_mcp_protocol_errors_and_stdio(self) -> None:
        bad_json = json.loads(self.server.handle_frame("{not-json\n"))
        self.assertEqual(bad_json["error"]["code"], PARSE_ERROR)

        bad_method = json.loads(
            self.server.handle_frame(encode_frame({"jsonrpc": "2.0", "id": 1, "method": "nope"}))
        )
        self.assertEqual(bad_method["error"]["code"], METHOD_NOT_FOUND)

        bad_tool = json.loads(
            self.server.handle_frame(
                encode_frame({
                    "jsonrpc": "2.0",
                    "id": 2,
                    "method": "tools/call",
                    "params": {"name": "ghost_tool", "arguments": {}},
                })
            )
        )
        self.assertEqual(bad_tool["error"]["code"], INVALID_PARAMS)

        schema_err = self.client.call_tool("restart_service", {"service": "auth", "replicas": "three"})
        self.assertTrue(schema_err["isError"])
        self.assertIn("must be integer", schema_err["content"][0]["text"])

        in_stream = io.StringIO(
            encode_frame({"jsonrpc": "2.0", "id": 10, "method": "tools/list"})
            + "\n"
            + encode_frame({"jsonrpc": "2.0", "id": 11, "method": "initialize"})
        )
        out_stream = io.StringIO()
        count = self.server.serve_stdio(in_stream, out_stream)
        self.assertEqual(count, 2)
        self.assertEqual(len(out_stream.getvalue().splitlines()), 2)

    def test_unknown_tool_fails_safe_as_destructive(self) -> None:
        self.assertEqual(self.client.risk_of("totally_unknown_tool"), "destructive")


if __name__ == "__main__":
    unittest.main(verbosity=2)
