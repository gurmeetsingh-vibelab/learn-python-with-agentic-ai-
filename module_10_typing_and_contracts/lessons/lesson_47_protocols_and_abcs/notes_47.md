# Lesson 47: `Protocol` & Abstract Base Classes (ABCs)

**Lesson Goal:** Define swappable provider interfaces with `typing.Protocol` (structural subtyping) and shared inheritance contracts with `abc.ABC` + `@abstractmethod` so you can swap `MockLLMProvider` ↔ OpenAI/Gemini/Anthropic adapters without editing agent logic.  
**Estimated Time:** 25–30 minutes  
**Prerequisites:** Modules 01–09 & Lesson 46 (classes, inheritance, dependency injection, type hints)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| `typing.Protocol` | Contract based on *methods present*, not inheritance. | A power outlet — any plug with matching prongs fits. | `class LLMProvider(Protocol):` |
| **Structural subtyping** | "If it has the right methods & attributes, it matches" (typed duck typing). | Any musician who can read jazz charts joins the band. | No `(LLMProvider)` base class needed |
| `...` (`Ellipsis`) | Placeholder body inside Protocol or abstract method signatures. | Blank lines on a contract template waiting to be filled. | `def complete(self, prompt: str) -> str: ...` |
| `@runtime_checkable` | Allows `isinstance(obj, MyProtocol)` checks while code runs. | A bouncer checking if you actually have a ticket at the door. | `isinstance(mock_llm, LLMProvider)` |
| `abc.ABC` | Base class for *nominal* (inheritance-based) abstract contracts. | A franchise blueprint every store must explicitly sign onto. | `class BaseTool(ABC):` |
| `@abstractmethod` | Marks a method every subclass *must* implement before instantiation. | A required signature line before a contract is valid. | `@abstractmethod def run(self, q: str): ...` |
| **Dependency injection** | Passing a provider/tool *into* an agent instead of hardcoding it. | Plugging any keyboard into a USB port instead of soldering one in. | `SupportAgent(llm=provider, tool=faq)` |

---

## Part 1: Core Python — Step by Step

### 1.1 `Protocol` with `...` (No Inheritance Needed!)
```python
from typing import Protocol, runtime_checkable

@runtime_checkable
class Greeter(Protocol):
    def greet(self, name: str) -> str:
        ...

class FriendlyBot:  # Does NOT inherit from Greeter!
    def greet(self, name: str) -> str:
        return f"Hi, {name}!"

print(isinstance(FriendlyBot(), Greeter))
```
Exact output:
```text
True
```
`FriendlyBot` satisfies `Greeter` purely because it implements a matching `greet` method.

### 1.2 `Protocol` vs. `abc.ABC` — When to Pick Which?

| Feature | `typing.Protocol` | `abc.ABC` + `@abstractmethod` |
| :--- | :--- | :--- |
| Requires inheritance? | **No** (structural / duck typing) | **Yes** (nominal / explicit subclass) |
| Can share default helper methods? | Rarely (interface-only) | **Yes** (e.g., `BaseTool.describe()`) |
| Works with third-party classes you can't edit? | **Yes!** | No |
| Blocks instantiating incomplete subclass? | Only via static checker / `isinstance` | **Yes, at instantiation time (`TypeError`)** |

### 1.3 Subtle Gotcha: `issubclass()` on `@runtime_checkable Protocol`
For a `@runtime_checkable Protocol`, `issubclass(MyClass, MyProtocol)` checks *structural* membership (whether the methods exist), **not** inheritance! To verify whether a class explicitly inherited from a Protocol, check `MyProtocol in MyClass.__mro__`.

### 1.4 Dependency Injection Keeps Agent Code Closed for Modification
```python
def run_prompt(prompt: str, llm: LLMProvider) -> str:
    return llm.complete(prompt)
```
Pass `MockLLMProvider` in unit tests, `OpenAIAdapter` in staging, and `GeminiAdapter` in production — `run_prompt` never changes a single line.

---

## Part 2: Agentic AI Connection

Hardcoding `openai.chat.completions.create(...)` inside your agent loop locks you into one vendor and makes offline testing painful. Defining an `LLMProvider` `Protocol` gives you **three superpowers**:
1. **Zero-cost tests:** Inject `MockLLMProvider` in `unittest` — instant, deterministic, offline.
2. **Multi-vendor resilience:** Swap `OpenAIAdapterStub` ↔ `GeminiAdapterStub` ↔ `AnthropicAdapterStub` via configuration alone.
3. **Clean separation:** Tool execution, retry logic, and logging live in your agent core; API payloads stay isolated inside tiny adapter classes.

---

## Part 3: Line-by-Line Walkthrough of `example_47.py`

1. **`@runtime_checkable class LLMProvider(Protocol)`:** Requires a `model_name: str` attribute and a `complete(self, prompt: str) -> str` method. Uses `...` as the placeholder body.
2. **`class BaseTool(ABC)`:** Combines shared constructor/helper (`describe()`) with an `@abstractmethod def run(self, query: str) -> str` that subclasses must implement.
3. **`class FAQTool(BaseTool)`:** Explicitly inherits `BaseTool` and implements `run()`.
4. **`MockLLMProvider`, `OpenAIAdapterStub`, `GeminiAdapterStub`:** Three independent classes with **no inheritance** from `LLMProvider` — all satisfy the Protocol structurally.
5. **`BrokenProvider`:** Has `model_name` but omits `complete()`, so `isinstance(BrokenProvider(), LLMProvider)` returns `False`.
6. **`SupportAgent(llm, tool)`:** Checks `isinstance(llm, LLMProvider)` at runtime (raising `TypeError` immediately for broken adapters), runs the tool, builds the prompt, and delegates completion to whichever provider was injected.

### Exact Output of `example_47.py`

```text
=== Lesson 47: Protocols, ABCs & Swappable LLM Providers ===
-> mock-offline-v1 | Tool<faq_lookup> | Refunds take 5 business days.
-> gpt-4o-mini-stub | Tool<faq_lookup> | [OpenAI:gpt-4o-mini-stub] Answering: Question: How long do refunds take?
-> gemini-2.5-flash-stub | Tool<faq_lookup> | [Gemini:gemini-2.5-flash-stub] Answering: Question: How long do refunds take?
MockLLMProvider satisfies LLMProvider? True
BrokenProvider satisfies LLMProvider? False
```

---

## Part 4: Common Errors & Fixes (Verbatim Python 3.12 Output)

### 1. Calling `isinstance()` on a Protocol without `@runtime_checkable` -> `TypeError`
```text
Traceback (most recent call last):
  File "<string>", line 4, in <module>
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/typing.py", line 1917, in __instancecheck__
    raise TypeError("Instance and class checks can only be used with"
TypeError: Instance and class checks can only be used with @runtime_checkable protocols
```
**Fix:** Add `@runtime_checkable` directly above `class P(Protocol):`.

### 2. Instantiating an `ABC` directly -> `TypeError`
```text
Traceback (most recent call last):
  File "<string>", line 5, in <module>
TypeError: Can't instantiate abstract class Base without an implementation for abstract method 'run'
```
**Fix:** Create a concrete subclass that implements every `@abstractmethod`, then instantiate the subclass.

### 3. Subclass forgets to implement an `@abstractmethod` -> `TypeError`
```text
Traceback (most recent call last):
  File "<string>", line 7, in <module>
TypeError: Can't instantiate abstract class Sub without an implementation for abstract method 'run'
```
**Fix:** Define `def run(self) -> str:` on `Sub`.

### 4. Instantiating a `Protocol` directly -> `TypeError`
```text
Traceback (most recent call last):
  File "<string>", line 4, in <module>
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/typing.py", line 1774, in _no_init_or_replace_init
    raise TypeError('Protocols cannot be instantiated')
TypeError: Protocols cannot be instantiated
```
**Fix:** Protocols are contracts, not concrete objects — instantiate a class that implements the Protocol's methods.

---

## Part 5: Quick Check Quiz

1. Does a class need to write `class MyLLM(LLMProvider):` to satisfy a `Protocol`?
2. What decorator must be added to a `Protocol` before calling `isinstance(obj, MyProtocol)`?
3. When is `abc.ABC` a better choice than `Protocol`?
4. What does `...` (`Ellipsis`) mean inside a `Protocol` method body?
5. How does `SupportAgent` fail fast if someone passes an object missing `complete()`?

<details>
<summary><b>Click to reveal answers</b></summary>

1. No — `Protocol` uses structural subtyping (matching method names/attributes), so no inheritance is required.
2. `@runtime_checkable` (imported from `typing`).
3. When you own the hierarchy, want subclasses to share concrete helper methods, and want Python to block instantiating incomplete subclasses immediately.
4. It serves as a clean placeholder indicating "signature only — implementing classes provide the real body."
5. It checks `if not isinstance(llm, LLMProvider): raise TypeError(...)` inside `__init__`.

</details>

### Mini Extension Challenge
Add an `AnthropicAdapterStub` class (without inheriting `LLMProvider`) to `example_47.py` and append it to `providers` — verify `SupportAgent` works without changing a single line of `SupportAgent`.

---

## Run Commands

```bash
python3 module_10_typing_and_contracts/lessons/lesson_47_protocols_and_abcs/example_47.py
python3 module_10_typing_and_contracts/lessons/lesson_47_protocols_and_abcs/exercise_47.py
python3 module_10_typing_and_contracts/lessons/lesson_47_protocols_and_abcs/solution_47.py
```
