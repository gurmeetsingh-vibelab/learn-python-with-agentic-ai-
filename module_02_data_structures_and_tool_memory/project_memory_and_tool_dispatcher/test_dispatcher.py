"""Unit tests for Module 02 Tool-Dispatching Agent with Working Memory."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dispatcher


class TestToolDispatcher(unittest.TestCase):
    def setUp(self) -> None:
        self.registry = dispatcher.build_tool_registry()
        self.allowed = {"search_runbook", "query_metrics"}
        self.seen: set[str] = set()
        self.audit: list[tuple[int, str, str]] = []

    def test_valid_and_duplicate_tool_call(self) -> None:
        call = '{"tool": "query_metrics", "args": {"service": "auth"}}'
        first = dispatcher.execute_json_tool_call(call, self.registry, self.allowed, self.seen, self.audit)
        second = dispatcher.execute_json_tool_call(call, self.registry, self.allowed, self.seen, self.audit)
        self.assertIn("Metrics[auth]", first["content"])
        self.assertIn("SKIPPED", second["content"])
        self.assertEqual(self.audit, [(1, "query_metrics", "ok"), (2, "query_metrics", "skipped_duplicate")])

    def test_rbac_denies_restricted_tool(self) -> None:
        call = '{"tool": "restart_service", "args": {"service": "auth"}}'
        res = dispatcher.execute_json_tool_call(call, self.registry, self.allowed, self.seen, self.audit)
        self.assertIn("DENIED", res["content"])
        self.assertEqual(self.audit[0][2], "denied_rbac")

    def test_malformed_json_does_not_crash(self) -> None:
        res = dispatcher.execute_json_tool_call("{oops", self.registry, self.allowed, self.seen, self.audit)
        self.assertIn("ERROR: Malformed JSON", res["content"])
        self.assertEqual(self.audit[0][2], "error_json")

    def test_unknown_tool_handled_safely(self) -> None:
        res = dispatcher.execute_json_tool_call(
            '{"tool": "drop_db", "args": {}}', self.registry, self.allowed, self.seen, self.audit
        )
        self.assertIn("Unknown tool", res["content"])
        self.assertEqual(self.audit[0][2], "error_unknown_tool")

    def test_trim_messages_keeps_system_and_latest_within_budget(self) -> None:
        messages = [
            {"role": "system", "content": "12345678"},  # 2 tokens
            {"role": "user", "content": "1234567890123456"},  # 4 tokens
            {"role": "assistant", "content": "12345678"},  # 2 tokens
            {"role": "user", "content": "12345678"},  # 2 tokens
        ]
        trimmed = dispatcher.trim_messages_to_budget(messages, max_tokens=6)
        self.assertEqual([m["role"] for m in trimmed], ["system", "assistant", "user"])


if __name__ == "__main__":
    unittest.main()
