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

## Part 1: Core Python — `Protocol`, `...`, Dependency Injection & Defensive Copies

### 1.1 The Problem: Tight Coupling
Imagine writing an agent helper that creates its LLM client right inside the function body:

```python
def run_agent(prompt: str) -> str:
    client = OpenAIClient(api_key="...")   # Hardcoded inside!
    return client.generate(prompt)
```

This creates **tight coupling**:
- You cannot run fast offline unit tests without network access, API keys, or paying token costs.
- Switching from OpenAI to Gemini, Anthropic, or a local Ollama server forces you to edit `run_agent` itself.

### 1.2 Dependency Injection (Pass Collaborators In!)
**Dependency injection (DI)** is a simple, powerful fix: instead of building dependencies *inside* `run_agent`, **accept them as parameters**:

```python
def ask_agent(prompt: str, llm: LLMProvider) -> str:
    return llm.generate(prompt)
```

Now `ask_agent` contains zero vendor imports. You can pass `ScriptedMockLLM(...)` in unit tests, `RuleBasedLLM()` in offline demos, or `GeminiProvider(...)` in production—and the exact same `ask_agent` code runs untouched.

### 1.3 `typing.Protocol` vs. `abc.ABC` (Structural vs. Nominal Typing)
When `ask_agent` writes `llm: LLMProvider`, what is `LLMProvider`? Python offers two ways to define an interface contract:

1. **`abc.ABC` (Nominal Typing / Explicit Inheritance):**
   Every implementation must explicitly inherit from a base class (`class EmailNotifier(BaseNotifier):`). If a third-party class already has `.send(message)` but does not inherit from `BaseNotifier`, nominal checks reject it.
2. **`typing.Protocol` (Structural Typing / "Duck Typing with Static Types"):**
   Classes do **not** inherit from the `Protocol`. Any class that implements the required method names, parameter types, and return types automatically satisfies the contract:

```python
from typing import Protocol

class Notifier(Protocol):
    # `...` (Ellipsis) marks a signature stub with no implementation body.
    def send(self, message: str) -> str: ...

class EmailNotifier:                 # Notice: NO `(Notifier)` inheritance!
    def send(self, message: str) -> str:
        return f"[Email] {message}"

def send_alert(notifier: Notifier, text: str) -> str:
    return notifier.send(text)
```

Look closely at the syntax inside `Notifier`:
- **`...` (`Ellipsis`):** Not a "TODO" you fill in later! Inside a `Protocol` method body, Python's three-dot `...` literal tells Python and static type checkers (`mypy`, `pyright`), *"This method has no body here; any concrete class matching this signature satisfies the protocol."*
- **Why modern Python SDKs prefer `Protocol`:** You can plug in third-party classes you don't own, or write tiny test doubles in 4 lines, without coupling them to a shared base class.

### 1.4 Defensive Copying (`list(...)` & `dict(...)`) and Private Attributes (`_`)
Look at how `ScriptedMockLLM` stores its scripted replies:

```python
class ScriptedMockLLM:
    def __init__(self, responses: list[str]) -> None:
        self._responses = list(responses)  # Defensive copy!

    def generate(self, prompt: str) -> str:
        if not self._responses:
            return '{"action": "final_answer", "text": "No scripted responses left."}'
        return self._responses.pop(0)
```

Three important Python habits are working together here:
- **Defensive copy (`list(responses)`, `dict(initial_data)`):** If you wrote `self._responses = responses`, then calling `.pop(0)` inside `generate()` would delete items from the caller's original list! Wrapping in `list(...)` (or `dict(...)`) creates an independent shallow copy.
- **Leading underscore (`self._responses`, `self._data`):** A Python naming convention signaling *"internal private state—external callers should use public methods instead of touching this directly."*
- **Empty guard (`if not self._responses:`) & `.pop(0)`:** Empty lists are falsy in Python (`bool([]) == False`). Checking `if not self._responses:` before `.pop(0)` prevents `IndexError: pop from empty list` once all scripted replies are consumed.

### 1.5 Union Return Types (`str | None`), `.get(key)`, and `PermissionError`
In `MemoryStore`:

```python
def load(self, key: str) -> str | None: ...
```

- **`str | None`** (Python 3.10+ union syntax) means `load` returns a `str` when the key exists, or `None` when it is absent.
- **`self._data.get(key)`** matches that contract naturally: unlike `self._data[key]` (which crashes with `KeyError` on missing keys), `.get(key)` returns `None` by default.
- **`raise PermissionError("Store is read-only")`** uses Python's built-in exception class to block unauthorized writes.
- **Negative testing with `try / except`:** To prove a read-only store actually blocks writes, tests wrap `ro.save(...)` in `try:` followed by `raise AssertionError(...)`, and catch `except PermissionError: pass`. If `ro.save(...)` silently succeeds instead of raising, `AssertionError` fails the test!

---

## Part 2: Agentic AI Concepts Explained Simply (With Examples & Output)

### 2.1 Why Production AI Teams Rely on Swappable Providers
Real-world agentic applications rarely talk to just one model or one storage backend:
- **Unit Tests & CI Pipelines:** Inject `ScriptedMockLLM`—runs in <1 millisecond, costs $0, works offline, and replays exact multi-step tool-calling sequences deterministically.
- **Local Development:** Inject `RuleBasedLLM` or a local `OllamaProvider` so engineers iterate without burning cloud API credits.
- **Production Model Routing:** Inject a fast, low-cost model (`GeminiFlashProvider`) for intent triage and a deeper model for complex reasoning—or fail over to another vendor during an outage without editing the agent loop.
- **Swappable Memory & Tool Stores:** Defining `MemoryStore(Protocol)` lets the exact same agent use `InMemoryStore` in tests, `ReadOnlyStore` for immutable policy lookups, `SQLiteStore` locally, and `RedisStore` in production.

### 2.2 Example 1: Swapping `ScriptedMockLLM` and `RuleBasedLLM` Without Changing `ask_agent`
Watch how the exact same `ask_agent(prompt, llm)` function works with two completely different providers that never inherit from `LLMProvider`:

```python
from typing import Protocol

class LLMProvider(Protocol):
    def generate(self, prompt: str) -> str: ...

class ScriptedMockLLM:
    def __init__(self, responses: list[str]) -> None:
        self._responses = list(responses)

    def generate(self, prompt: str) -> str:
        if not self._responses:
            return '{"action": "final_answer", "text": "No scripted responses left."}'
        return self._responses.pop(0)

class RuleBasedLLM:
    def generate(self, prompt: str) -> str:
        if "billing" in prompt.lower():
            return '{"action": "call_tool", "tool": "lookup_invoice"}'
        return '{"action": "final_answer", "text": "Handled via general knowledge."}'

def ask_agent(prompt: str, llm: LLMProvider) -> str:
    return llm.generate(prompt)

mock_llm = ScriptedMockLLM(['{"action": "call_tool", "tool": "check_health"}'])
rule_llm = RuleBasedLLM()

print("Mock ->", ask_agent("Check API", mock_llm))
print("Mock (exhausted) ->", ask_agent("Check API again", mock_llm))
print("Rule ->", ask_agent("Customer BILLING issue", rule_llm))
```

**Output:**
```text
Mock -> {"action": "call_tool", "tool": "check_health"}
Mock (exhausted) -> {"action": "final_answer", "text": "No scripted responses left."}
Rule -> {"action": "call_tool", "tool": "lookup_invoice"}
```

### 2.3 Example 2: Swappable `MemoryStore` Protocol with `ReadOnlyStore` Protection
Here a single `read_from_store(store: MemoryStore, key: str)` helper works with both a mutable store and a read-only policy store:

```python
from typing import Protocol

class MemoryStore(Protocol):
    def save(self, key: str, value: str) -> None: ...
    def load(self, key: str) -> str | None: ...

class DictStore:
    def __init__(self) -> None:
        self._data: dict[str, str] = {}
    def save(self, key: str, value: str) -> None:
        self._data[key] = value
    def load(self, key: str) -> str | None:
        return self._data.get(key)

class ReadOnlyPolicyStore:
    def __init__(self, initial: dict[str, str]) -> None:
        self._data = dict(initial)
    def save(self, key: str, value: str) -> None:
        raise PermissionError("Store is read-only")
    def load(self, key: str) -> str | None:
        return self._data.get(key)

def read_from_store(store: MemoryStore, key: str) -> str | None:
    return store.load(key)

mem = DictStore()
mem.save("last_tool", "search_kb")
ro = ReadOnlyPolicyStore({"refund_limit": "$500"})

print("mem.load('last_tool'):", read_from_store(mem, "last_tool"))
print("mem.load('missing'):", read_from_store(mem, "missing"))
print("ro.load('refund_limit'):", read_from_store(ro, "refund_limit"))
```

**Output:**
```text
mem.load('last_tool'): search_kb
mem.load('missing'): None
ro.load('refund_limit'): $500
```

---

## Practice: Run the Example & Exercise

1. Run [example_11.py](example_11.py) to see `Notifier`, `LLMProvider`, `ScriptedMockLLM`, and `RuleBasedLLM` in action:
```bash
python module_04_oop_typing_and_contracts/lessons/lesson_11_protocols_and_swappable_providers/example_11.py
```
2. Open [exercise_11.py](exercise_11.py), implement `InMemoryStore` and `ReadOnlyStore`, and run it until you see `All Lesson 11 checks passed!`:
```bash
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
