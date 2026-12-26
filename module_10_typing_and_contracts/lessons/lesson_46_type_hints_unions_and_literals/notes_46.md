# Lesson 46: Type Hints, Unions & `Literal`

**Lesson Goal:** Write explicit Python 3.11+ type contracts for tools, messages, and agent state using `str | None`, `list[...]`, `dict[str, object]`, `Literal[...]`, `Callable[...]`, `TypedDict`, and type aliases — and understand why hints do *not* enforce at runtime.  
**Estimated Time:** 25–30 minutes  
**Prerequisites:** Modules 01–09 (functions, lists, dicts, classes, `dataclasses`)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| **Type hint** | Optional label stating what type a parameter or return value expects. | A label on a shipping box saying "FRAGILE GLASS". | `def greet(name: str) -> str:` |
| `str \| None` | Union type meaning "either a `str` or `None`". | A form field that accepts text or can be left blank. | `last_error: str \| None = None` |
| `list[str]` | List whose items are all strings. | An egg carton guaranteed to hold only eggs. | `hits: list[str] = []` |
| `dict[str, object]` | Dict with string keys and any kind of value. | A labeled storage shelf holding mixed tools or values. | `args: dict[str, object]` |
| `Literal[...]` | Restricts a value to specific exact constants. | A radio dial that only clicks onto 4 fixed stations. | `Role = Literal["user", "assistant"]` |
| `Callable[[A], R]` | Type of a function accepting argument `A` and returning `R`. | A plug shape specifying input pins and output power. | `ToolFn = Callable[[dict[str, object]], ToolResult]` |
| **Type alias** | Short, reusable name for a complex type expression. | Saving a long street address as "Office" in Maps. | `ToolRegistry = dict[str, ToolFn]` |
| `TypedDict` | Describes a plain `dict` with known key names and value types. | A checklist form with pre-printed field names. | `class AgentState(TypedDict): goal: str` |
| **Static type checker** | Tool (like `mypy` or `pyright`) that reads hints *before* code runs. | A proofreader catching typos before printing a book. | `mypy example_46.py` |

---

## Part 1: Core Python — Step by Step

### 1.1 Unions (`str | None`) and Generic Containers
Python 3.10+ lets you write unions cleanly with `|`, and Python 3.9+ supports built-in generics (`list[str]`, `dict[str, object]`) without importing `List` or `Dict`:

```python
def format_error(err: str | None) -> list[str]:
    return [] if err is None else [err]

print(format_error(None))
print(format_error("timeout"))
```
Exact output:
```text
[]
['timeout']
```

### 1.2 `Literal[...]` for Fixed Choices
Use `Literal` when only a handful of exact strings or ints make sense (such as chat roles or status flags):
```python
from typing import Literal

Role = Literal["system", "user", "assistant", "tool"]

def is_user_turn(role: Role) -> bool:
    return role == "user"

print(is_user_turn("user"), is_user_turn("assistant"))
```
Exact output:
```text
True False
```

### 1.3 `Callable` & Python 3.11+ Type Aliases
Keep complex signatures readable by naming them once at the top of your file:
```python
from collections.abc import Callable

ToolResult = dict[str, object]
ToolFn = Callable[[dict[str, object]], ToolResult]
```
> **Python 3.12+ Note:** In Python 3.12 and newer, you can also write `type ToolFn = Callable[[dict[str, object]], ToolResult]`. This repository uses the assignment form (`ToolFn = ...`) so every `.py` file runs cleanly on **Python 3.11+**.

### 1.4 Type Hints Do **NOT** Enforce at Runtime!
Python stores hints in `__annotations__`, **not** as runtime `if` checks:
```python
def add(a: int, b: int) -> int:
    return a + b

print(add("hi ", "there"))
print(add.__annotations__)
```
Exact output:
```text
hi there
{'a': <class 'int'>, 'b': <class 'int'>, 'return': <class 'int'>}
```
Static checkers (`mypy`, `pyright`, IDE squiggles) catch mismatches **before** you run code. To reject bad LLM JSON *while* your agent runs, you pair hints with **runtime validation** (Lesson 48).

---

## Part 2: Agentic AI Connection

As soon as an agent has more than two tools, passing unlabeled `dict`s everywhere turns into guesswork:
- What keys live inside `state`? → `AgentState(TypedDict)` answers instantly.
- Which roles are legal in `messages`? → `Role = Literal["system", "user", "assistant", "tool"]`.
- What signature must every tool share? → `ToolFn = Callable[[dict[str, object]], ToolResult]`.
- Can `last_error` be absent? → `str | None` forces callers to handle `None` explicitly.

Explicit contracts make your IDE autocomplete tool state, help static checkers catch bugs before deployment, and give LLM coding assistants crystal-clear specifications.

---

## Part 3: Line-by-Line Walkthrough of `example_46.py`

1. **Aliases (`Role`, `ToolResult`, `ToolFn`, `ToolRegistry`):** Define the shared vocabulary for roles, tool inputs/outputs, and tool registries using 3.11+ assignment syntax.
2. **`AgentState(TypedDict)`:** Declares the 4 keys every step expects (`goal`, `messages`, `steps_taken`, `last_error: str | None`).
3. **`search_docs` & `calculate_sla`:** Both match `ToolFn` — accepting `dict[str, object]` and returning `ToolResult` (`{"ok": bool, ...}`). Notice `calculate_sla` still performs runtime checks (`isinstance(..., bool)` excluded!).
4. **`format_message(role: Role, content: str, tool_name: str | None = None)`:** Omits `"tool_name"` unless explicitly provided.
5. **`invoke_tool(...)`:** Looks up `registry.get(tool_name)` (typed as `ToolFn | None`), increments `steps_taken`, handles missing tools cleanly, and appends formatted tool messages to `state["messages"]`.
6. **`main()`:** Runs three tool invocations (`calculate_sla`, `search_docs`, missing `delete_db`), prints `get_type_hints(format_message)`, and proves that passing `"invalid_role"` *still runs* at runtime because Python does not enforce annotations automatically.

### Exact Output of `example_46.py`

```text
=== Lesson 46: Type Hints, Unions & Literals ===
SLA result: {'ok': True, 'uptime_pct': 99.9, 'downtime_mins_per_month': 43.2}
Search result: {'ok': True, 'query': 'escalation', 'hits': ['runbook:escalation_guide.md']}
Missing tool result: {'ok': False, 'error': 'Unknown tool: delete_db'}
State summary: {'steps_taken': 3, 'message_count': 3, 'last_error': 'Unknown tool: delete_db'}
format_message hints: {'role': typing.Literal['system', 'user', 'assistant', 'tool'], 'content': <class 'str'>, 'tool_name': str | None, 'return': dict[str, str]}
Hints do NOT enforce at runtime: {'role': 'invalid_role', 'content': 'still runs!'}
```

---

## Part 4: Common Errors & Fixes (Verbatim Python 3.12 Output)

### 1. Using parentheses `(...)` instead of square brackets `[...]` with `Literal` -> `TypeError`
```text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/typing.py", line 501, in __call__
    raise TypeError(f"Cannot instantiate {self!r}")
TypeError: Cannot instantiate typing.Literal
```
**Fix:** Type subscripts always use square brackets: `Literal["ok", "err"]`, `list[str]`, `Callable[[int], str]`.

### 2. Unresolved forward-reference string in `get_type_hints()` -> `NameError`
```text
Traceback (most recent call last):
  File "<string>", line 3, in <module>
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/typing.py", line 2315, in get_type_hints
    hints[name] = _eval_type(value, globalns, localns, type_params)
                  ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/typing.py", line 415, in _eval_type
    return t._evaluate(globalns, localns, type_params, recursive_guard=recursive_guard)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/typing.py", line 947, in _evaluate
    eval(self.__forward_code__, globalns, localns),
    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "<string>", line 1, in <module>
NameError: name 'UnknownType' is not defined
```
**Fix:** Define or import the referenced type at module level (or pass `localns` to `get_type_hints`).

### 3. Passing `Literal[...]` (or `list[str]`) to `isinstance()` -> `TypeError`
```text
Traceback (most recent call last):
  File "<string>", line 3, in <module>
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/typing.py", line 1222, in __instancecheck__
    return self.__subclasscheck__(type(obj))
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/typing.py", line 1225, in __subclasscheck__
    raise TypeError("Subscripted generics cannot be used with"
TypeError: Subscripted generics cannot be used with class and instance checks
```
**Fix:** For runtime membership checks, use `val in ("ok", "err")` or `StrEnum` (Lesson 48). Note that simple unions like `isinstance("hi", str | None)` *are* supported!

### 4. Confusing a quoted string with the `str` type in `|` -> `TypeError`
```text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
TypeError: unsupported operand type(s) for |: 'str' and 'NoneType'
```
**Fix:** Write `str | None` (the `str` class), not `"hello" | None`.

---

## Part 5: Quick Check Quiz

1. What does `str | None` mean for a parameter annotation?
2. Why does Python allow `format_message("invalid_role", "still runs!")` even though `Role` is `Literal["system", "user", "assistant", "tool"]`?
3. What is the difference between `Callable[[str], int]` and `Callable[[dict[str, object]], dict[str, object]]`?
4. Why does this repo write `ToolFn = Callable[...]` instead of `type ToolFn = Callable[...]`?
5. When should you use `TypedDict` over a plain `dict[str, object]`?

<details>
<summary><b>Click to reveal answers</b></summary>

1. The parameter accepts either a `str` value or `None`.
2. Python stores type hints as metadata in `__annotations__` and does not enforce them at runtime; static checkers or explicit validators enforce them.
3. The first describes a function taking one `str` and returning an `int`; the second takes a `dict[str, object]` and returns a `dict[str, object]`.
4. The `type` statement was introduced in Python 3.12, whereas assignment-style aliases (`ToolFn = ...`) work cleanly on Python 3.11+.
5. When a dictionary has a fixed, known set of keys where each key has its own specific value type (like `AgentState`).

</details>

### Mini Extension Challenge
Add a `confidence: float | None` field to `AgentState` in `example_46.py` and create a third typed tool `ping_service` matching `ToolFn`.

---

## Run Commands

```bash
python3 module_10_typing_and_contracts/lessons/lesson_46_type_hints_unions_and_literals/example_46.py
python3 module_10_typing_and_contracts/lessons/lesson_46_type_hints_unions_and_literals/exercise_46.py
python3 module_10_typing_and_contracts/lessons/lesson_46_type_hints_unions_and_literals/solution_46.py
```
