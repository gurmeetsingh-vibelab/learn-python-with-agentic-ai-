"""Unit tests for Module 04 Typed Multi-Tool Agent SDK."""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sdk


class TestTypedAgentSDK(unittest.TestCase):
    def setUp(self) -> None:
        self.tools = sdk.build_default_tools()

    def test_recovers_from_invalid_json_and_missing_args(self) -> None:
        provider = sdk.ScriptedLLMProvider([
            "not json at all",
            json.dumps({"type": "tool_call", "tool": "check_service", "args": {}}),  # missing 'service'
            json.dumps({"type": "tool_call", "tool": "check_service", "args": {"service": "auth"}}),
            json.dumps({"type": "final", "answer": "Auth checked."}),
        ])
        agent = sdk.TypedAgent(provider, self.tools, "System")
        report = agent.run("Check auth", max_steps=6)
        self.assertTrue(report.completed)
        self.assertEqual(report.steps_used, 4)
        self.assertEqual(report.tool_history, ["check_service"])
        self.assertEqual(report.final_answer, "Auth checked.")

    def test_unknown_tool_returns_observation_and_continues(self) -> None:
        provider = sdk.ScriptedLLMProvider([
            json.dumps({"type": "tool_call", "tool": "nonexistent", "args": {}}),
            json.dumps({"type": "final", "answer": "Recovered after unknown tool."}),
        ])
        report = sdk.TypedAgent(provider, self.tools, "System").run("Test", max_steps=4)
        self.assertTrue(report.completed)
        self.assertEqual(report.tool_history, [])

    def test_swappable_heuristic_provider_runs_end_to_end(self) -> None:
        report = sdk.TypedAgent(sdk.HeuristicLLMProvider(), self.tools, "System").run("Check checkout")
        self.assertTrue(report.completed)
        self.assertEqual(report.tool_history, ["check_service"])
        self.assertIn("healthy", report.final_answer)

    def test_max_steps_limit_returns_incomplete_report(self) -> None:
        provider = sdk.ScriptedLLMProvider([
            json.dumps({"type": "tool_call", "tool": "check_service", "args": {"service": "a"}}),
            json.dumps({"type": "tool_call", "tool": "check_service", "args": {"service": "b"}}),
        ])
        report = sdk.TypedAgent(provider, self.tools, "System").run("Loop", max_steps=2)
        self.assertFalse(report.completed)
        self.assertEqual(report.steps_used, 2)


if __name__ == "__main__":
    unittest.main()
