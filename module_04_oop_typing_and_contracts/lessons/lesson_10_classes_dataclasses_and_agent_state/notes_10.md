# Lesson 10: Classes, Dataclasses & Agent State Objects

---

## Part 1: Core Python — Classes, `self`, Methods & `@dataclass`

### 1.1 Classes & Instances (Blueprints vs. Objects)
Think of a **`class`** as an architectural blueprint for a house, and an **object (instance)** as one actual house built from that blueprint. You can build many independent houses from one blueprint!

```python
class BudgetCounter:
    def __init__(self, limit: int) -> None:
        self.limit = limit      # Attribute stored on THIS specific instance
        self.used = 0

    def consume(self, amount: int) -> bool:
        if self.used + amount > self.limit:
            return False
        self.used += amount
        return True

b1 = BudgetCounter(limit=100)   # Instance 1
b2 = BudgetCounter(limit=50)    # Instance 2 (totally separate self.used!)
b1.consume(40)
print(b1.used, b2.used)         # 40 0
```
**Key pieces:**
- `__init__(self, ...)` is the **constructor**—Python runs it automatically when you call `BudgetCounter(...)`.
- `self` always refers to *the current object being created or called*. Every instance method takes `self` as its first parameter (though callers don't pass `self` manually).

### 1.2 Why `@dataclass` Exists
Writing `__init__`, `__repr__` (for readable printing), and `__eq__` (for `obj1 == obj2` comparisons) by hand for data-holding classes creates repetitive boilerplate. Python's `@dataclass` decorator generates all three automatically from typed attributes:

```python
from dataclasses import dataclass, field

@dataclass
class AgentNote:
    title: str
    priority: int = 2
    tags: list[str] = field(default_factory=list)
```

### 1.3 The `field(default_factory=list)` Rule (Critical!)
Why can't you write `tags: list[str] = []` inside `@dataclass`?
If Python reused one `[]` list across every `AgentNote()` instance, adding a tag to `note1.tags.append("urgent")` would secretly inject `"urgent"` into `note2.tags`! Python raises `ValueError` to save you from this bug. Writing `field(default_factory=list)` tells Python: *"Call `list()` to create a brand-new empty list for each new object."*

### 1.4 Immutability with `@dataclass(frozen=True)`
Adding `frozen=True` makes every field read-only after creation—ideal for audit events or tool specs that must never be modified mid-run:
```python
@dataclass(frozen=True)
class ToolEvent:
    step: int
    tool_name: str
```

---

## Part 2: Why This Matters in Agentic AI

In earlier modules, we stored messages and state in plain dictionaries (`state["msgs"][0]["txt"]`). Once an agent project grows beyond one file:
- A typo like `msg["contnet"]` silently creates a bug or crashes at runtime.
- Editors cannot autocomplete keys inside untyped nested dictionaries.

With `@dataclass` domain models (`Message`, `ToolResult`, `AgentState`, `AgentReport`):
1. Every field name and type is documented in one place.
2. State transitions become clean methods (`state.add_message(...)`, `state.can_continue()`).
3. Your architecture becomes immediately readable to any senior engineer reviewing your repo (and mirrors how `LangGraph`, `OpenAI Agents SDK`, and `PydanticAI` model agent state).

---

## Part 3: Walkthrough of `example_10.py`

In [example_10.py](example_10.py):
1. **Part A (`Simple Class & Dataclass Basics`):**
   - `BankAccount` shows a traditional class with manual `__init__` and `.deposit()`.
   - `QuickNote` shows `@dataclass` automatically printing `QuickNote(title='Study OOP', tags=['python', 'module04'])`.
2. **Part B (`AgentState` Dataclass):**
   - `Message(role, content)` models each conversation turn.
   - `AgentState` holds `goal`, `max_steps`, `steps`, `finished`, and `messages` (using `field(default_factory=list)`).
   - `while state.can_continue():` loops safely while `not state.finished and state.steps < state.max_steps`, recording a simulated tool result and marking `state.finished = True`.

---

## Part 4: Guide for `exercise_10.py`

In [exercise_10.py](exercise_10.py):
1. Complete `ToolResult` as a `@dataclass` with 3 fields: `tool_name: str`, `ok: bool`, `output: str`.
2. Complete `AgentSession` methods:
   - `add_result(self, result: ToolResult)`: call `self.results.append(result)` and `self.steps_used += 1`.
   - `remaining_steps(self) -> int`: return `max(0, self.max_steps - self.steps_used)`.
3. Notice how `run_checks()` creates two sessions (`s1` and `s2`) and asserts `len(s2.results) == 0`—confirming `field(default_factory=list)` kept their lists separate!

Run both files:
```bash
python module_04_oop_typing_and_contracts/lessons/lesson_10_classes_dataclasses_and_agent_state/example_10.py
python module_04_oop_typing_and_contracts/lessons/lesson_10_classes_dataclasses_and_agent_state/exercise_10.py
```

---

## Common Pitfalls

1. **Forgetting `self` in method definitions:** `def add_result(result):` raises `TypeError` when called as `s1.add_result(r1)` because Python passes `s1` automatically as the first argument (`self`).
2. **Forgetting `self.` when reading/updating attributes:** Inside a method, `steps_used += 1` creates a temporary local variable instead of updating `self.steps_used`.
3. **Writing `= []` or `= {}` in a dataclass:** Always use `field(default_factory=list)` or `field(default_factory=dict)`.

### Quick Check Questions
1. What does `self` refer to inside a class method? *(Answer: The specific object instance the method was called on.)*
2. Why does `@dataclass` forbid `messages: list[str] = []`? *(Answer: To prevent all instances from accidentally sharing the same mutable list.)*
3. What three methods does `@dataclass` generate automatically? *(Answer: `__init__`, `__repr__`, and `__eq__`.)*
