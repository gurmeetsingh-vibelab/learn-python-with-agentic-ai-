"""Unit tests for Module 07 Decoupled Ops Agent over MCP + State Graph + HITL."""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ops_graph_agent as ops


class TestOpsGraphAgent(unittest.TestCase):
    def test_mcp_lists_tools_and_enforces_hitl_approve_cycle(self) -> None:
        client = ops.MCPClient(ops.build_demo_mcp_server())
        tool_names = {t["name"] for t in client.list_tools()}
        self.assertEqual(tool_names, {"read_logs", "read_metrics", "restart_service"})

        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "ops.db"
            db1 = ops.OpsCheckpointDB(db_path)
            agent1 = ops.OpsGraphAgent(client, db1)
            paused = agent1.start_remediation("t-1", "checkout-api")
            self.assertEqual(paused["status"], "PAUSED_FOR_APPROVAL")
            db1.close()

            # Simulate process restart with new DB & agent instance
            db2 = ops.OpsCheckpointDB(db_path)
            agent2 = ops.OpsGraphAgent(client, db2)
            done = agent2.resume_remediation("t-1", approved=True, reviewer="alice")
            self.assertEqual(done["status"], "COMPLETED")
            state = done["state"]
            self.assertEqual(state["attempts"], 2)  # type: ignore[index]
            self.assertTrue(state["verified_healthy"])  # type: ignore[index]
            self.assertIn("execute_fix#2", state["trace"])  # type: ignore[index]
            db2.close()

    def test_rejection_stops_without_executing_high_risk_tool(self) -> None:
        client = ops.MCPClient(ops.build_demo_mcp_server())
        with tempfile.TemporaryDirectory() as tmp:
            db = ops.OpsCheckpointDB(Path(tmp) / "ops.db")
            agent = ops.OpsGraphAgent(client, db)
            agent.start_remediation("t-2", "billing-api")
            res = agent.resume_remediation("t-2", approved=False, reviewer="bob")
            self.assertEqual(res["status"], "REJECTED")
            self.assertEqual(res["state"]["attempts"], 0)  # type: ignore[index]

            with self.assertRaises(RuntimeError):
                agent.resume_remediation("t-2", approved=True, reviewer="bob")
            db.close()


if __name__ == "__main__":
    unittest.main()
