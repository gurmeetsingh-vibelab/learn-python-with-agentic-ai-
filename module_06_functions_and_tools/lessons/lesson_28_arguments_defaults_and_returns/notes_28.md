# Lesson 28: Arguments, Defaults & Tuple Returns

**Lesson Goal:** Write flexible, safe agent tool functions using positional vs keyword arguments, default values, tuple returns with unpacking, avoiding the mutable default list trap (`items=[]` vs `items=None`), and `*args` / `**kwargs`.  
**Estimated Time:** 30 minutes  
**Prerequisites:** Lesson 27 (`def`, docstrings, `return`), Module 05 (lists, tuples & unpacking, dicts)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| **Positional argument** | Matched by its order in the call. | Guests seated strictly in order of arrival. | `build_tool_call("ping", "api")` |
| **Keyword argument** | Matched by explicit `name=value` in the call. | Assigned seating with name cards. | `timeout_sec=30, dry_run=False` |
| **Default parameter** | Fallback value used when the caller omits that argument. | Selecting "standard shipping" unless changed. | `def call(target, timeout_sec=10):` |
| **Tuple return** | Returning multiple values grouped as `(a, b)` to unpack cleanly. | Handing back a tray with both ticket and receipt. | `action, target = decide(ticket)` |
| **Mutable default trap** | Using `items=[]` as a default, causing calls to share the **same** list! | Every customer writing on the same reused notepad. | `def f(items=None):` *(fix!)* |
| `*args` | Collects any extra positional arguments into a tuple. | A basket catching extra unlabeled items. | `def log(*checks):` |
| `**kwargs` | Collects any extra keyword arguments into a dictionary. | A folder holding extra `key=value` sticky notes. | `def log(**options):` |

---

## Part 1: Core Python — Step by Step

### 1.1 Positional, keyword, and default arguments
Put required parameters first and optional parameters (with defaults) after them:
```python
def make_request(target, timeout_sec=10, dry_run=True):
    return (target, timeout_sec, dry_run)

print(make_request("checkout"))
print(make_request("payments", dry_run=False, timeout_sec=30))
```
Output:
```text
('checkout', 10, True)
('payments', 30, False)
```
Keyword arguments make calls self-documenting — you never have to guess what `False` means!

### 1.2 Returning tuples and unpacking them
When a function needs to return two linked pieces of information, return a tuple and unpack it on the caller side:
```python
def split_action(ticket):
    if "503" in ticket:
        return ("check_health", "checkout")
    return ("reply_general", "user")

action, target = split_action("HTTP 503 error")
print(f"action={action}, target={target}")
```
Output:
```text
action=check_health, target=checkout
```

### 1.3 The mutable default trap (`items=[]` vs `items=None`)
Python evaluates default values **once** when `def` runs — **not** each time the function is called. If you write `history=[]`, every call without `history` mutates that exact same list:
```python
def buggy(note, history=[]):
    history.append(note)
    return history

def safe(note, history=None):
    if history is None:
        history = []
    history.append(note)
    return history

print("buggy:", buggy("A"), "|", buggy("B"))
print("safe :", safe("A"), "|", safe("B"))
```
Output:
```text
buggy: ['A'] | ['A', 'B']
safe : ['A'] | ['B']
```
Rule: **Never** use `[]` or `{}` as a default parameter value. Always default to `None` and create a fresh list/dict inside the function!

### 1.4 Flexible signatures with `*args` and `**kwargs`
```python
def pack_checks(*checks, agent="Bot", **options):
    return {"agent": agent, "checks": checks, "options": options}

print(pack_checks("health", "billing", retries=2, region="in-west"))
```
Output:
```text
{'agent': 'Bot', 'checks': ('health', 'billing'), 'options': {'retries': 2, 'region': 'in-west'}}
```

---

## Part 2: Agentic AI Connection

Real agent tools rely heavily on all four features from this lesson:
- **Sensible defaults + safety flags:** `dry_run=True` ensures an agent previews destructive actions unless explicitly overridden with `dry_run=False`.
- **`(action, target)` tuple returns:** Routers and planners cleanly separate *what tool to run* from *what argument to pass*.
- **`history=None`:** Prevents one user's support ticket notes from leaking into a completely different user's session! (A notorious multi-tenant agent bug.)
- **`*args` / `**kwargs`:** Lets trace loggers and wrappers accept arbitrary metadata (`step=2, region="in-west"`) without rewriting the signature.

---

## Part 3: Line-by-Line Walkthrough of `example_28.py`

1. **`build_tool_call(tool_name, target, timeout_sec=10, dry_run=True)`:** Two required args plus two safe defaults. First call omits defaults; second call overrides both by keyword in reverse order.
2. **`decide_next_action(ticket_text)`:** Inspects lowercased ticket text and returns a 2-tuple `(action, target)`, immediately unpacked into `action, target = decide_next_action(...)`.
3. **`unsafe_add_note(note, history=[])` vs `safe_add_note(note, history=None)`:** Calls both twice without passing `history` so you can see `"first ticket"` leak into `unsafe call 2` while `safe call 2` stays isolated!
4. **`summarize_checks(*checks, agent_name="SupportBot", **options)`:** Gathers `"health"`, `"billing"`, `"latency"` into a tuple `checks`, keeps default `agent_name`, and packs `region` and `retries` into `options`.

### Trace Table: `unsafe_add_note` vs `safe_add_note`

| Call | Function | `history` list identity | Returned Value |
| :--- | :--- | :--- | :--- |
| Call 1 | `unsafe_add_note("first ticket")` | Shared default list `#1` | `['first ticket']` |
| Call 2 | `unsafe_add_note("second ticket")` | **Same** shared list `#1`! | `['first ticket', 'second ticket']` |
| Call 1 | `safe_add_note("first ticket")` | Fresh list `#2` | `['first ticket']` |
| Call 2 | `safe_add_note("second ticket")` | Fresh list `#3` | `['second ticket']` |

### Exact Output of `example_28.py`

```text
=== Positional, Keyword & Default Arguments ===
{'tool': 'check_health', 'target': 'checkout', 'timeout_sec': 10, 'dry_run': True}
{'tool': 'restart_worker', 'target': 'payments', 'timeout_sec': 30, 'dry_run': False}

=== Returning & Unpacking (action, target) ===
Chosen action='check_health', target='checkout'

=== Mutable Default Trap ===
unsafe call 1: ['first ticket']
unsafe call 2: ['first ticket', 'second ticket']
safe call 1  : ['first ticket']
safe call 2  : ['second ticket']

=== *args and **kwargs ===
{'agent': 'SupportBot', 'checks': ('health', 'billing', 'latency'), 'options': {'region': 'in-west', 'retries': 2}}
```

---

## Part 4: Common Errors & Fixes

### 1. Positional argument after keyword argument
```python
def f(a, b=1): return a + b
f(a=2, 3)
```
Error (Python 3.12):
```text
SyntaxError: positional argument follows keyword argument (<L28_pos_after_kw>, line 2)
```
**Fix:** Put all positional arguments *before* keyword arguments: `f(2, b=3)`.

### 2. Unpacking mismatch on returned tuple
```python
a, b = ('check_health', 'checkout', 'extra')
```
Error (Python 3.12):
```text
ValueError: too many values to unpack (expected 2)
```
**Fix:** Match variable count to tuple length (`a, b, c = ...`).

### 3. Passing an unexpected keyword argument
```python
def f(a, b=1): return a + b
f(1, c=3)
```
Error (Python 3.12):
```text
TypeError: f() got an unexpected keyword argument 'c'
```
**Fix:** Check spelling of the parameter name (`b=3`), or add `**kwargs` if arbitrary keys are intended.

### 4. Non-default parameter after default parameter
```python
def f(a=1, b): return a + b
```
Error (Python 3.12):
```text
SyntaxError: parameter without a default follows parameter with a default (<L28_non_default_after_default>, line 1)
```
**Fix:** Move required parameters to the left: `def f(b, a=1):`.

---

## Part 5: Quick Check Quiz

1. Why is `def add(note, history=[]):` dangerous in a multi-user agent?
2. What type does `*args` produce inside a function? What about `**kwargs`?
3. Can you call `build_tool_call("ping", "api", dry_run=False, timeout_sec=5)` with the keyword args in reverse order?
4. When unpacking `action, target = route_decision(ticket)`, what happens if `route_decision` returns a 3-tuple?
5. Why should `dry_run=True` be a default on destructive agent tools?

<details>
<summary><b>Click to reveal answers</b></summary>

1. Because the default list is created once and reused across every call, leaking one session's notes into another session!
2. `*args` produces a `tuple`; `**kwargs` produces a `dict`.
3. Yes — keyword arguments are matched by name, so order does not matter after positional args.
4. Python raises `ValueError: too many values to unpack (expected 2)`.
5. So forgetting the flag fails safe (preview only) instead of accidentally modifying production state.

</details>

### Mini Extension Challenge
Add a third keyword option `priority="normal"` to `build_tool_call()` in `example_28.py` and call it once with the default and once with `priority="high"`.

---

## Run Commands

```bash
python3 module_06_functions_and_tools/lessons/lesson_28_arguments_defaults_and_returns/example_28.py
python3 module_06_functions_and_tools/lessons/lesson_28_arguments_defaults_and_returns/exercise_28.py
python3 module_06_functions_and_tools/lessons/lesson_28_arguments_defaults_and_returns/solution_28.py
```
