# Lesson 44: `@dataclass` & `default_factory`

**Lesson Goal:** Eliminate repetitive boilerplate with `@dataclass` (automatic `__init__`, `__repr__`, `__eq__`), enforce required-before-default field order, safely initialize mutable defaults via `field(default_factory=...)`, and nest dataclasses for agent state.  
**Estimated Time:** 25–30 minutes  
**Prerequisites:** Lessons 42–43 (classes, `__init__`, `self`), Module 05 (lists/dicts and aliasing traps)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| `@dataclass` | Decorator that writes `__init__`, `__repr__`, and `__eq__` for you. | A form stamp that fills in standard legal boilerplate automatically. | `@dataclass` |
| **Field annotation** | Required `name: type` declaration telling `@dataclass` what fields exist. | Labeling each blank box on a printed intake form. | `role: str` |
| `__repr__` | Readable string showing class name and all field values. | Printing a clear luggage tag instead of a barcode ID. | `Message(role='user', ...)` |
| `__eq__` | Compares two objects by their *values* (`==`) instead of memory address (`is`). | Two identical \$10 bills have equal value even though they are distinct objects. | `m1 == m2  # True` |
| **Required before default** | Fields without default values must appear before fields with defaults. | Asking for your name before offering optional toppings. | `name: str` before `ok: bool = True` |
| `field(default_factory=...)` | Calls a factory function (like `list` or `dict`) fresh for *every* instance. | Handing each new student their own blank notebook instead of sharing one. | `messages: list[str] = field(default_factory=list)` |
| **Nested dataclass** | A dataclass whose fields store instances of other dataclasses. | A folder (`AgentState`) holding labeled cards (`Message`, `ToolResult`). | `messages: list[Message] = field(default_factory=list)` |

---

## Part 1: Core Python — Step by Step

### 1.1 Why `@dataclass` Exists
Writing a plain data-holding class by hand repeats every field name 4 times (`__init__` params, `self.x = x`, `__repr__`, `__eq__`). With `@dataclass`, Python reads your field list and generates all three methods automatically!

> **Typing Note:** Dataclasses require simple field annotations like `str`, `int`, `bool`, `list[str]`, and `dict[str, str]`. Advanced typing (`str | None`, `Literal`, `Callable`, `Protocol`) is introduced in **Module 10**.

### 1.2 Auto `__init__`, `__repr__`, and Value Equality `__eq__`
- **`__init__`:** Accepts fields in declaration order (positional or keyword).
- **`__repr__`:** Prints `Message(role='user', content='Check API latency', tokens=12)` instead of `<Message object at 0x...>`.
- **`__eq__`:** `m1 == m2` returns `True` when all fields match, even though `m1 is m2` is `False`.

### 1.3 Why Mutable Defaults Need `default_factory`
```python
from dataclasses import dataclass, field

@dataclass
class StepLog:
    step: int
    notes: list[str] = field(default_factory=list)

a = StepLog(1)
b = StepLog(2)
a.notes.append("checked health")
print(a)
print(b)
```
Output:
```text
StepLog(step=1, notes=['checked health'])
StepLog(step=2, notes=[])
```
Remember the **mutable default trap** from Lesson 28 (`items=[]`)? Dataclasses actively **block** `notes: list[str] = []` with a `ValueError` so two sessions can never accidentally share one list! Passing `list` (without parentheses!) tells Python: *"Call `list()` fresh every time a new `StepLog` is created."*

### 1.4 Required Fields Before Default Fields
Just like Python function parameters, every field **without** a default value must come **before** fields **with** defaults:
```python
@dataclass
class ToolResult:
    tool_name: str      # required
    ok: bool            # required
    output: str         # required
    error: str = ""     # optional default
```

### 1.5 When to Pick a Plain Class vs. `@dataclass`

| Use a Plain `class` | Use a `@dataclass` |
| :--- | :--- |
| Coordinating behavior & rules (`AgentRunner`, `ToolRegistry`) | Holding structured data (`Message`, `ToolResult`, `AgentState`) |
| Complex custom `__init__` validation with `@property` | Clean auto `__init__`, `__repr__`, and value-based `__eq__` |
| Internal mutable state hidden behind `_private` fields | Nested records converted to logs, tests, or JSON snapshots |

> **Tip:** Both can work together! In the Module 09 project, `AgentSession` is a regular composed class that holds an `AgentState` dataclass alongside `BudgetGuard`, `MemoryStore`, and `ToolRegistry`.

---

## Part 2: Agentic AI Connection

Real agent loops pass structured messages, tool results, and state snapshots through every step. Compare a fragile dict to nested dataclasses:

- Dict version: `state["results"][0]["tool_nmae"]` — typo silently hides until runtime.
- Dataclass version: `state.results[0].tool_name` — crystal clear structure, instant readable logs, and reliable `==` checks in `unittest` (`self.assertEqual(msg, Message("user", "hi", 2))`)!

In `example_44.py`, `AgentState` nests **two** dataclasses cleanly:
- `messages: list[Message]` for conversation history
- `results: list[ToolResult]` for structured tool outcomes
- `metadata: dict[str, str]` for tags like `{"env": "prod"}`

Because every container uses `field(default_factory=...)`, `state_a` and `state_b` are guaranteed 100% isolated.

---

## Part 3: Line-by-Line Walkthrough of `example_44.py`

1. **Lines 7–11 (`Message`):** Models one chat message with required `role`, `content`, and optional `tokens: int = 0`.
2. **Lines 14–19 (`ToolResult`):** Captures `tool_name`, `ok`, `output`, and optional `error: str = ""`.
3. **Lines 22–38 (`AgentState`):**
   - Required fields first (`session_id`, `goal`).
   - Scalar defaults next (`step=0`, `max_steps=5`, `status="running"`).
   - Mutable defaults guarded by `field(default_factory=list)` and `field(default_factory=dict)`.
   - Helper methods `add_message()` and `record_result()` show that dataclasses can still have normal methods just like regular classes!
4. **Lines 41–62 (`main`):**
   - Creates `m1` and `m2` with identical values and verifies `repr(m1)`, `m1 == m2` (`True`), and `m1 is m2` (`False`).
   - Creates two separate `AgentState` objects (`state_a`, `state_b`), mutates `state_a`, and verifies `state_b` remains untouched with separate list objects (`state_a.messages is not state_b.messages`).

### Exact Output of `example_44.py`

```text
=== Lesson 44: Dataclasses & default_factory ===
Message repr: Message(role='user', content='Check API latency', tokens=12)
m1 == m2: True
m1 is m2: False
state_a: AgentState(session_id='sess-01', goal='Investigate 503 errors', step=1, max_steps=5, status='running', messages=[Message(role='user', content='Check payments service', tokens=10)], results=[ToolResult(tool_name='check_service', ok=True, output='503 spike detected', error='')], metadata={'env': 'prod'})
state_b messages count: 0
state_b metadata: {}
Separate message lists?: True
```

---

## Part 4: Common Errors & Fixes (Verbatim Python 3.12 Output)

### 1. Using a Raw Mutable Default (`= []`) -> `ValueError`
```text
ValueError: mutable default <class 'list'> for field messages is not allowed: use default_factory
```
**Fix:** Replace `= []` with `= field(default_factory=list)` (and `= {}` with `= field(default_factory=dict)`).

### 2. Putting a Required Field After a Default Field -> `TypeError`
```text
TypeError: non-default argument 'tool_name' follows default argument
```
**Fix:** Reorder fields so all required fields appear first, followed by fields with defaults or `default_factory`.

### 3. Omitting a Required Field When Creating an Instance -> `TypeError`
```text
Traceback (most recent call last):
  File "<string>", line 7, in <module>
TypeError: Message.__init__() missing 1 required positional argument: 'content'
```
**Fix:** Pass every required field value: `Message("user", "Hello")`.

### 4. Calling the Factory (`list()`) Instead of Passing It (`list`) -> `TypeError`
```text
Traceback (most recent call last):
  File "<string>", line 6, in <module>
  File "<string>", line 3, in __init__
TypeError: 'list' object is not callable
```
**Fix:** Pass the function name **without parentheses**: `field(default_factory=list)`.

---

## Part 5: Quick Check Quiz

1. Which three special methods does `@dataclass` generate automatically by default?
2. Why does `Message("user", "hi") == Message("user", "hi")` evaluate to `True` even though `is` evaluates to `False`?
3. Why must you write `default_factory=list` instead of `default_factory=list()`?
4. Can a `@dataclass` still contain regular methods like `add_message(self, ...)`?
5. What happens if you forget to write a type annotation on a field inside a `@dataclass` (e.g., `role = "user"`)?

<details>
<summary><b>Click to reveal answers</b></summary>

1. `__init__`, `__repr__`, and `__eq__`.
2. `@dataclass` generates value-based `__eq__` comparing field contents, whereas `is` checks whether both variables point to the exact same object in memory.
3. `default_factory` expects a *callable* to invoke later for each new instance. Writing `list()` calls it immediately and passes an empty list object, which is not callable.
4. Yes! Dataclasses are normal Python classes with auto-generated boilerplate methods; you can add any custom methods you want.
5. Without a type annotation, `@dataclass` treats it as a plain class attribute and leaves it out of `__init__`, `__repr__`, and `__eq__`.

</details>

### Mini Extension Challenge
Add a `total_tokens(self)` method to `AgentState` in a scratch copy that sums `msg.tokens` across `self.messages` using a generator expression (`sum(msg.tokens for msg in self.messages)`).

---

## Run Commands

```bash
python3 module_09_classes_and_agent_state/lessons/lesson_44_dataclasses_and_default_factory/example_44.py
python3 module_09_classes_and_agent_state/lessons/lesson_44_dataclasses_and_default_factory/exercise_44.py
python3 module_09_classes_and_agent_state/lessons/lesson_44_dataclasses_and_default_factory/solution_44.py
```
