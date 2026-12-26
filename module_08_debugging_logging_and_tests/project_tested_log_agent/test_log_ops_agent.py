# Unit test suite for Module 08 Project: Tested & JSON-Logged File-Ops Agent
# Covers happy path, sandbox escape, retry recovery, malformed payload, max_steps,
# structured JSON log integrity, and mocked/patched LLM decisions.

import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from log_ops_agent import (
    MalformedToolCallError,
    SandboxError,
    parse_decision_json,
    resolve_sandbox_path,
    run_log_ops_agent,
)


def read_json_logs(log_path):
    """Parse every line of a JSONL log file into Python dicts."""
    raw = Path(log_path).read_text(encoding="utf-8")
    return [json.loads(line) for line in raw.splitlines()]


class TestLogOpsAgent(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp_dir.cleanup)
        self.base = Path(self.tmp_dir.name)
        self.workspace = self.base / "workspace"
        self.workspace.mkdir()
        self.log_path = self.base / "logs" / "agent.jsonl"
        (self.workspace / "app.log").write_text(
            "INFO boot ok\n"
            "ERROR disk nearly full\n"
            "CRITICAL auth service 503\n",
            encoding="utf-8",
        )

    def test_happy_path_reads_counts_writes_and_finishes(self):
        planner = Mock(
            side_effect=[
                json.dumps({"action": "read_log", "args": {"path": "app.log"}}),
                json.dumps({"action": "count_errors", "args": {"path": "app.log"}}),
                json.dumps({
                    "action": "write_report",
                    "args": {"path": "reports/out.txt", "content": "2 incidents detected"},
                }),
                json.dumps({"action": "finish", "args": {"summary": "Analyzed app.log (2 errors)."}}),
            ]
        )

        result = run_log_ops_agent(
            goal="Analyze app.log",
            workspace=self.workspace,
            log_path=self.log_path,
            planner_fn=planner,
            max_steps=5,
        )

        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["steps"], 4)
        self.assertEqual(result["errors"], [])
        self.assertEqual(result["final_answer"], "Analyzed app.log (2 errors).")
        self.assertEqual(
            (self.workspace / "reports" / "out.txt").read_text(encoding="utf-8"),
            "2 incidents detected",
        )
        self.assertEqual(result["observations"][1]["observation"]["error_count"], 2)

        records = read_json_logs(self.log_path)
        events = [r["event"] for r in records]
        self.assertIn("agent_start", events)
        self.assertIn("tool_call", events)
        self.assertIn("agent_finish", events)
        for rec in records:
            for field in ("timestamp", "level", "event", "message"):
                self.assertIn(field, rec)

    def test_sandbox_helper_blocks_escape_and_absolute_paths(self):
        with self.assertRaises(SandboxError):
            resolve_sandbox_path(self.workspace, "../outside.txt")
        with self.assertRaises(SandboxError):
            resolve_sandbox_path(self.workspace, "/etc/passwd")
        with self.assertRaises(SandboxError):
            resolve_sandbox_path(self.workspace, "   ")

    def test_agent_logs_and_recovers_from_sandbox_escape(self):
        planner = Mock(
            side_effect=[
                json.dumps({"action": "read_log", "args": {"path": "../../secret.txt"}}),
                json.dumps({"action": "finish", "args": {"summary": "Stopped unsafe read."}}),
            ]
        )

        result = run_log_ops_agent(
            goal="Try reading outside workspace",
            workspace=self.workspace,
            log_path=self.log_path,
            planner_fn=planner,
        )

        self.assertEqual(result["status"], "completed")
        self.assertEqual(len(result["errors"]), 1)
        self.assertIn("Sandbox blocked", result["errors"][0])

        records = read_json_logs(self.log_path)
        blocked_events = [r for r in records if r["event"] == "sandbox_blocked"]
        self.assertEqual(len(blocked_events), 1)
        self.assertEqual(blocked_events[0]["level"], "WARNING")
        self.assertEqual(blocked_events[0]["path"], "../../secret.txt")

    def test_retry_recovery_after_transient_planner_errors(self):
        planner = Mock(
            side_effect=[
                TimeoutError("429 rate limit"),
                ConnectionError("temporary reset"),
                json.dumps({"action": "finish", "args": {"summary": "Recovered on attempt 3."}}),
            ]
        )

        result = run_log_ops_agent(
            goal="Recover from flaky planner",
            workspace=self.workspace,
            log_path=self.log_path,
            planner_fn=planner,
            max_retries=2,
        )

        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["final_answer"], "Recovered on attempt 3.")
        self.assertEqual(planner.call_count, 3)

        records = read_json_logs(self.log_path)
        retries = [r for r in records if r["event"] == "planner_retry"]
        self.assertEqual(len(retries), 2)

    def test_retry_exhaustion_returns_planner_failed(self):
        planner = Mock(side_effect=TimeoutError("API offline"))

        result = run_log_ops_agent(
            goal="Fail cleanly when API stays down",
            workspace=self.workspace,
            log_path=self.log_path,
            planner_fn=planner,
            max_retries=2,
        )

        self.assertEqual(result["status"], "planner_failed")
        self.assertIsNone(result["final_answer"])
        self.assertEqual(planner.call_count, 3)

        records = read_json_logs(self.log_path)
        failed = [r for r in records if r["event"] == "planner_failed"]
        self.assertEqual(len(failed), 1)

    def test_parse_decision_rejects_malformed_payloads(self):
        bad_payloads = [
            "{not valid json",
            '["a", "list"]',
            '{"args": {}}',
            '{"action": "delete_everything", "args": {}}',
            '{"action": "read_log", "args": "not-a-dict"}',
            123,
        ]
        for bad in bad_payloads:
            with self.assertRaises(MalformedToolCallError):
                parse_decision_json(bad)

    def test_agent_handles_malformed_payload_then_recovers(self):
        planner = Mock(
            side_effect=[
                "{bad json from model",
                json.dumps({"action": "finish", "args": {"summary": "Recovered from bad JSON."}}),
            ]
        )

        result = run_log_ops_agent(
            goal="Handle bad JSON safely",
            workspace=self.workspace,
            log_path=self.log_path,
            planner_fn=planner,
        )

        self.assertEqual(result["status"], "completed")
        self.assertEqual(len(result["errors"]), 1)
        self.assertIn("Malformed decision payload", result["errors"][0])

        records = read_json_logs(self.log_path)
        malformed_events = [r for r in records if r["event"] == "malformed_payload"]
        self.assertEqual(len(malformed_events), 1)
        self.assertEqual(malformed_events[0]["level"], "ERROR")

    def test_patch_default_llm_planner_runs_fully_offline(self):
        fake_reply = json.dumps({"action": "finish", "args": {"summary": "Patched offline response."}})
        with patch("log_ops_agent.default_llm_planner", return_value=fake_reply) as patched:
            result = run_log_ops_agent(
                goal="Use patched default planner",
                workspace=self.workspace,
                log_path=self.log_path,
            )

        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["final_answer"], "Patched offline response.")
        patched.assert_called_once()

    def test_max_steps_guard_stops_runaway_planner(self):
        planner = Mock(return_value=json.dumps({"action": "count_errors", "args": {"path": "app.log"}}))

        result = run_log_ops_agent(
            goal="Loop forever",
            workspace=self.workspace,
            log_path=self.log_path,
            planner_fn=planner,
            max_steps=3,
        )

        self.assertEqual(result["status"], "max_steps_reached")
        self.assertEqual(result["steps"], 3)
        self.assertEqual(planner.call_count, 3)

        records = read_json_logs(self.log_path)
        self.assertTrue(any(r["event"] == "agent_max_steps" for r in records))


if __name__ == "__main__":
    unittest.main(verbosity=2)
