# Lesson 11: Protocols & Swappable LLM / Tool Providers

---

## Part 1: Core Python — Interfaces, `typing.Protocol`, ABCs & Dependency Injection

### 1.1 The Problem: Tight Coupling
Suppose you write an agent function like this:
```python
def run_agent(prompt: str) -> str:
    client = OpenAIClient(api_key="...")   # Hardcoded inside!
    return client.generate(prompt)
```
Now try running fast offline unit tests without paying API fees or needing Wi-Fi—you can't! And if next month your team switches to Gemini or Claude, you have to rewrite `run_agent`.

### 1.2 Dependency Injection (Pass Dependencies In!)
Instead of creating dependencies *inside* `run_agent`, **pass them in as a parameter**:
```python
def run_agent(prompt: str, llm) -> str:
    return llm.generate(prompt)
```
Now `run_agent` works with *any* object that has a `.generate(prompt)` method!

### 1.3 `typing.Protocol` vs. `abc.ABC`
Python supports two ways to declare an interface (a contract specifying which methods a collaborator must implement):

1. **`abc.ABC` (Nominal Inheritance):** Classes must explicitly inherit (`class EmailNotifier(BaseNotifier):`).
2. **`typing.Protocol` (Structural Subtyping / "Duck Typing with Types"):** Classes do **not** need to inherit from anything! Any class that implements the required method names and signatures automatically satisfies the `Protocol`:

```python
from typing import Protocol

class Notifier(Protocol):
    def send(self, message: str) -> str: ...   # `...` (Ellipsis) = method signature only

class SlackNotifier:                           # Notice: no inheritance needed!
    def send(self, message: str) -> str:
        return f"[Slack] {message}"

def alert(notifier: Notifier, text: str) -> str:
    return notifier.send(text)
```
Why modern Python SDKs love `Protocol`: you can wrap third-party classes you don't own and inject tiny test doubles effortlessly.

---

## Part 2: Why This Matters in Agentic AI

Production AI systems routinely swap providers across environments and tasks:
- **Unit Tests / CI:** `ScriptedMockLLM` (free, instant, 100% deterministic)
- **Local Offline Dev:** `RuleBasedLLM` or local `OllamaProvider`
- **Production Routing:** `GeminiFlashProvider` (fast/cheap) for triage, `ClaudeProvider` or `GPTProvider` for complex reasoning!

By defining an `LLMProvider(Protocol)` (and `MemoryStore(Protocol)` for SQLite vs. Redis vs. in-memory stores), your core agent loop stays **100% unchanged** when swapping models, databases, or vector stores.

---

## Part 3: Walkthrough of `example_11.py`

In [example_11.py](example_11.py):
1. **Part A (`Simple Protocol Basics`):** Defines `Notifier(Protocol)` and passes both `EmailNotifier()` and `SmsNotifier()` into the exact same `send_alert(notifier, text)` function.
2. **Part B (`Swappable LLMProvider`):**
   - `LLMProvider(Protocol)` specifies `def generate(self, prompt: str) -> str: ...`.
   - `ScriptedMockLLM` pops pre-written responses from `self._responses` (making a safe copy `list(responses)` in `__init__` so popping doesn't mutate the caller's list!).
   - `RuleBasedLLM` inspects `"billing"` in the prompt to decide between a tool call and a final answer.
   - `ask_agent(prompt, llm: LLMProvider)` calls `llm.generate(prompt)` identically for both!

---

## Part 4: Guide for `exercise_11.py`

In [exercise_11.py](exercise_11.py), complete two classes satisfying `MemoryStore(Protocol)`:

1. **`InMemoryStore`**
   - `save(self, key, value)`: store `self._data[key] = value`.
   - `load(self, key)`: return `self._data.get(key)` (returns `None` when absent).

2. **`ReadOnlyStore`**
   - `save(self, key, value)`: always `raise PermissionError("Store is read-only")`.
   - `load(self, key)`: return `self._data.get(key)`.

Notice `read_from_store(store: MemoryStore, key: str)` accepts *either* store cleanly!

Run both files:
```bash
python module_04_oop_typing_and_contracts/lessons/lesson_11_protocols_and_swappable_providers/example_11.py
python module_04_oop_typing_and_contracts/lessons/lesson_11_protocols_and_swappable_providers/exercise_11.py
```

---

## Common Pitfalls

1. **Instantiating a `Protocol` directly:** `LLMProvider()` is an interface blueprint, not a concrete implementation—always instantiate concrete classes like `ScriptedMockLLM(...)`.
2. **Mutating a caller's list in `__init__`:** When storing `responses: list[str]` that you'll `.pop()`, copy it first with `self._responses = list(responses)`.
3. **Mismatched method names or parameters:** If `Protocol` defines `complete(self, messages)`, a class implementing `generate(self, prompt)` does NOT match the contract.

### Quick Check Questions
1. How does `typing.Protocol` differ from inheriting from an `abc.ABC`? *(Answer: `Protocol` uses structural typing—any class with matching methods satisfies it without inheriting.)*
2. Why is passing `llm: LLMProvider` into an `Agent` constructor better than creating `OpenAIClient()` inside `Agent.__init__`? *(Answer: Enables offline unit tests and swapping providers without changing agent code.)*
3. What does `...` (Ellipsis) inside a `Protocol` method body mean? *(Answer: It marks an abstract interface stub with no implementation body.)*
