# Lesson 11: Protocols & Swappable LLM / Tool Providers

---

## Glossary: Key Terms Used in This Lesson (With Explanations & Examples)

| Term | Plain-English Explanation | Concrete Example |
| :--- | :--- | :--- |
| **`typing.Protocol`** | Defines an interface contract based purely on method names and type signatures, without requiring inheritance. | `class LLMProvider(Protocol):` |
| **Structural Typing** | Type matching by shape ("if it has `.generate(prompt) -> str`, it qualifies"), also called static duck typing. | `EmailNotifier()` satisfies `Notifier` without subclassing |
| **Nominal Typing (`abc.ABC`)** | Traditional inheritance-based contracts where classes must explicitly subclass a base class (`class X(Base):`). | `class EmailNotifier(BaseNotifier):` |
| **`...` (`Ellipsis`)** | Python's three-dot literal used as a placeholder body for abstract method signatures inside a `Protocol`. | `def send(self, message: str) -> str: ...` |
| **Dependency Injection (DI)** | Passing collaborators (LLM client, memory store, logger) *into* a function or class rather than creating them inside it. | `def ask_agent(prompt: str, llm: LLMProvider):` |
| **Tight Coupling** | Hardcoding a concrete vendor class (`OpenAIClient()`) inside your core logic, making tests and vendor swaps painful. | `client = OpenAIClient(...)` inside `run_agent` |
| **Defensive Copy (`list(...)`, `dict(...)`)** | Copying an incoming collection in `__init__` so internal `.pop()` or writes never mutate the caller's original object. | `self._responses = list(responses)` |
| **Leading Underscore (`self._data`)** | Naming convention telling other developers "internal attribute—use public methods instead of accessing directly." | `self._data: dict[str, str] = {}` |
| **Union Return Type (`str \| None`)** | Type hint meaning a function returns either a `str` OR `None` (for example, when a key is absent). | `def load(self, key: str) -> str \| None:` |
| **`.get(key)` vs. `[key]`** | `d.get(key)` returns `None` when `key` is missing, whereas `d[key]` crashes with `KeyError`. | `return self._data.get(key)` |
| **`.pop(0)` & Empty Guard** | Removing and returning the first list element; guarded by `if not self._responses:` so popping an empty list never raises `IndexError`. | `if not self._responses: return ...` |
| **`PermissionError`** | Built-in Python exception raised when code attempts an unauthorized write or forbidden operation. | `raise PermissionError("Store is read-only")` |
| **`try / except` Negative Test** | Test pattern verifying that invalid operations *do* raise the expected exception (and failing with `AssertionError` if they don't). | `try: ro.save(...); raise AssertionError(...)` |
| **Test Double (`ScriptedMockLLM`)** | Lightweight stand-in object injected during tests to return deterministic replies with zero network calls or API fees. | `ScriptedMockLLM(['{"action": ...}'])` |

---

## Part 1: Core Python — Every Concept & Syntax Used in Lesson 11

### 1.1 The Problem: Tight Coupling
Suppose you write an agent helper that creates its LLM client directly inside the function body:
```python
def run_agent(prompt: str) -> str:
    client = OpenAIClient(api_key="...")   # Hardcoded inside!
    return client.generate(prompt)
```
This creates **tight coupling**:
- You cannot run fast offline unit tests without network access, API keys, or paying token costs.
- Switching from OpenAI to Gemini, Anthropic, or a local Ollama server forces you to edit `run_agent` itself.

### 1.2 Dependency Injection (Pass Dependencies In!)
**Dependency injection (DI)** flips that design: instead of constructing dependencies *inside* `run_agent`, **accept them as parameters**:
```python
def ask_agent(prompt: str, llm: LLMProvider) -> str:
    return llm.generate(prompt)
```
Now `ask_agent` contains zero vendor imports. Pass `ScriptedMockLLM(...)` in unit tests, `RuleBasedLLM()` in offline demos, or `GeminiProvider(...)` in production—the exact same `ask_agent` code runs untouched.

### 1.3 `typing.Protocol` vs. `abc.ABC` (Structural vs. Nominal Typing)
Python offers two ways to define an interface contract:

1. **`abc.ABC` (Nominal Typing / Explicit Inheritance):**
   Every implementation must explicitly inherit (`class EmailNotifier(BaseNotifier):`). If a third-party class already has `.send(message)` but does not inherit from `BaseNotifier`, it fails `isinstance` / nominal checks.
2. **`typing.Protocol` (Structural Typing / "Duck Typing with Static Types"):**
   Classes do **not** inherit from the `Protocol`. Any class that defines the required method names, parameter types, and return types automatically satisfies the contract:

```python
from typing import Protocol

class Notifier(Protocol):
    def send(self, message: str) -> str: ...   # `...` = signature stub only

class SlackNotifier:                           # No `(Notifier)` inheritance!
    def send(self, message: str) -> str:
        return f"[Slack] {message}"

def send_alert(notifier: Notifier, text: str) -> str:
    return notifier.send(text)
```
Look closely at the syntax inside `Notifier`:
- **`...` (`Ellipsis`)**: Not a placeholder you replace later—inside a `Protocol` method body, `...` tells Python and type checkers (`mypy`, `pyright`), *"This method has no body here; concrete classes must implement it."*
- **Why modern Python SDKs prefer `Protocol`**: You can plug in third-party classes you don't own or write minimal test doubles in 4 lines without importing an abstract base class.

### 1.4 Defensive Copying (`list(...)` & `dict(...)`) and Private Attributes (`_`)
Look at `ScriptedMockLLM.__init__` and `ReadOnlyStore.__init__`:
```python
class ScriptedMockLLM:
    def __init__(self, responses: list[str]) -> None:
        self._responses = list(responses)  # Copy! Don't alias caller's list

    def generate(self, prompt: str) -> str:
        if not self._responses:
            return '{"action": "final_answer", "text": "No scripted responses left."}'
        return self._responses.pop(0)
```
Three crucial Python idioms are happening here:
- **Defensive copy (`list(responses)`, `dict(initial_data)`):** If you wrote `self._responses = responses`, then calling `.pop(0)` inside `generate()` would delete items from the caller's original list! Wrapping in `list(...)` (or `dict(...)`) creates an independent shallow copy.
- **Leading underscore (`self._responses`, `self._data`):** A Python convention marking internal state that external callers should not touch directly.
- **Empty guard (`if not self._responses:`) & `.pop(0)`:** Empty lists are falsy in Python (`bool([]) == False`). Checking `if not self._responses:` before calling `.pop(0)` prevents `IndexError: pop from empty list`.

### 1.5 Union Return Types (`str | None`), `.get(key)`, and `PermissionError`
In `MemoryStore`:
```python
def load(self, key: str) -> str | None: ...
```
- **`str | None`** (Python 3.10+ union syntax) means `load` returns a `str` when the key exists, or `None` when it does not.
- **`self._data.get(key)`** matches that contract naturally: unlike `self._data[key]` (which raises `KeyError` on missing keys), `.get(key)` returns `None` by default.
- **`raise PermissionError("Store is read-only")`** signals an authorization/immutability violation using Python's standard exception class.
- **Negative testing with `try / except`:** In `exercise_11.py`, `run_checks()` verifies `ReadOnlyStore.save()` throws `PermissionError` by putting `raise AssertionError(...)` right after `ro.save(...)` inside `try:`, and catching `PermissionError` with `pass`. If `ro.save(...)` silently succeeds instead of raising, `AssertionError` fails the test!

---

## Part 2: Agentic AI Concepts Explained Simply

### 2.1 Why Production AI Teams Rely on Swappable Providers
Real-world agentic applications rarely talk to just one model or one storage backend:
- **Unit Tests & CI Pipelines:** Inject `ScriptedMockLLM`—runs in <1 millisecond, costs $0, works offline, and reproduces exact multi-step tool-calling trajectories deterministically.
- **Local Development:** Inject `RuleBasedLLM` or a local `OllamaProvider` so engineers can iterate without burning cloud API credits.
- **Production Model Routing:** Inject `GeminiFlashProvider` (low latency, low cost) for intent triage and `ClaudeProvider` or `GPTProvider` for deep multi-step reasoning—or switch providers immediately during an outage.
- **Swappable Memory & Tool Stores:** Defining `MemoryStore(Protocol)` lets the exact same agent use `InMemoryStore` in tests, `ReadOnlyStore` for immutable policy lookups, `SQLiteStore` locally, and `RedisStore` in production—without touching a single line of agent loop logic.

---

## Part 3: Line-by-Line Walkthrough of `example_11.py`

Open [example_11.py](example_11.py) and trace every component:

1. **Line 15:** `from typing import Protocol` imports Python's structural interface base class.
2. **Lines 21–25 (`Notifier(Protocol)`):** Declares the contract `def send(self, message: str) -> str: ...` using `...` (`Ellipsis`) for the stub body.
3. **Lines 28–39 (`EmailNotifier`, `SmsNotifier`):** Two independent classes implementing `.send(self, message: str) -> str`. Neither subclasses `Notifier`, yet both satisfy the `Notifier` contract structurally.
4. **Lines 42–44 (`send_alert`):** Accepts `notifier: Notifier` via dependency injection and delegates to `notifier.send(text)`.
5. **Lines 50–53 (`LLMProvider(Protocol)`):** Defines the agent's model contract: `def generate(self, prompt: str) -> str: ...`.
6. **Lines 56–69 (`ScriptedMockLLM`):**
   - `__init__` (lines 59–63) stores a defensive copy `self._responses = list(responses)`.
   - `generate` (lines 65–69) checks `if not self._responses:` and returns a JSON fallback if empty; otherwise removes and returns the next scripted string via `self._responses.pop(0)`.
7. **Lines 72–79 (`RuleBasedLLM`):** Inspects `prompt.lower()` (line 77) so `"Billing"`, `"BILLING"`, and `"billing"` all match `"billing" in prompt.lower()`, returning a tool-call JSON string or a final-answer JSON string.
8. **Lines 82–84 (`ask_agent`):** Calls `llm.generate(prompt)` identically regardless of which provider was injected.
9. **Lines 87–98 (`main()`):**
   - **Part A (lines 88–90):** Sends the same alert message through `EmailNotifier()` and `SmsNotifier()`.
   - **Part B (lines 92–98):** Instantiates `mock_llm` and `rule_llm` and passes both to `ask_agent(...)`.
10. **Lines 101–102:** Standard `if __name__ == "__main__": main()` entrypoint.

---

## Part 4: Step-by-Step Guide for `exercise_11.py`

Open [exercise_11.py](exercise_11.py) and implement both `MemoryStore` classes:

### Task 1: Complete `InMemoryStore` (Lines 25–52)
1. **`save(self, key: str, value: str) -> None`:**
   - Store the value in the dictionary: `self._data[key] = value`.
2. **`load(self, key: str) -> str | None`:**
   - Return `self._data.get(key)` (returns the string if present, or `None` if absent).

### Task 2: Complete `ReadOnlyStore` (Lines 55–76)
Notice `__init__` already creates a defensive copy: `self._data = dict(initial_data)`.
1. **`save(self, key: str, value: str) -> None`:**
   - Always block writes by executing: `raise PermissionError("Store is read-only")`.
2. **`load(self, key: str) -> str | None`:**
   - Return `self._data.get(key)`.

### Understanding `read_from_store` and `run_checks()` (Lines 79–100)
- `read_from_store(store: MemoryStore, key: str) -> str | None` demonstrates dependency injection: it accepts both `mem` (`InMemoryStore`) and `ro` (`ReadOnlyStore`) even though neither class inherits from `MemoryStore`.
- Lines 95–99 run a negative test ensuring `ro.save("policy", "v2")` raises `PermissionError`.

Run both files from the repository root:
```bash
python module_04_oop_typing_and_contracts/lessons/lesson_11_protocols_and_swappable_providers/example_11.py
python module_04_oop_typing_and_contracts/lessons/lesson_11_protocols_and_swappable_providers/exercise_11.py
```

---

## Common Pitfalls

1. **Instantiating a `Protocol` directly:** `LLMProvider()` is an interface specification, not a runnable provider—always instantiate concrete implementations like `ScriptedMockLLM(...)`.
2. **Aliasing a caller's mutable argument (`self._responses = responses`):** Popping items in `generate()` will silently destroy the caller's list. Always copy with `list(responses)` or `dict(initial_data)`.
3. **Using `self._data[key]` instead of `self._data.get(key)` in `load()`:** Raises `KeyError` on missing keys instead of returning `None` as promised by `-> str | None`.
4. **Mismatched method names or parameter signatures:** If `Protocol` declares `generate(self, prompt: str) -> str`, a class with `complete(self, prompt: str) -> str` does **not** satisfy the protocol.
5. **Subclassing `Protocol` unnecessarily on concrete implementations:** Concrete classes like `EmailNotifier` do not need `(Notifier)`—leaving it off keeps them decoupled from the interface definition.

### Quick Check Questions
1. How does `typing.Protocol` differ from inheriting from `abc.ABC`? *(Answer: `Protocol` uses structural typing—any class implementing the matching methods satisfies it without explicit inheritance.)*
2. Why is passing `llm: LLMProvider` into `ask_agent` better than creating `OpenAIClient()` inside `ask_agent`? *(Answer: It decouples the agent from any vendor, enabling offline deterministic tests and effortless provider swaps.)*
3. What does `...` (`Ellipsis`) inside a `Protocol` method body mean? *(Answer: It marks an interface method signature stub with no implementation body.)*
4. Why does `ScriptedMockLLM.__init__` write `self._responses = list(responses)` instead of `self._responses = responses`? *(Answer: To make a defensive copy so `.pop(0)` does not mutate the caller's original list.)*
5. Why should `InMemoryStore.load()` use `self._data.get(key)` rather than `self._data[key]`? *(Answer: `.get(key)` returns `None` when the key is missing to match `str | None`, whereas `[key]` raises `KeyError`.)*
