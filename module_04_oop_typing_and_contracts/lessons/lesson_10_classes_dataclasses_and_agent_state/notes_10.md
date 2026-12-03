# Lesson 10: Classes, Dataclasses & Agent State Objects

---

## Part 1: Core Python — Classes, Dataclasses & Agent State Objects

### What Is a Class and an Object?
So far we stored data in plain dictionaries like `{"name": "Asha", "score": 90}` and wrote separate functions to operate on them.
A **`class`** is a blueprint that bundles **data (attributes)** and **functions (methods)** together into one custom type!

```python
class Counter:
    def __init__(self, start: int = 0) -> None:
        self.value = start      # `self` refers to THIS specific object

    def increment(self) -> None:
        self.value += 1

c = Counter(start=10)   # Create an object (instance) from the Counter blueprint
c.increment()
print(c.value)          # 11
```
Let's decode the key words:
- `class Counter:` defines the blueprint.
- `__init__(self, ...)` runs automatically whenever you create a new object (`Counter(...)`).
- `self` means *"this specific object"*—allowing each instance to hold its own independent attributes.

### `@dataclass` — Clean Data Models Without Boilerplate
Writing `__init__`, `__repr__` (pretty printing), and `__eq__` (equality comparison) by hand for every class gets repetitive. Python's `@dataclass` decorator writes them automatically for you!

```python
from dataclasses import dataclass, field

@dataclass
class Task:
    title: str
    done: bool = False
    tags: list[str] = field(default_factory=list)  # Safe empty list per object!
```
> **Important Rule:** Never write `tags: list[str] = []` inside a `@dataclass`! Python shares one mutable list across all instances if you do. Always use `field(default_factory=list)`.

---

## Part 2: Why This Matters in Agentic AI

In Module 02, our messages and state were plain dictionaries (`{"role": "user", "content": "..."}`). If you misspell `"contnet"`, Python won't warn you until runtime!
With `@dataclass`, every part of your agent becomes explicit, readable, and IDE-autocompleted:
- `Message(role="user", content="Check status")`
- `ToolResult(tool_name="check_health", ok=True, output="200 OK")`
- `AgentState(goal="...", messages=[...], steps=0, max_steps=5)` with helper methods like `state.add_message(...)` and `state.has_budget()`.

---

## Part 3: Walkthrough of `example_10.py`

In [example_10.py](example_10.py):
1. **Part A (Simple Basics):** Shows a traditional `class BankAccount` (with `__init__` and `.deposit()`) alongside a `@dataclass` `Note` so you can compare them directly.
2. **Part B (`Message` & `AgentState` Dataclasses):**
   - Defines `Message` and `AgentState` using `@dataclass` and `field(default_factory=list)`.
   - `AgentState.record_turn(...)` appends a `Message` and increments `steps`.
   - `AgentState.can_continue()` checks `not self.finished and self.steps < self.max_steps`.

---

## Part 4: Guide for `exercise_10.py`

Open [exercise_10.py](exercise_10.py) and implement two dataclasses:
1. `ToolResult` with fields `tool_name: str`, `ok: bool`, `output: str`.
2. `AgentSession` with fields `goal: str`, `max_steps: int = 5`, `steps_used: int = 0`, `results: list[ToolResult] = field(default_factory=list)`, plus two methods:
   - `add_result(self, result: ToolResult) -> None` (appends to `self.results` and increments `self.steps_used`)
   - `remaining_steps(self) -> int` (returns `max(0, self.max_steps - self.steps_used)`).

Run `example_10.py` and `exercise_10.py`:
```bash
python module_04_oop_typing_and_contracts/lessons/lesson_10_classes_dataclasses_and_agent_state/example_10.py
python module_04_oop_typing_and_contracts/lessons/lesson_10_classes_dataclasses_and_agent_state/exercise_10.py
```

---

## Common Pitfalls

1. **Forgetting `self` as the first parameter of a method:** Every instance method inside a `class` must take `self` first (`def add_step(self, ...)`).
2. **Using `= []` instead of `field(default_factory=list)` in a dataclass:** Python raises `ValueError: mutable default <class 'list'> for field ... is not allowed`.

### Quick Check Questions
1. What is `self` inside a Python class method?
2. Why does `@dataclass` require `field(default_factory=list)` instead of `= []`?
3. Why are dataclasses safer than plain dictionaries for `AgentState`?
