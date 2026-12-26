# Lesson 49: Closures, Decorators (`@tool`) & Event Generators

**Lesson Goal:** Build your own parameterized `@tool(name=..., desc=...)` registration decorator using closures and `functools.wraps`, and stream agent events lazily with `yield` and `next()`.  
**Estimated Time:** 30 minutes  
**Prerequisites:** Modules 01–09 & Lessons 46–48 (first-class functions, `*args`/`**kwargs`, dicts, type hints)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| **Closure** | Inner function that remembers variables from its enclosing function. | A backpack stuffed with snacks from home before a hike. | `def make(p): return lambda s: p + s` |
| `nonlocal` | Lets an inner function *reassign* a variable in the enclosing scope. | Telling a hiker "update the shared trail tally, don't start a new sheet." | `nonlocal count; count += 1` |
| **Decorator** | Function taking a function and returning a wrapped version of it. | Gift-wrapping a box so it gains a label without changing what's inside. | `@log_call` above `def add(a, b):` |
| `functools.wraps` | Copies `__name__`, `__doc__`, and hints from the original function onto `wrapper`. | Re-attaching the original product barcode on the outer gift wrap. | `@wraps(fn)` |
| **Parameterized decorator** | A 3-level factory (`@tool(name=..., desc=...)`) that accepts config arguments. | Ordering a custom-stamped gift wrap before wrapping the box. | `@tool(name="calc", desc="Add ints")` |
| **Generator** | Function using `yield` to pause and produce one item at a time. | A coffee dispenser pouring one cup per button press instead of 100 at once. | `yield {"step": 1, "type": "start"}` |
| `next(gen)` | Pulls the single next yielded item from a generator (or raises `StopIteration`). | Pressing the dispenser button once to get the next cup. | `first = next(events)` |
| **Lazy evaluation** | Computing the next value only when the caller asks for it. | Cooking pancakes to order instead of pre-making a cold stack. | `events = run_agent_events(plan)` |

---

## Part 1: Core Python — Step by Step

### 1.1 Closures Remember Enclosing Variables
```python
def make_multiplier(factor: int):
    def multiply(value: int) -> int:
        return value * factor  # `factor` is captured from the outer scope!
    return multiply

double = make_multiplier(2)
triple = make_multiplier(3)
print(double(7), triple(7))
```
Exact output:
```text
14 21
```
Each returned function carries its own remembered `factor` — even after `make_multiplier` has already finished running.

### 1.2 Writing a Decorator with `@wraps`
Without `@wraps(fn)`, your decorated function loses its `__name__` (becoming `"wrapper"`) and its docstring (`None`), which breaks agent tool introspection and debugging!

```python
from functools import wraps

def trace(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        print(f"calling {fn.__name__}")
        return fn(*args, **kwargs)
    return wrapper

@trace
def ping() -> str:
    """Health check tool."""
    return "pong"

print(ping(), ping.__name__, ping.__doc__)
```
Exact output:
```text
calling ping
pong ping Health check tool.
```

### 1.3 Parameterized Decorators (`@tool(name=..., desc=...)`)
A decorator with arguments has **three nested functions**:
1. Outer factory: `tool(name, desc)` — captures configuration in a closure.
2. Actual decorator: `decorator(fn)` — receives the decorated function and registers it.
3. Wrapper: `wrapper(*args, **kwargs)` — runs whenever the tool is called.

### 1.4 Generators with `yield` and `next()`
```python
def countdown(n: int):
    while n > 0:
        yield n
        n -= 1

g = countdown(3)
print(next(g))
print(list(g))
```
Exact output:
```text
3
[2, 1]
```
Calling `countdown(3)` does **not** run the body yet — it returns a generator object that advances only when `next()` or a `for` loop pulls the next event.

---

## Part 2: Agentic AI Connection

Modern agent frameworks (LangChain, CrewAI, FastMCP, OpenAI Agents SDK) rely on these **exact** two patterns:

1. **`@tool(...)` registration decorator:** Instead of manually maintaining a fragile `TOOLS = {"add": add_fn, ...}` dict in another file, you annotate the function directly with `@tool(name="add_numbers", desc="Add two integers.")`. The decorator captures metadata via closures and registers it automatically.
2. **Lazy step-event generators (`yield`):** Long agent runs take seconds or minutes. If an agent waits to return a giant `list[Event]` at the end, the user stares at a blank screen. Using `yield` lets a CLI, web UI, or logger receive `start` → `tool_call` → `tool_result` → `finish` events **the instant each step happens** — and lets callers stop early without wasting API calls!

---

## Part 3: Line-by-Line Walkthrough of `example_49.py`

1. **`make_step_counter(start=1)`:** Closure using `nonlocal count` so each call returns `1, 2, 3, ...`.
2. **`log_call(fn)`:** Simple decorator using `@wraps(fn)` to trace inputs and return values.
3. **`tool(name, desc)`:** Parameterized decorator registering `wrapper` plus `name` and `desc` inside `TOOL_REGISTRY`.
4. **Stacked decorators on `add_numbers`:** `@log_call` runs *first* (closest to `def`), then `@tool(...)` registers the traced wrapper — order matters!
5. **`word_count`:** Registered with `@tool` directly without `@log_call`.
6. **`run_agent_events(plan)`:** Generator yielding `start`, each `tool_result` (or `error`), and `finish` one event at a time.
7. **`main()`:** Pulls the very first event via `next(events)` and then streams the rest with `for event in events:`.

### Exact Output of `example_49.py`

```text
=== Lesson 49: Closures, Decorators & Generators ===
Registered tools: ['add_numbers', 'word_count']
Preserved __name__: add_numbers
Preserved __doc__: Return the sum of a and b.
First event via next(): {'step': 1, 'type': 'start', 'total_planned': 2}
Remaining events via for-loop:
  [TRACE] calling add_numbers(args=(), kwargs={'a': 12, 'b': 30})
  [TRACE] add_numbers -> 42
  {'step': 2, 'type': 'tool_result', 'tool': 'add_numbers', 'output': 42}
  {'step': 3, 'type': 'tool_result', 'tool': 'word_count', 'output': 5}
  {'step': 4, 'type': 'finish', 'status': 'ok'}
```

Notice how `[TRACE] calling add_numbers` did **not** print until the `for` loop pulled step 2 — proving the generator is genuinely lazy!

---

## Part 4: Common Errors & Fixes (Verbatim Python 3.12 Output)

### 1. Modifying an outer closure variable without `nonlocal` -> `UnboundLocalError`
```text
Traceback (most recent call last):
  File "<string>", line 6, in <module>
  File "<string>", line 5, in outer
  File "<string>", line 4, in inner
UnboundLocalError: cannot access local variable 'count' where it is not associated with a value
```
**Fix:** Add `nonlocal count` inside the inner function before `count += 1`.

### 2. Forgetting `*args, **kwargs` in a decorator wrapper -> `TypeError`
```text
Traceback (most recent call last):
  File "<string>", line 6, in <module>
TypeError: dec.<locals>.wrapper() takes 0 positional arguments but 1 was given
```
**Fix:** Always define `def wrapper(*args, **kwargs): return fn(*args, **kwargs)`.

### 3. Calling `next()` on an exhausted generator -> `StopIteration`
```text
Traceback (most recent call last):
  File "<string>", line 5, in <module>
StopIteration
```
**Fix:** Iterate with a `for` loop (which stops cleanly on `StopIteration`) or pass a default: `next(g, None)`.

### 4. Forgetting parentheses on a parameterized decorator (`@tool` vs `@tool("name")`) -> `TypeError`
```text
Traceback (most recent call last):
  File "<string>", line 9, in <module>
TypeError: tool.<locals>.dec() missing 1 required positional argument: 'fn'
```
**Fix:** Always call a parameterized decorator with parentheses: `@tool(name="...", desc="...")`.

---

## Part 5: Quick Check Quiz

1. What keyword allows a closure to *reassign* a variable from its enclosing function?
2. What two attributes disappear if you forget `@wraps(fn)` in a decorator?
3. When stacking `@tool(...)` above `@log_call`, which decorator runs first on the function?
4. When you call `events = run_agent_events(plan)`, does the first tool run immediately?
5. How do you safely call `next(gen)` without crashing on `StopIteration`?

<details>
<summary><b>Click to reveal answers</b></summary>

1. `nonlocal`.
2. `__name__` and `__doc__` (plus `__annotations__` / `__wrapped__` metadata).
3. `@log_call` (bottom-up — closest to `def`), and then `@tool(...)` registers the wrapped result.
4. No — calling a generator function only returns the generator object; execution pauses until `next(events)` or iteration begins.
5. Pass a default sentinel value: `next(gen, None)`, or iterate with a `for` loop.

</details>

### Mini Extension Challenge
Add a `@retry_tool(max_attempts=2)` decorator to `example_49.py` that retries transient `ValueError` failures and stack it with `@tool(...)`.

---

## Run Commands

```bash
python3 module_10_typing_and_contracts/lessons/lesson_49_closures_decorators_and_generators/example_49.py
python3 module_10_typing_and_contracts/lessons/lesson_49_closures_decorators_and_generators/exercise_49.py
python3 module_10_typing_and_contracts/lessons/lesson_49_closures_decorators_and_generators/solution_49.py
```
