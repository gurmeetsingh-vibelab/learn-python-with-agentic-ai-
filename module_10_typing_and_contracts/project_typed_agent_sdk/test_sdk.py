"""Unit tests for the Typed Multi-Tool Agent SDK."""

import json
import unittest

from sdk import (
    ActionKind,
    EventKind,
    LLMProvider,
    Message,
    ScriptedLLMProvider,
    ToolRegistry,
    TypedAgent,
    ValidationError,
    build_demo_registry,
    validate_action,
    validate_tool_args,
)


class CustomProviderAdapter:
    """Custom provider class NOT inheriting from ScriptedLLMProvider or LLMProvider."""

    model_name = "custom-adapter-v2"

    def complete(self, messages: list[Message]) -> str:
        return json.dumps({"kind": "final", "answer": f"custom reply for {len(messages)} msgs"})


class TestTypedAgentSDK(unittest.TestCase):
    def setUp(self) -> None:
        self.registry = build_demo_registry()

    def test_protocol_runtime_check_accepts_valid_and_rejects_invalid(self) -> None:
        provider = ScriptedLLMProvider([])
        self.assertIsInstance(provider, LLMProvider)
        self.assertIsInstance(CustomProviderAdapter(), LLMProvider)
        self.assertNotIsInstance(object(), LLMProvider)
        with self.assertRaises(TypeError):
            TypedAgent(llm=object(), registry=self.registry)  # type: ignore[arg-type]

    def test_tool_decorator_registers_preserves_metadata_and_blocks_duplicates(self) -> None:
        reg = ToolRegistry()

        @reg.tool(name="echo", description="Echo text.", required_args=("text",), arg_types={"text": str})
        def echo(text: str) -> str:
            """Return input text unchanged."""
            return text

        self.assertEqual(echo.__name__, "echo")
        self.assertEqual(echo.__doc__, "Return input text unchanged.")
        self.assertEqual(reg.names(), ["echo"])
        self.assertEqual(reg.execute("echo", {"text": "hello"}), "hello")

        with self.assertRaises(ValueError):
            @reg.tool(name="echo", description="Duplicate")
            def echo_dup(text: str) -> str:
                return text

    def test_validate_tool_args_enforces_required_and_blocks_bool_as_number(self) -> None:
        spec = self.registry.get("multiply")
        assert spec is not None
        self.assertEqual(validate_tool_args(spec, {"a": 2, "b": 3.5}), {"a": 2, "b": 3.5})

        with self.assertRaises(ValidationError) as ctx:
            validate_tool_args(spec, {"a": True})
        self.assertEqual(len(ctx.exception.errors), 2)

    def test_validate_action_accepts_valid_and_collects_errors(self) -> None:
        act = validate_action({"kind": "tool_call", "tool_name": "lookup_sla", "args": {"tier": "pro"}})
        self.assertEqual(act.kind, ActionKind.TOOL_CALL)
        self.assertEqual(act.tool_name, "lookup_sla")

        with self.assertRaises(ValidationError):
            validate_action(["not", "a", "dict"])
        with self.assertRaises(ValidationError):
            validate_action({"kind": "tool_call", "tool_name": "", "args": "nope"})
        with self.assertRaises(ValidationError):
            validate_action({"kind": "final", "answer": "   "})

    def test_retry_with_feedback_recovers_from_bad_json_and_schema_errors(self) -> None:
        provider = ScriptedLLMProvider([
            "{broken",
            json.dumps({"kind": "invalid_kind"}),
            json.dumps({"kind": "final", "answer": "recovered!"}),
        ])
        agent = TypedAgent(llm=provider, registry=self.registry, max_retries=3)
        result = agent.run("Say hi")

        self.assertEqual(result.status, "ok")
        self.assertEqual(result.answer, "recovered!")
        retries = [e for e in result.events if e.kind is EventKind.LLM_RETRY]
        self.assertEqual(len(retries), 2)
        self.assertIn("Invalid JSON", provider.calls[1][-1]["content"])
        self.assertIn("Schema error", provider.calls[2][-1]["content"])

    def test_retry_exhaustion_returns_error_result(self) -> None:
        provider = ScriptedLLMProvider(["bad1", "bad2"])
        agent = TypedAgent(llm=provider, registry=self.registry, max_retries=2)
        result = agent.run("Fail gracefully")

        self.assertEqual(result.status, "error")
        self.assertIsNone(result.answer)
        self.assertIn("Validation retries exhausted", result.error or "")

    def test_unknown_tool_and_bad_args_feed_back_and_recover(self) -> None:
        provider = ScriptedLLMProvider([
            json.dumps({"kind": "tool_call", "tool_name": "missing_tool", "args": {}}),
            json.dumps({"kind": "tool_call", "tool_name": "multiply", "args": {"a": "bad", "b": 2}}),
            json.dumps({"kind": "tool_call", "tool_name": "multiply", "args": {"a": 6, "b": 7}}),
            json.dumps({"kind": "final", "answer": "42"}),
        ])
        agent = TypedAgent(llm=provider, registry=self.registry, max_steps=5)
        result = agent.run("Compute 6*7")

        self.assertEqual(result.status, "ok")
        self.assertEqual(result.answer, "42")
        tool_results = [e for e in result.events if e.kind is EventKind.TOOL_RESULT]
        self.assertEqual(tool_results[0].payload["output"], 42)
        errors = [e for e in result.events if e.kind is EventKind.ERROR]
        self.assertEqual(len(errors), 2)

    def test_max_steps_guard_stops_runaway_loop(self) -> None:
        provider = ScriptedLLMProvider([
            json.dumps({"kind": "tool_call", "tool_name": "lookup_sla", "args": {"tier": "pro"}}),
            json.dumps({"kind": "tool_call", "tool_name": "lookup_sla", "args": {"tier": "starter"}}),
        ])
        agent = TypedAgent(llm=provider, registry=self.registry, max_steps=2)
        result = agent.run("Loop forever")

        self.assertEqual(result.status, "error")
        self.assertIn("max_steps=2", result.error or "")

    def test_stream_generator_is_lazy(self) -> None:
        provider = ScriptedLLMProvider([
            json.dumps({"kind": "final", "answer": "done"}),
        ])
        agent = TypedAgent(llm=provider, registry=self.registry)
        gen = agent.stream("Check laziness")

        first = next(gen)
        self.assertEqual(first.kind, EventKind.START)
        self.assertEqual(len(provider.calls), 0)  # LLM not called until next step!

        second = next(gen)
        self.assertEqual(second.kind, EventKind.FINAL)
        self.assertEqual(len(provider.calls), 1)

    def test_swappable_custom_provider_adapter_works_without_editing_agent(self) -> None:
        agent = TypedAgent(llm=CustomProviderAdapter(), registry=self.registry)
        result = agent.run("Test adapter swap")

        self.assertEqual(result.status, "ok")
        self.assertEqual(result.answer, "custom reply for 2 msgs")
        self.assertEqual(result.events[0].payload["provider"], "custom-adapter-v2")


if __name__ == "__main__":
    unittest.main()
