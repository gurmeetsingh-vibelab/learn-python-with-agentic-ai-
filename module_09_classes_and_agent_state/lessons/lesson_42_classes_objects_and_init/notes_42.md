# Lesson 42: Classes, Objects, `__init__` & `self`

**Lesson Goal:** Create reusable Python classes with `__init__`, `self`, instance attributes, methods, and shared class attributes to model isolated agent sessions and budget counters.  
**Estimated Time:** 25–30 minutes  
**Prerequisites:** Modules 01–08 (variables, functions, dicts, control flow, `unittest` minimal class preview)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| `class` | A blueprint describing what data and actions objects have. | An architectural floor plan for building houses. | `class AgentSession:` |
| **Instance / Object** | One concrete item created by calling a class. | A specific house built from that floor plan. | `triage = AgentSession("triage-bot")` |
| `__init__` | Setup method Python runs automatically when creating an object. | Move-in checklist assigning furniture to a new house. | `def __init__(self, agent_name):` |
| `self` | Inside a method, refers to *this specific* instance. | Saying "my front door" instead of "every front door." | `self.steps_used = 0` |
| **Instance attribute** | Data stored separately on each individual object. | Each apartment's own electricity meter reading. | `self.tokens_used += tokens` |
| **Class attribute** | Data defined on the class itself, shared as a default/counter. | The building's shared lobby clock or total unit count. | `default_max_steps = 5` |
| **Method** | A function defined inside a class that operates on `self`. | A thermostat button mounted on each apartment wall. | `def remaining_steps(self):` |
| **Shadowing** | Assigning a class attribute name on an instance hides the class value *only* on that object. | Hanging a sticky note over your apartment's copy of the lobby rules. | `triage.default_max_steps = 99` |

---

## Part 1: Core Python — Step by Step

### 1.1 From Loose Dictionaries to a Class
In Modules 05–06 you tracked an agent run with loose dicts and helper functions:
```python
session = {"name": "triage", "steps": 0, "tokens": 0}
```
Loose dicts work for tiny scripts, but every function must remember exact key names like `"steps"` vs `"step"`. A **class** bundles the data *and* the functions that safely update it into one clear blueprint.

### 1.2 Blueprints, `__init__`, and `self`
```python
class TicketCounter:
    prefix = "INC"

    def __init__(self, start=0):
        self.count = start

    def next_id(self):
        self.count += 1
        return f"{self.prefix}-{self.count}"

c = TicketCounter(10)
print(c.next_id(), c.next_id())
```
Output:
```text
INC-11 INC-12
```
When you call `TicketCounter(10)`, Python silently does three steps:
1. Allocates a brand-new empty `TicketCounter` object.
2. Passes that object as the first argument (`self`) into `__init__(self, 10)`.
3. Returns the initialized object and binds it to `c`.

### 1.3 Class Attributes vs. Instance Attributes
- **Class attribute (`prefix = "INC"`, `total_sessions_created = 0`):** Lives *once* on the class itself. Always update shared counters through the **class name** (`AgentSession.total_sessions_created += 1`), not `self`.
- **Instance attribute (`self.count = start`):** Lives *inside* each object. Changing `c1.count` never touches `c2.count`.

### 1.4 The Shadowing Trap
If you read `triage.default_max_steps`, Python checks `triage` first, then falls back to `AgentSession`. If you **assign** `triage.default_max_steps = 99`, Python creates a brand-new instance attribute on `triage` without modifying `AgentSession.default_max_steps` or any other session!

### 1.5 Attribute Lookup Order & Dict vs. Class at a Glance

When you evaluate `obj.name`, Python follows a predictable two-step lookup:
1. Check `obj`'s own instance dictionary (`obj.__dict__`).
2. If not found, check the class (`ClassName`) for a class attribute or method.

| Approach | Best For | Weakness |
| :--- | :--- | :--- |
| Plain `dict` | Quick one-off JSON blobs | Typos in keys (`"stpes"`) fail silently or raise `KeyError` |
| `class` | State + rules that change together (`record_step`, `close`) | Slightly more initial code than a bare dict |

> **Rule of Thumb:** If a value should be *shared* across all instances (like `total_sessions_created`), update it on the **class name**. If a value belongs to *one* session (like `steps_used`), store it on **`self`**.

---

## Part 2: Agentic AI Connection

In production, one agent service handles **hundreds of user sessions at the same time**. If step counters or token budgets lived in module-level globals (remember Lesson 29), session A would accidentally burn session B's budget.

Using an `AgentSession` class gives every conversation:
1. **Isolated state:** `triage.steps_used` and `billing.steps_used` can never leak across tickets.
2. **Enforced lifecycle:** Calling `billing.close()` stops further steps on `billing` while `triage` keeps running normally.
3. **Fleet-level telemetry:** `AgentSession.total_sessions_created` counts total sessions spun up in the current process.

```text
triage-bot (active) | steps: 2/5 | tokens: 215
billing-bot (closed) | steps: 1/3 | tokens: 80
Total sessions created: 2
```

When a session hits `max_steps`, `record_step()` refuses the call and returns `False` instead of silently blowing past your API spend cap.

---

## Part 3: Line-by-Line Walkthrough of `example_42.py`

1. **Lines 5–9 (`class AgentSession`):** Defines two class attributes: `default_max_steps = 5` (default cap) and `total_sessions_created = 0` (shared counter).
2. **Lines 11–21 (`__init__`):** Stores `agent_name`, falls back to `AgentSession.default_max_steps` when `max_steps is None`, zeroes `steps_used`/`tokens_used`, sets `active = True`, and increments `AgentSession.total_sessions_created`.
3. **Lines 23–24 (`remaining_steps`):** Returns `self.max_steps - self.steps_used` so callers never repeat the subtraction formula.
4. **Lines 26–35 (`record_step`):** Guards against closed sessions and exhausted step budgets, printing a clear message and returning `False` when blocked. Otherwise adds `1` step and `tokens`, returning `True`.
5. **Lines 37–38 (`close`):** Flips `self.active` to `False`.
6. **Lines 40–46 (`summary`):** Formats a single readable status line using an f-string.
7. **Lines 49–72 (`main`):** Creates `triage` (default 5 steps) and `billing` (custom 3 steps), records steps, closes `billing`, confirms the post-close step is ignored, prints summaries and `total_sessions_created`, and proves `triage.default_max_steps = 99` only shadows the attribute on `triage`.

### Exact Output of `example_42.py`

```text
=== Lesson 42: Agent Sessions & Budget Counters ===
[billing-bot] Ignored step: session is closed.
triage-bot (active) | steps: 2/5 | tokens: 215
billing-bot (closed) | steps: 1/3 | tokens: 80
Triage remaining steps: 3
Billing remaining steps: 2
Total sessions created: 2
Class default_max_steps: 5
Triage default_max_steps: 99
Billing default_max_steps: 5
```

---

## Part 4: Common Errors & Fixes (Verbatim Python 3.12 Output)

### 1. Forgetting `self` in a Method Definition -> `TypeError`
```text
Traceback (most recent call last):
  File "<string>", line 5, in <module>
TypeError: Bot.greet() takes 0 positional arguments but 1 was given
```
**Fix:** Add `self` as the first parameter: `def greet(self):`. Python automatically passes the instance when calling `Bot().greet()`.

### 2. Typo in `__init__` (e.g. `__int__`) -> `TypeError`
```text
Traceback (most recent call last):
  File "<string>", line 5, in <module>
TypeError: Bot() takes no arguments
```
**Fix:** Double-check spelling and double underscores on both sides: `def __init__(self, name):`.

### 3. Reading an Attribute Before Assigning It -> `AttributeError`
```text
Traceback (most recent call last):
  File "<string>", line 6, in <module>
AttributeError: 'Bot' object has no attribute 'steps'
```
**Fix:** Initialize every instance attribute (even zeroes like `self.steps = 0`) inside `__init__`.

### 4. Forgetting Parentheses on a Method Call (Silent Bug!)
```text
<bound method Bot.summary of <__main__.Bot object at 0x7fa790541dc0>>
```
**Fix:** Add `()` to *call* the method (`print(b.summary())`), not print the method object itself.

---

## Part 5: Quick Check Quiz

1. When you call `triage.record_step(120)`, what value does Python pass as `self`?
2. Why did `AgentSession.__init__` write `AgentSession.total_sessions_created += 1` instead of `self.total_sessions_created += 1`?
3. If `triage.default_max_steps = 99`, what is `billing.default_max_steps`?
4. What is the difference between `self.steps_used` and `steps_used` inside a method?
5. Why does `record_step()` return `False` instead of silently doing nothing when `self.active` is `False`?

<details>
<summary><b>Click to reveal answers</b></summary>

1. The `triage` instance itself.
2. Using `self.total_sessions_created += 1` would create an instance attribute on each object stuck at `1` instead of incrementing the shared class counter.
3. Still `5` — assigning on `triage` only shadows the class attribute on `triage`, leaving `AgentSession` and `billing` untouched.
4. `self.steps_used` lives on the object and persists across method calls; plain `steps_used` is a local variable that disappears when the method returns.
5. Returning a boolean gives callers explicit feedback so they can stop looping, log a warning, or escalate instead of assuming the step succeeded.

</details>

### Mini Extension Challenge
Add a `reset(self)` method to `AgentSession` in a scratch copy that resets `steps_used = 0`, `tokens_used = 0`, and `active = True` without changing `agent_name`, `max_steps`, or `total_sessions_created`.

---

## Run Commands

```bash
python3 module_09_classes_and_agent_state/lessons/lesson_42_classes_objects_and_init/example_42.py
python3 module_09_classes_and_agent_state/lessons/lesson_42_classes_objects_and_init/exercise_42.py
python3 module_09_classes_and_agent_state/lessons/lesson_42_classes_objects_and_init/solution_42.py
```
