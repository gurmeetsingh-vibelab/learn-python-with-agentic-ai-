# Lesson 11: Protocols & Swappable LLM / Tool Providers

---

## Part 1: Core Python — Protocols & Swappable LLM / Tool Providers

### What Is a Contract / Interface (`Protocol`)?
Imagine a wall power outlet: your phone charger, laptop, and lamp are totally different machines, yet they all work because they follow the **same plug shape (interface)**.

In Python, `typing.Protocol` defines that "plug shape"—what methods a class **must have**—without forcing classes to inherit from a single parent class:

```python
from typing import Protocol

class Notifier(Protocol):
    def send(self, message: str) -> str: ...

class EmailNotifier:
    def send(self, message: str) -> str:
        return f"EMAIL sent: {message}"

class SmsNotifier:
    def send(self, message: str) -> str:
        return f"SMS sent: {message}"

def alert_user(notifier: Notifier, text: str) -> str:
    return notifier.send(text)
```
Both `EmailNotifier` and `SmsNotifier` match the `Notifier` `Protocol` automatically simply by implementing `def send(self, message: str) -> str`. This pattern—passing dependencies in as parameters instead of hardcoding them—is called **Dependency Injection**.

---

## Part 2: Why This Matters in Agentic AI

Companies rarely stay locked to one LLM forever—you might test with a **Mock LLM** offline (free & fast), run **Gemini Flash** for cheap routing, and switch to **Claude** or **GPT** for complex coding!

If your agent loop calls `openai.chat.completions.create(...)` directly inside the loop, switching providers or writing fast unit tests becomes painful.
Instead, define an **`LLMProvider` `Protocol`**:
```python
class LLMProvider(Protocol):
    def generate(self, messages: list[dict[str, str]]) -> str: ...
```
Now your `run_agent(goal, llm: LLMProvider)` works identically with:
- `ScriptedMockLLM` (for offline learning and unit tests)
- `HeuristicRouterLLM` (deterministic local logic)
- `GeminiProvider` / `OpenAIProvider` (in production!)

---

## Part 3: Walkthrough of `example_11.py`

In [example_11.py](example_11.py):
1. **Part A (Simple Basics):** Defines a `Notifier` `Protocol` with `EmailNotifier` and `SmsNotifier` swapped into the same `send_alert()` function.
2. **Part B (Swappable `LLMProvider`):**
   - Defines `LLMProvider(Protocol)` with `generate(self, prompt: str) -> str`.
   - Implements `ScriptedLLM` (returns pre-written answers for tests) and `RuleBasedLLM` (computes answers dynamically).
   - `ask_agent(prompt, llm)` accepts *any* `LLMProvider` without knowing or caring which one it received.

---

## Part 4: Guide for `exercise_11.py`

Open [exercise_11.py](exercise_11.py) and implement two classes matching `MemoryStore`:
1. `InMemoryStore`: stores key-value strings in `self._data: dict[str, str] = {}`, supports `save(key, value)` and `load(key)` (returning `None` if missing).
2. `ReadOnlyStore`: initialized with a read-only `dict[str, str]`, supports `load(key)`, and raises `PermissionError("Store is read-only")` inside `save(key, value)`.

Run `example_11.py` and `exercise_11.py`:
```bash
python module_04_oop_typing_and_contracts/lessons/lesson_11_protocols_and_swappable_providers/example_11.py
python module_04_oop_typing_and_contracts/lessons/lesson_11_protocols_and_swappable_providers/exercise_11.py
```
*(Exact path: `module_04_oop_typing_and_contracts/lessons/lesson_11_protocols_and_swappable_providers/exercise_11.py`)*

---

## Common Pitfalls

1. **Hardcoding a real API client inside the agent loop:** Makes offline tests impossible without network/API keys. Always inject a provider!
2. **Mismatched method signatures:** If `Protocol` says `def generate(self, prompt: str) -> str`, every implementation must accept the same arguments and return the same type.

### Quick Check Questions
1. What is Dependency Injection in plain English?
2. How does `typing.Protocol` differ from classic inheritance?
3. Why should an `Agent` class depend on an `LLMProvider` `Protocol` instead of directly importing one vendor's SDK?
