# Lesson 29: Scope & Pure Functions

**Lesson Goal:** Understand local vs global scope, why mutating `global` state causes brittle bugs, and how to write pure, explicit-state functions that make agent tools predictable, replayable, and easy to test.  
**Estimated Time:** 25 minutes  
**Prerequisites:** Lessons 27–28 (`def`, tuple returns, `history=None`), Module 05 (lists, copying vs aliasing)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| **Local scope** | Variables created inside a function; invisible outside it. | Scratch paper inside a single kitchen room. | `label = f"Step {n}"` |
| **Global scope** | Variables defined at the top level of a `.py` file. | A scoreboard hanging in the lobby. | `DEFAULT_MAX_STEPS = 4` |
| `global` | Keyword allowing a function to reassign a global variable (avoid!). | Reaching out to overwrite the lobby scoreboard secretly. | `global counter` *(avoid!)* |
| **Side effect** | Anything a function changes outside its return value (globals, input lists, printing). | Rearranging a borrower's kitchen while delivering pizza. | `memory.append(entry)` |
| **Pure function** | Depends **only** on its inputs, returns a value, and causes **zero** side effects. | A pocket calculator: `2 + 2` is always `4`. | `return memory + [entry]` |
| **Replayable** *(AI)* | Re-running a step with the same saved inputs produces the exact same output. | Re-watching a deterministic game replay. | `run_a == run_b  # True` |

---

## Part 1: Core Python — Step by Step

### 1.1 Local variables live only inside the function
Variables assigned inside `def` disappear as soon as the function returns. Two functions can even reuse the same local variable name (`result`, `cleaned`) without colliding:
```python
def format_step(n):
    label = f"Step {n}"
    return label

print(format_step(2))
```
Output:
```text
Step 2
```

### 1.2 Global constants (read-only) vs `global` mutation (avoid!)
Reading an `UPPER_CASE` constant like `DEFAULT_MAX_STEPS = 4` is fine. What breaks programs is **mutating** a global variable inside a function:
```python
steps = 0

def bad_bump():
    global steps
    steps += 1
    return steps

def good_bump(current_step):
    return current_step + 1

print("bad :", bad_bump(), bad_bump())
print("good:", good_bump(0), good_bump(0))
```
Output:
```text
bad : 1 2
good: 1 1
```
Notice `good_bump(0)` always returns `1` — no hidden state, no surprises!

### 1.3 Passing state explicitly & returning new lists
Even without the `global` keyword, calling `memory.append(entry)` mutates the caller's list in place (a hidden side effect). Prefer returning a **new** list with `memory + [entry]`:
```python
def add_pure(memory, entry):
    return memory + [entry]

base = ["sys: hi"]
updated = add_pure(base, "user: 503")
print("base   :", base)
print("updated:", updated)
```
Output:
```text
base   : ['sys: hi']
updated: ['sys: hi', 'user: 503']
```

---

## Part 2: Agentic AI Connection

When an AI agent makes a mistake on step 3 of a 5-step run, engineers need to **replay** step 3 to debug it:
- With **global mutation**, calling the function a second time produces a *different* number or modifies shared state across tickets.
- With **pure explicit-state functions**, you pass `(current_step, max_steps)` or `(memory, entry)` in, and receive the exact next state out. That makes every tool:
  1. **Predictable:** No invisible dependencies.
  2. **Replayable:** Same inputs always yield the exact same output.
  3. **Testable:** You can test a function in isolation with one line (Module 08!).

---

## Part 3: Line-by-Line Walkthrough of `example_29.py`

1. **`DEFAULT_MAX_STEPS = 4`:** Safe read-only global constant using `UPPER_CASE`.
2. **`global_step_counter = 0` + `unsafe_next_step()`:** Demonstrates the anti-pattern: calling `unsafe_next_step()` twice with *identical arguments* (none!) returns `1`, then `2` — and silently changes global state.
3. **`pure_next_step(current_step, max_steps)`:** Uses local variables (`next_count`, `label`) and returns a 3-tuple `(next_count, label, status)`. Calling it twice with `(1, 4)` returns the exact same tuple (`run_a == run_b` is `True`).
4. **`pure_append_memory(memory_list, entry)`:** Uses `memory_list + [entry]` instead of `.append()`. Printing both lists confirms `original_memory` was never modified!

### Comparison Trace

| Function | Call 1 | Call 2 (same args) | Mutates External State? |
| :--- | :--- | :--- | :---: |
| `unsafe_next_step()` | `1` | `2` *(changed!)* | **Yes** (`global_step_counter`) |
| `pure_next_step(1, 4)` | `(2, 'Step 2/4', 'continue')` | `(2, 'Step 2/4', 'continue')` | **No** |
| `pure_append_memory(orig, ...)` | new 2-item list | new 2-item list | **No** (`orig` stays length 1) |

### Exact Output of `example_29.py`

```text
=== Unsafe Global Mutation (Hard to Replay) ===
Call 1: 1
Call 2: 2
Global counter is now: 2

=== Pure Explicit-State Function (Replayable) ===
Replay A: (2, 'Step 2/4', 'continue')
Replay B: (2, 'Step 2/4', 'continue')
Identical? True

=== Pure Memory Update (No Hidden List Mutation) ===
Original: ['sys: You are a support agent.']
Updated : ['sys: You are a support agent.', 'user: Checkout returns 503']
```

---

## Part 4: Common Errors & Fixes

### 1. Modifying a global variable without `global` (and why explicit params are better!)
```python
count = 0
def bump():
    count += 1
bump()
```
Error (Python 3.12):
```text
UnboundLocalError: cannot access local variable 'count' where it is not associated with a value
```
**Fix:** Don't add `global count`! Instead pass `count` in and return it: `def bump(count): return count + 1`.

### 2. Reading a local variable outside its function
```python
def f():
    secret = 42
f()
print(secret)
```
Error (Python 3.12):
```text
NameError: name 'secret' is not defined
```
**Fix:** `return secret` from `f()` and save it: `val = f()`.

### 3. Trying to mutate a tuple passed into a pure function
```python
def f(t): t[0] = 'x'
f(('a',))
```
Error (Python 3.12):
```text
TypeError: 'tuple' object does not support item assignment
```
**Fix:** Tuples are immutable — return a new tuple `('x',) + t[1:]` instead.

---

## Part 5: Quick Check Quiz

1. Why is `DEFAULT_MAX_STEPS = 4` safe in global scope while `global_step_counter = 0` is risky?
2. What two rules define a **pure** function?
3. Why does `memory_list.append(entry)` count as a side effect inside a function?
4. How do you fix `UnboundLocalError` cleanly without using the `global` keyword?
5. Why do pure functions make AI agent debugging dramatically easier?

<details>
<summary><b>Click to reveal answers</b></summary>

1. `DEFAULT_MAX_STEPS` is a constant that functions only *read*, whereas `global_step_counter` is *mutated* across calls, creating hidden order-dependent behavior.
2. (1) Same inputs always produce the same return value; (2) zero side effects (no global or caller mutation).
3. It modifies the caller's original list object in place instead of returning a new list.
4. Pass the value as a parameter and return the updated value (`def bump(count): return count + 1`).
5. You can replay any single step deterministically using its saved input snapshot and compare outputs immediately.

</details>

### Mini Extension Challenge
Rewrite `unsafe_next_step()` as a pure function `step_pair(counter, times)` that simulates advancing `times` steps and returns `(new_counter, trace_list)` without touching any global variable.

---

## Run Commands

```bash
python3 module_06_functions_and_tools/lessons/lesson_29_scope_and_pure_functions/example_29.py
python3 module_06_functions_and_tools/lessons/lesson_29_scope_and_pure_functions/exercise_29.py
python3 module_06_functions_and_tools/lessons/lesson_29_scope_and_pure_functions/solution_29.py
```
