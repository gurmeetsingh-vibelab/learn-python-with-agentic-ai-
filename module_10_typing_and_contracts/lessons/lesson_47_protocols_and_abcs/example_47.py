# Lesson 47 Example: Protocols, ABCs & Swappable LLM Providers
# Demonstrates structural subtyping (Protocol), @runtime_checkable, abc.ABC, and dependency injection.

from abc import ABC, abstractmethod
from typing import Protocol, runtime_checkable


# --- 1. Structural Contract: LLMProvider Protocol ---
@runtime_checkable
class LLMProvider(Protocol):
    """Any object with a matching `complete(prompt)` method satisfies this contract."""

    model_name: str

    def complete(self, prompt: str) -> str:
        """Send a prompt string and return the model's raw text response."""
        ...


# --- 2. Nominal Contract: BaseTool ABC ---
class BaseTool(ABC):
    """Strict inheritance contract for tools that share common helper behavior."""

    def __init__(self, name: str) -> None:
        self.name = name

    @abstractmethod
    def run(self, query: str) -> str:
        """Subclasses MUST implement run() or Python refuses to instantiate them."""
        ...

    def describe(self) -> str:
        return f"Tool<{self.name}>"


class FAQTool(BaseTool):
    def __init__(self) -> None:
        super().__init__("faq_lookup")

    def run(self, query: str) -> str:
        return f"FAQ match for '{query}': Refunds are processed within 5 business days."


# --- 3. Swappable Providers (Notice: NO inheritance from LLMProvider!) ---
class MockLLMProvider:
    def __init__(self, scripted_reply: str) -> None:
        self.model_name = "mock-offline-v1"
        self._reply = scripted_reply

    def complete(self, prompt: str) -> str:
        return self._reply


class OpenAIAdapterStub:
    """Offline simulation of an OpenAI provider adapter."""

    def __init__(self, model_name: str = "gpt-4o-mini-stub") -> None:
        self.model_name = model_name

    def complete(self, prompt: str) -> str:
        return f"[OpenAI:{self.model_name}] Answering: {prompt.splitlines()[-1]}"


class GeminiAdapterStub:
    """Offline simulation of a Gemini provider adapter."""

    def __init__(self, model_name: str = "gemini-2.5-flash-stub") -> None:
        self.model_name = model_name

    def complete(self, prompt: str) -> str:
        return f"[Gemini:{self.model_name}] Answering: {prompt.splitlines()[-1]}"


class BrokenProvider:
    """Missing `complete()` — fails @runtime_checkable Protocol check."""

    model_name = "broken-v0"


# --- 4. Agent Logic Depends ONLY on Protocols/ABCs (Dependency Injection) ---
class SupportAgent:
    def __init__(self, llm: LLMProvider, tool: BaseTool) -> None:
        if not isinstance(llm, LLMProvider):
            raise TypeError(f"Expected LLMProvider, got {type(llm).__name__}")
        self.llm = llm
        self.tool = tool

    def handle(self, question: str) -> dict[str, str]:
        context = self.tool.run(question)
        prompt = f"Context: {context}\nQuestion: {question}"
        answer = self.llm.complete(prompt)
        return {
            "provider": self.llm.model_name,
            "tool": self.tool.describe(),
            "answer": answer,
        }


def main() -> None:
    print("=== Lesson 47: Protocols, ABCs & Swappable LLM Providers ===")
    faq = FAQTool()

    providers: list[LLMProvider] = [
        MockLLMProvider("Refunds take 5 business days."),
        OpenAIAdapterStub(),
        GeminiAdapterStub(),
    ]

    for provider in providers:
        agent = SupportAgent(llm=provider, tool=faq)
        result = agent.handle("How long do refunds take?")
        print(f"-> {result['provider']} | {result['tool']} | {result['answer']}")

    print("MockLLMProvider satisfies LLMProvider?", isinstance(providers[0], LLMProvider))
    print("BrokenProvider satisfies LLMProvider?", isinstance(BrokenProvider(), LLMProvider))


if __name__ == "__main__":
    main()
