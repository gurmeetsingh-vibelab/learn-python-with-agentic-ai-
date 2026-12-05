"""Lesson 11 Example: typing.Protocol -> Swappable LLM Providers.

WHAT WE ARE BUILDING:
1. Part A defines a minimal `Notifier(Protocol)` interface and injects two unrelated
   concrete classes (`EmailNotifier`, `SmsNotifier`) into `send_alert(notifier, text)`
   with zero inheritance.
2. Part B defines an `LLMProvider(Protocol)` contract and swaps a `ScriptedMockLLM`
   (for deterministic unit tests) with a `RuleBasedLLM` (for offline demos) without
   changing a single line of `ask_agent(...)`.

WHY IT MATTERS:
Hardcoding `OpenAIClient()` inside an agent function locks you into one vendor and
makes unit tests slow and expensive. `Protocol` + dependency injection lets you swap
real APIs, local models, and $0 offline test doubles seamlessly.

HOW IT WORKS:
- `Protocol` uses structural typing: any class with matching method names and types
  satisfies the contract without subclassing.
- `...` (`Ellipsis`) marks a signature-only method stub inside a `Protocol`.
- `list(responses)` creates a defensive copy so `.pop(0)` never mutates the caller's list.

Run this file:
    python module_04_oop_typing_and_contracts/lessons/lesson_11_protocols_and_swappable_providers/example_11.py
"""

from typing import Protocol


# ------------------------------------------------------------------
# PART A: Simple Protocol Basics (Notifier Plug Contract)
# ------------------------------------------------------------------
class Notifier(Protocol):
    """Interface contract: any class with `.send(message: str) -> str` matches."""

    # `...` (Ellipsis) marks an interface method stub with no implementation body.
    def send(self, message: str) -> str: ...


class EmailNotifier:
    """Notice: does NOT inherit from Notifier (structural typing!)."""

    def send(self, message: str) -> str:
        return f"[Email] {message}"


class SmsNotifier:
    """Also does NOT inherit from Notifier, yet satisfies the same contract."""

    def send(self, message: str) -> str:
        return f"[SMS] {message}"


def send_alert(notifier: Notifier, text: str) -> str:
    """Accept any `Notifier`-compatible object via dependency injection."""
    return notifier.send(text)


# ------------------------------------------------------------------
# PART B: Swappable LLMProvider Protocol for Agents
# ------------------------------------------------------------------
class LLMProvider(Protocol):
    """Any class with `.generate(prompt: str) -> str` satisfies this contract."""

    def generate(self, prompt: str) -> str: ...


class ScriptedMockLLM:
    """Offline test double returning pre-scripted answers in FIFO order."""

    def __init__(self, responses: list[str]) -> None:
        # Defensive copy with `list(responses)`: `.pop(0)` below will mutate
        # `self._responses`, NOT the caller's original list!
        # Leading `_` signals `self._responses` is an internal private detail.
        self._responses = list(responses)

    def generate(self, prompt: str) -> str:
        """Return the next scripted reply, or a safe fallback once exhausted."""
        # Empty guard: `if not self._responses:` prevents `IndexError` on `.pop(0)`.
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


def main() -> None:
    print("=== PART A: SIMPLE PROTOCOL BASICS ===")
    print(send_alert(EmailNotifier(), "Deployment succeeded"))
    print(send_alert(SmsNotifier(), "Deployment succeeded"), "\n")

    print("=== PART B: SWAPPABLE LLM PROVIDERS ===")
    mock_llm = ScriptedMockLLM(['{"action": "call_tool", "tool": "check_health"}'])
    rule_llm = RuleBasedLLM()

    # The exact same `ask_agent` function runs cleanly with both providers!
    print("Using ScriptedMockLLM ->", ask_agent("Check API", mock_llm))
    print("Using RuleBasedLLM    ->", ask_agent("Customer billing issue", rule_llm))


if __name__ == "__main__":
    main()
