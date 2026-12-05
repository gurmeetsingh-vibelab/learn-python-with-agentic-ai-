"""Lesson 11 Example: typing.Protocol -> Swappable LLM & SDK Providers.

THE BIG PICTURE:
This lesson is Step 2 of 3 toward building the Typed Agent SDK in
`project_typed_agent_sdk`. After modeling state with `@dataclass` (Step 1),
you now decouple your agent from specific vendors using `typing.Protocol` and
dependency injection. Step 3 (Lesson 12) adds runtime JSON schema validation.

THE PROBLEM WE ARE SOLVING:
Hardcoding `OpenAIClient()` inside an agent function locks you into one vendor
and makes unit tests slow and expensive. `Protocol` + dependency injection lets
you swap real APIs, local models, and $0 offline test doubles seamlessly.

Run this file:
    python module_04_oop_typing_and_contracts/lessons/lesson_11_protocols_and_swappable_providers/example_11.py
"""

import sys
from typing import Protocol


# ------------------------------------------------------------------
# PART A: Structural Typing Basics in the SDK Domain (TelemetrySink)
# ------------------------------------------------------------------
class TelemetrySink(Protocol):
    """Contract: any class with `.emit(event: str) -> str` satisfies this."""

    # `...` (Ellipsis) marks a signature-only method stub inside a `Protocol`.
    def emit(self, event: str) -> str: ...


class ConsoleSink:
    """Notice: does NOT inherit from TelemetrySink (structural typing!)."""

    def emit(self, event: str) -> str:
        return f"[ConsoleSink] {event}"


class BufferSink:
    """Also does NOT inherit from TelemetrySink, yet satisfies the contract."""

    def __init__(self) -> None:
        # Leading `_` signals `_events` is internal state managed by `emit()`.
        self._events: list[str] = []

    def emit(self, event: str) -> str:
        self._events.append(event)
        return f"[BufferSink #{len(self._events)}] {event}"


def record_sdk_event(sink: TelemetrySink, event: str) -> str:
    """Accept any `TelemetrySink`-compatible object via dependency injection."""
    return sink.emit(event)


# ------------------------------------------------------------------
# PART B: Swappable `LLMProvider` Protocol for Agents
# ------------------------------------------------------------------
class LLMProvider(Protocol):
    """Any class with `.generate(prompt: str) -> str` satisfies this contract."""

    def generate(self, prompt: str) -> str: ...


class ScriptedMockLLM:
    """Offline test double returning pre-scripted answers in FIFO order."""

    def __init__(self, responses: list[str]) -> None:
        # Defensive copy with `list(responses)`: `.pop(0)` below mutates
        # `self._responses`, NOT the caller's original list!
        self._responses = list(responses)

    def generate(self, prompt: str) -> str:
        """Return the next scripted reply, or a safe fallback once exhausted."""
        # Empty guard prevents `IndexError` on `.pop(0)`.
        if not self._responses:
            return '{"action": "final_answer", "text": "No scripted responses left."}'
        return self._responses.pop(0)


class RuleBasedLLM:
    """Lightweight deterministic provider for local offline demos."""

    def generate(self, prompt: str) -> str:
        """Inspect keywords in `prompt` (case-insensitive via `.lower()`)."""
        if "billing" in prompt.lower():
            return '{"action": "call_tool", "tool": "lookup_invoice"}'
        return '{"action": "final_answer", "text": "Handled via general knowledge."}'


def ask_agent(prompt: str, llm: LLMProvider) -> str:
    """Agent function decoupled from any specific model vendor via DI."""
    return llm.generate(prompt)


def interactive_sandbox() -> None:
    """Let the learner swap providers and test prompts interactively."""
    print("\n--- Interactive Sandbox (Lesson 11) ---")
    print("Swap LLMProvider implementations on `ask_agent` (Enter=default, q=quit).")
    mock_llm = ScriptedMockLLM(['{"action": "call_tool", "tool": "check_health"}'])
    rule_llm = RuleBasedLLM()

    while True:
        try:
            choice = input("Provider [1=ScriptedMockLLM, 2=RuleBasedLLM] (2): ").strip()
            if choice.lower() == "q":
                break
            provider: LLMProvider = mock_llm if choice == "1" else rule_llm

            prompt = input("Prompt [Customer billing issue]: ").strip()
            if prompt.lower() == "q":
                break
            prompt = prompt or "Customer billing issue"
        except (EOFError, KeyboardInterrupt):
            print()
            break

        print("  ask_agent ->", ask_agent(prompt, provider))


def main() -> None:
    print("=== PART A: PROTOCOL BASICS (TELEMETRY SINK) ===")
    buf_sink = BufferSink()
    print(record_sdk_event(ConsoleSink(), "agent.started"))
    print(record_sdk_event(buf_sink, "agent.finished"), "\n")

    print("=== PART B: SWAPPABLE LLM PROVIDERS ===")
    mock_llm = ScriptedMockLLM(['{"action": "call_tool", "tool": "check_health"}'])
    rule_llm = RuleBasedLLM()

    # The exact same `ask_agent` function runs cleanly with both providers!
    print("Using ScriptedMockLLM ->", ask_agent("Check API", mock_llm))
    print("Using RuleBasedLLM    ->", ask_agent("Customer billing issue", rule_llm))

    if (sys.stdin.isatty() and "--no-interactive" not in sys.argv) or "--interactive" in sys.argv:
        interactive_sandbox()


if __name__ == "__main__":
    main()
