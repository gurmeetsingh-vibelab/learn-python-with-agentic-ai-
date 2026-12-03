"""Lesson 11 Example: typing.Protocol -> Swappable LLM Providers.

Run this file:
    python module_04_oop_typing_and_contracts/lessons/lesson_11_protocols_and_swappable_providers/example_11.py
"""

from typing import Protocol


# ------------------------------------------------------------------
# PART A: Simple Protocol Basics (Notifier Plug Contract)
# ------------------------------------------------------------------
class Notifier(Protocol):
    def send(self, message: str) -> str: ...


class EmailNotifier:
    def send(self, message: str) -> str:
        return f"[Email] {message}"


class SmsNotifier:
    def send(self, message: str) -> str:
        return f"[SMS] {message}"


def send_alert(notifier: Notifier, text: str) -> str:
    return notifier.send(text)


# ------------------------------------------------------------------
# PART B: Swappable LLMProvider Protocol for Agents
# ------------------------------------------------------------------
class LLMProvider(Protocol):
    """Any class with `.generate(prompt: str) -> str` satisfies this contract."""

    def generate(self, prompt: str) -> str: ...


class ScriptedMockLLM:
    """Offline test provider returning pre-scripted answers in order."""

    def __init__(self, responses: list[str]) -> None:
        self._responses = list(responses)

    def generate(self, prompt: str) -> str:
        if not self._responses:
            return '{"action": "final_answer", "text": "No scripted responses left."}'
        return self._responses.pop(0)


class RuleBasedLLM:
    """Lightweight deterministic provider for local demos."""

    def generate(self, prompt: str) -> str:
        if "billing" in prompt.lower():
            return '{"action": "call_tool", "tool": "lookup_invoice"}'
        return '{"action": "final_answer", "text": "Handled via general knowledge."}'


def ask_agent(prompt: str, llm: LLMProvider) -> str:
    """Agent function decoupled from any specific model vendor."""
    return llm.generate(prompt)


def main() -> None:
    print("=== PART A: SIMPLE PROTOCOL BASICS ===")
    print(send_alert(EmailNotifier(), "Deployment succeeded"))
    print(send_alert(SmsNotifier(), "Deployment succeeded"), "\n")

    print("=== PART B: SWAPPABLE LLM PROVIDERS ===")
    mock_llm = ScriptedMockLLM(['{"action": "call_tool", "tool": "check_health"}'])
    rule_llm = RuleBasedLLM()

    print("Using ScriptedMockLLM ->", ask_agent("Check API", mock_llm))
    print("Using RuleBasedLLM    ->", ask_agent("Customer billing issue", rule_llm))


if __name__ == "__main__":
    main()
