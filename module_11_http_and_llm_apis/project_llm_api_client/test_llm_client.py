"""Deterministic offline unittest suite for ResilientLLMClient & MockLLMServer."""

import json
import logging
import os
from pathlib import Path
import random
import sys
import unittest
from urllib.request import urlopen

PROJECT_DIR = Path(__file__).resolve().parent
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

from llm_client import (
    ADAPTER_REGISTRY,
    AnthropicAdapter,
    GeminiAdapter,
    LLMAuthError,
    LLMRateLimitError,
    LLMResponseError,
    LLMTransientError,
    OpenAIAdapter,
    ResilientLLMClient,
    RetryPolicy,
    ToolCall,
    load_api_key_from_env,
)
from mock_server import MockLLMServer, ScriptedResponse


class _ListHandler(logging.Handler):
    """Captures formatted log messages in memory for redaction assertions."""

    def __init__(self) -> None:
        super().__init__()
        self.messages: list[str] = []

    def emit(self, record: logging.LogRecord) -> None:
        self.messages.append(record.getMessage())


class TestResilientLLMClient(unittest.TestCase):
    def setUp(self) -> None:
        self.api_key = "sk-unit-test-secret-7777"
        self.server = MockLLMServer(valid_api_keys={self.api_key})
        self.server.__enter__()
        self.addCleanup(self.server.__exit__, None, None, None)
        self.sleeps: list[float] = []
        self.log_handler = _ListHandler()
        self.logger = logging.getLogger(f"test_llm_client_{id(self)}")
        self.logger.setLevel(logging.DEBUG)
        self.logger.handlers = [self.log_handler]
        self.logger.propagate = False
        self.policy = RetryPolicy(max_attempts=3, base_delay_s=0.1, max_delay_s=1.0, timeout_s=3.0)

    def _make_client(self, adapter=None, api_key: str | None = None, policy: RetryPolicy | None = None) -> ResilientLLMClient:
        return ResilientLLMClient(
            base_url=self.server.base_url,
            api_key=self.api_key if api_key is None else api_key,
            adapter=adapter or OpenAIAdapter(),
            retry_policy=policy or self.policy,
            sleep_fn=self.sleeps.append,
            rng=random.Random(123),
            logger=self.logger,
        )

    def test_health_endpoint_works_offline(self) -> None:
        with urlopen(f"{self.server.base_url}/health", timeout=2.0) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        self.assertEqual(resp.status, 200)
        self.assertEqual(data["status"], "ok")

    def test_200_openai_response_and_idempotency_header(self) -> None:
        client = self._make_client()
        res = client.complete("Hello offline", idempotency_key="idem-xyz")
        self.assertEqual(res.provider, "openai")
        self.assertEqual(res.text, "OpenAI mock reply: Hello offline")
        self.assertEqual(res.attempts, 1)
        self.assertEqual(res.total_tokens, 16)
        self.assertEqual(self.sleeps, [])
        recorded = self.server.state.requests[-1]
        self.assertEqual(recorded.headers.get("Idempotency-Key"), "idem-xyz")

    def test_429_retry_after_then_200_recovery(self) -> None:
        self.server.state.enqueue(
            ScriptedResponse(429, {"error": "slow down"}, {"Retry-After": "0.25"})
        )
        client = self._make_client()
        res = client.complete("Retry test")
        self.assertEqual(res.attempts, 2)
        self.assertEqual(self.sleeps, [0.25])
        self.assertIn("Retry test", res.text)

    def test_503_recovery_uses_jittered_exponential_backoff(self) -> None:
        self.server.state.enqueue(
            ScriptedResponse(503, {"error": "overloaded"}),
            ScriptedResponse(503, {"error": "still busy"}),
        )
        client = self._make_client()
        res = client.complete("Backoff check")
        self.assertEqual(res.attempts, 3)
        self.assertEqual(len(self.sleeps), 2)
        # Attempt 1 delay in [0.05, 0.1], attempt 2 delay in [0.1, 0.2]
        self.assertTrue(0.05 <= self.sleeps[0] <= 0.1, self.sleeps)
        self.assertTrue(0.10 <= self.sleeps[1] <= 0.2, self.sleeps)

    def test_429_exhaustion_raises_rate_limit_error(self) -> None:
        self.server.state.enqueue(
            ScriptedResponse(429, {"error": "limit"}),
            ScriptedResponse(429, {"error": "limit"}),
            ScriptedResponse(429, {"error": "limit"}),
        )
        client = self._make_client()
        with self.assertRaises(LLMRateLimitError) as ctx:
            client.complete("Always limited")
        self.assertEqual(ctx.exception.status_code, 429)
        self.assertEqual(ctx.exception.attempts, 3)

    def test_401_fails_fast_and_redacts_secret_everywhere(self) -> None:
        bad_key = "sk-do-not-leak-9999"
        client = self._make_client(api_key=bad_key)
        with self.assertRaises(LLMAuthError) as ctx:
            client.complete("Secret check")
        self.assertEqual(ctx.exception.status_code, 401)
        self.assertEqual(ctx.exception.attempts, 1)
        self.assertEqual(self.sleeps, [])
        self.assertNotIn(bad_key, str(ctx.exception))
        self.assertIn("[REDACTED]", str(ctx.exception))
        for msg in self.log_handler.messages:
            self.assertNotIn(bad_key, msg)

    def test_400_bad_request_does_not_retry(self) -> None:
        self.server.state.enqueue(ScriptedResponse(400, {"error": "bad schema"}))
        client = self._make_client()
        with self.assertRaises(LLMResponseError) as ctx:
            client.complete("Malformed")
        self.assertEqual(ctx.exception.status_code, 400)
        self.assertEqual(ctx.exception.attempts, 1)
        self.assertEqual(self.sleeps, [])

    def test_normalized_tool_call_responses_for_all_three_providers(self) -> None:
        expected_call = ToolCall(
            call_id="ignored",
            name="check_service",
            arguments={"service": "payments"},
        )
        for name, adapter in ADAPTER_REGISTRY.items():
            with self.subTest(provider=name):
                client = self._make_client(adapter=adapter)
                res = client.complete("tool:payments")
                self.assertEqual(res.provider, name)
                self.assertEqual(len(res.tool_calls), 1)
                self.assertEqual(res.tool_calls[0].name, expected_call.name)
                self.assertEqual(res.tool_calls[0].arguments, expected_call.arguments)
                self.assertGreater(res.total_tokens, 0)

    def test_load_api_key_from_env(self) -> None:
        var_name = "TEST_MOD11_API_KEY"
        os.environ[var_name] = "  sk-env-ok-1234  "
        try:
            self.assertEqual(load_api_key_from_env(var_name), "sk-env-ok-1234")
        finally:
            os.environ.pop(var_name, None)
        with self.assertRaises(RuntimeError):
            load_api_key_from_env(var_name)

    def test_url_error_after_server_shutdown_raises_transient_error(self) -> None:
        dead_server = MockLLMServer(valid_api_keys={self.api_key})
        dead_server.__enter__()
        dead_url = dead_server.base_url
        dead_server.__exit__(None, None, None)

        fast_policy = RetryPolicy(max_attempts=2, base_delay_s=0.01, max_delay_s=0.02, timeout_s=0.5)
        client = ResilientLLMClient(
            base_url=dead_url,
            api_key=self.api_key,
            retry_policy=fast_policy,
            sleep_fn=self.sleeps.append,
            logger=self.logger,
        )
        with self.assertRaises(LLMTransientError) as ctx:
            client.complete("Dead host")
        self.assertIsNone(ctx.exception.status_code)
        self.assertEqual(ctx.exception.attempts, 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
