# Lesson 41 Example: Mocking & Deterministic Tests
# Agentic AI Tie-In: Testing agents offline with zero API cost using fakes, Mock, patch & side_effect

import json
import unittest
from unittest.mock import Mock, patch


# --- Simulated production dependency (blocked in offline tests!) ---
def call_live_llm(prompt):
    """Stand-in for a live LLM HTTP API call."""
    raise RuntimeError("Live LLM API disabled during offline unit tests!")


def decide_with_retry(prompt, llm_fn=None, max_attempts=3):
    """Call llm_fn (or call_live_llm by default), retrying transient errors."""
    chosen_fn = call_live_llm if llm_fn is None else llm_fn
    last_error = None

    for attempt in range(1, max_attempts + 1):
        try:
            raw_reply = chosen_fn(prompt)
            data = json.loads(raw_reply)
            return {
                "status": "ok",
                "action": data["action"],
                "attempts": attempt,
            }
        except (TimeoutError, ConnectionError) as exc:
            last_error = str(exc)

    return {
        "status": "error",
        "error": last_error,
        "attempts": max_attempts,
    }


# --- Minimal class syntax for unittest (full OOP is covered in Module 09) ---
class TestMockedAgent(unittest.TestCase):
    def test_dependency_injection_with_fake_callable(self):
        # Plain function fake: simple, readable, zero magic
        def fake_llm(prompt):
            return '{"action": "search_docs"}'

        result = decide_with_retry("Check outage", llm_fn=fake_llm)
        self.assertEqual(result, {"status": "ok", "action": "search_docs", "attempts": 1})

    def test_mock_records_exact_calls(self):
        mock_llm = Mock(return_value='{"action": "read_log"}')
        result = decide_with_retry("Inspect app.log", llm_fn=mock_llm)

        self.assertEqual(result["action"], "read_log")
        mock_llm.assert_called_once_with("Inspect app.log")

    def test_side_effect_recovers_from_transient_timeout(self):
        flaky_llm = Mock(
            side_effect=[
                TimeoutError("429 rate limit"),
                '{"action": "finish"}',
            ]
        )
        result = decide_with_retry("Summarize", llm_fn=flaky_llm, max_attempts=3)

        self.assertEqual(result, {"status": "ok", "action": "finish", "attempts": 2})
        self.assertEqual(flaky_llm.call_count, 2)

    def test_side_effect_exhausts_retries_cleanly(self):
        always_down = Mock(side_effect=ConnectionError("network unreachable"))
        result = decide_with_retry("Summarize", llm_fn=always_down, max_attempts=3)

        self.assertEqual(result["status"], "error")
        self.assertEqual(result["attempts"], 3)
        self.assertIn("network unreachable", result["error"])

    def test_patch_replaces_module_level_llm_dependency(self):
        target = f"{__name__}.call_live_llm"
        with patch(target, return_value='{"action": "escalate"}') as patched_llm:
            result = decide_with_retry("Critical 503")

        self.assertEqual(result["action"], "escalate")
        patched_llm.assert_called_once_with("Critical 503")


if __name__ == "__main__":
    unittest.main(verbosity=2)
