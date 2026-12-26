# Lesson 43: Encapsulation & Composition

**Lesson Goal:** Protect object invariants using `_private` naming, `@property` getters/setters with validation, defensive copies, and assemble modular agents through **composition over inheritance**.  
**Estimated Time:** 25–30 minutes  
**Prerequisites:** Lesson 42 (classes, `__init__`, `self`, methods) and Module 06 (functions as values, dispatch dicts)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| **Encapsulation** | Hiding raw internal data behind safe methods/properties. | A bank teller window instead of walking into the vault. | `self._used = 0` |
| `_private` convention | Leading underscore telling callers "internal — do not edit directly." | A "Staff Only" sticker on a back-office door. | `self._messages = []` |
| `@property` | Turns a method into a read-only attribute access. | A glass gauge showing fuel level without letting you poke the tank. | `budget.remaining` |
| `@name.setter` | Runs validation code whenever someone writes `obj.name = value`. | A bouncer checking IDs before letting anyone change the limit. | `@max_steps.setter` |
| **Defensive copy** | Returning a fresh `list(...)` copy so callers cannot mutate internal state. | Handing someone a photocopy of a contract, not the original. | `return list(self._messages)` |
| **Composition ("has-a")** | Building a complex object by combining smaller focused objects inside it. | Building a car out of an engine, brakes, and GPS modules. | `AgentRunner(name, memory, tools, budget)` |
| **Inheritance ("is-a")** | Subclassing a parent class to reuse its behavior (use sparingly!). | Saying a `SportsCar` *is a* `Car`. | `class TestX(unittest.TestCase):` |
| **Invariant** | A rule that must *always* stay true (e.g., `max_steps > 0`). | A thermostat refusing to be set to `-900` degrees. | `if value <= 0: raise ValueError(...)` |

---

## Part 1: Core Python — Step by Step

### 1.1 The `_private` Convention
Python does not lock attributes behind a compiler wall. Instead, developers mark internal state with a **single leading underscore** (`_used`, `_messages`, `_tools`). It signals: *"Use the public methods/properties — changing this directly may break invariants."*

### 1.2 Computed & Read-Only Values with `@property`
```python
class SafeRatio:
    def __init__(self, numerator, denominator):
        self._numerator = numerator
        self._denominator = denominator

    @property
    def value(self):
        return self._numerator / self._denominator

r = SafeRatio(3, 4)
print(r.value)
```
Output:
```text
0.75
```
Notice there are **no parentheses** on `r.value`, yet it computes the answer fresh every time — and because there is no `@value.setter`, callers cannot overwrite `r.value = 99`.

### 1.3 Validated Updates with `@max_steps.setter`
When an attribute *should* be writable, pair `@property` with `@<name>.setter` to enforce invariants both at setup and later:
```python
@max_steps.setter
def max_steps(self, value):
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise ValueError("max_steps must be a positive int")
    self._max_steps = value
```
Why check `isinstance(value, bool)`? In Python, `bool` is a subclass of `int`, so `isinstance(True, int)` is `True`! Checking `bool` first stops `StepBudget(True)` from sneaking in as `max_steps=1`.

### 1.4 Composition Over Inheritance ("has-a" vs. "is-a")
Beginners often force inheritance chains like `class ToolBudgetMemoryAgent(Memory, Budget, Tools)`. That creates brittle coupling. **Composition** keeps each piece small, single-purpose, and swappable:
- `AgentRunner` **has a** `MemoryStore`
- `AgentRunner` **has a** `ToolRegistry`
- `AgentRunner` **has a** `StepBudget`

| Design Choice | Relationship | Example in This Course | When to Prefer |
| :--- | :--- | :--- | :--- |
| **Composition** | "has-a" | `AgentRunner` holds `MemoryStore`, `ToolRegistry`, `StepBudget` | Default choice for almost all agent code |
| **Inheritance** | "is-a" | `class TestAgentSafety(unittest.TestCase):` | Extending a framework base class explicitly built for subclassing |

---

## Part 2: Agentic AI Connection

Unprotected agent state fails quietly in three expensive ways:

1. **Corrupted budgets:** Someone sets `budget.max_steps = 0` or `-1` and causes bizarre loop math. `@max_steps.setter` raises `ValueError` immediately.
2. **Memory tampering:** A logging helper receives `memory.messages` and accidentally calls `.pop()` or `.append()`, erasing conversation history. Returning `list(self._messages)` isolates internal state.
3. **Rigid god-classes:** If memory, tools, and budgets are fused into one giant class, swapping an in-memory store for SQLite (Module 13) requires rewriting the whole agent. Composition lets you swap just `MemoryStore` while keeping `AgentRunner` untouched.

Look at how clean the composed call reads:
```python
runner = AgentRunner("ops-runner", memory, tools, budget)
```
Every component can be unit-tested by itself in milliseconds!

---

## Part 3: Line-by-Line Walkthrough of `example_43.py`

1. **`StepBudget` (lines 5–39):**
   - Stores `_max_steps` and `_used` privately; assigns `self.max_steps = max_steps` inside `__init__` so the setter validates right away.
   - `@max_steps.setter` rejects `bool`, non-`int`, `<= 0`, and shrinking below `_used`.
   - `@property` exposes `used` and computed `remaining` as read-only values.
   - `consume(amount=1)` guards `amount` and raises `RuntimeError` if over budget.
2. **`MemoryStore` (lines 42–57):**
   - Holds `_messages = []`.
   - `@property def messages(self)` returns `list(self._messages)` (defensive copy).
   - `add(role, content)` strips whitespace and rejects blank strings.
3. **`ToolRegistry` (lines 60–74):**
   - Maps tool names to functions inside `_tools`.
   - `run(name, arg_text)` raises a clear `KeyError` if an unknown tool is requested.
4. **`AgentRunner` (lines 77–96):**
   - Accepts `memory`, `tools`, and `budget` via `__init__` (composition!).
   - `execute_step(tool_name, arg_text)` consumes 1 step, runs the tool, records the observation in `memory`, and returns it.
5. **`main()` (lines 108–137):** Runs two valid steps, verifies step 3 is blocked by `RuntimeError`, tries injecting `"attacker"` into `memory.messages` (internal count stays `2`!), tries setting `budget.max_steps = 0` (`ValueError`), and prints the final report.

### Exact Output of `example_43.py`

```text
=== Lesson 43: Encapsulation & Composition ===
Step 1: degraded (503 spikes)
Step 2: 3
Step 3 blocked: step budget exhausted
Internal memory count after external append: 2
Invalid max_steps blocked: max_steps must be a positive int
ops-runner | steps: 2/2 | messages: 2 | tools: ['check_service', 'count_words']
```

---

## Part 4: Common Errors & Fixes (Verbatim Python 3.12 Output)

### 1. Assigning to a Read-Only `@property` -> `AttributeError`
```text
Traceback (most recent call last):
  File "<string>", line 9, in <module>
AttributeError: property 'remaining' of 'Budget' object has no setter
```
**Fix:** Either update state through a method (like `budget.consume(1)`) or add a validated `@remaining.setter` only if direct assignment actually makes sense.

### 2. Missing `_` Backing Field Inside `@property` -> `RecursionError`
```text
Traceback (most recent call last):
  File "<string>", line 11, in <module>
  File "<string>", line 4, in __init__
  File "<string>", line 10, in limit
  File "<string>", line 10, in limit
  File "<string>", line 10, in limit
  [Previous line repeated 995 more times]
RecursionError: maximum recursion depth exceeded
```
**Fix:** Always store the real value on `self._limit` (with the leading underscore), never `self.limit` inside the `limit` getter or setter!

### 3. Calling an Unregistered Tool -> `KeyError`
```text
Traceback (most recent call last):
  File "<string>", line 3, in <module>
KeyError: 'delete_db'
```
**Fix:** Check `if name not in self._tools:` and either raise a helpful error message or return a structured error observation.

### 4. Assigning `self.limit = limit` Without a Setter -> `AttributeError`
```text
Traceback (most recent call last):
  File "<string>", line 9, in <module>
  File "<string>", line 5, in __init__
AttributeError: property 'limit' of 'Budget' object has no setter
```
**Fix:** Define `@limit.setter` before assigning to `self.limit` in `__init__`, or assign `self._limit = limit` if the attribute is meant to be read-only.

---

## Part 5: Quick Check Quiz

1. Does a leading underscore (`self._used`) prevent Python from reading the attribute at runtime?
2. Why does `MemoryStore.messages` return `list(self._messages)` instead of `self._messages`?
3. Why should `AgentRunner` *receive* `memory`, `tools`, and `budget` in `__init__` rather than inheriting from all three?
4. Why does `StepBudget.max_steps.setter` explicitly reject `isinstance(value, bool)`?
5. What happens if `execute_step` calls `self.tools.run(...)` *before* `self.budget.consume(1)` when the budget is already exhausted?

<details>
<summary><b>Click to reveal answers</b></summary>

1. No — it is a strong Python naming convention signaling internal state, not a hard access lock.
2. Returning `list(self._messages)` hands callers a shallow copy, so calling `.append()` or `.pop()` on the returned list cannot corrupt `_messages`.
3. Composition keeps each class focused on one job, avoids name collisions, and lets you swap components easily in tests and production.
4. Because `bool` subclasses `int` in Python, so `True` would otherwise sneak past `isinstance(value, int)` and act like `1`.
5. The tool would execute even though the agent is out of budget! Always check/consume budget *before* executing side-effecting tools.

</details>

### Mini Extension Challenge
Add a `clear()` method or a `last_message` `@property` to `MemoryStore` that returns the most recent message dict (or `None` when memory is empty) without exposing the underlying `_messages` list.

---

## Run Commands

```bash
python3 module_09_classes_and_agent_state/lessons/lesson_43_encapsulation_and_composition/example_43.py
python3 module_09_classes_and_agent_state/lessons/lesson_43_encapsulation_and_composition/exercise_43.py
python3 module_09_classes_and_agent_state/lessons/lesson_43_encapsulation_and_composition/solution_43.py
```
