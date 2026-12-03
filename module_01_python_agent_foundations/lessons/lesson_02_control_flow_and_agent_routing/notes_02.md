# Lesson 02: Control Flow & Deterministic Agent Routing

---

## Part 1: Core Python — Conditionals, Boolean Logic & Loops

### 1.1 Indentation & Code Blocks
Python groups statements using **indentation** (4 spaces per level), not `{ }` curly braces:
```python
latency_ms = 920
if latency_ms > 500:
    print("High latency detected!")   # Runs only if latency_ms > 500
    status = "degraded"
print("Check finished.")              # Always runs (not indented)
```
Mixing tabs and spaces causes `IndentationError`—always configure your editor to insert 4 spaces.

### 1.2 Conditionals: `if`, `elif`, `else`
Python checks conditions top-to-bottom and executes **only the first matching branch**:
```python
score = 82

if score >= 90:
    tier = "gold"
elif score >= 75:
    tier = "silver"   # Matches here; skips `else`!
elif score >= 50:
    tier = "bronze"
else:
    tier = "needs_review"
```
**Order matters!** If you put `if score >= 50:` first, then `score = 95` would match `"bronze"` and never reach `"gold"`. Always write the **strictest / highest-priority check first**.

### 1.3 Comparisons, Membership (`in`) & Logical Operators
- **Comparisons:** `==` (equal), `!=` (not equal), `<`, `<=`, `>`, `>=`
- **Membership:** `"503" in "HTTP 503 outage"` -> `True` (case-sensitive! Normalize with `.lower()` first).
- **Boolean Operators:**
  - `A and B`: True only when **both** A and B are True.
  - `A or B`: True when **at least one** of A or B is True.
  - `not A`: Flips `True` -> `False` and `False` -> `True`.

**Truthiness in Python:**
Python treats empty values (`""`, `[]`, `{}`, `0`, `None`) as **falsy** and non-empty values as **truthy**:
```python
query = "   "
if not query.strip():
    print("Empty user query!")
```

### 1.4 `for` Loops vs. `while` Loops
Use **`for`** when iterating over a known sequence or range:
```python
tools = ["read_logs", "check_db", "notify"]
for step, tool in enumerate(tools, start=1):
    print(f"Step {step}: {tool}")
```
*(Notice `enumerate(items, start=1)` gives both the counter AND the item cleanly without manual `i = i + 1`!)*

Use **`while`** when repeating until a condition changes:
```python
retries = 0
max_retries = 3
while retries < max_retries:
    retries += 1
    print(f"Attempt {retries}")
```

### 1.5 Loop Controls: `break` and `continue`
- **`break`**: Exits the loop immediately (e.g., goal solved—stop early!).
- **`continue`**: Skips the rest of the *current* iteration and jumps straight to the next iteration (e.g., skip empty lines).

```python
for line in ["", "INFO ok", "ERROR crash", "INFO end"]:
    if not line:
        continue          # Skip blank line
    if "ERROR" in line:
        print("Found failure:", line)
        break             # Stop scanning once first error is found
```

---

## Part 2: Why This Matters in Agentic AI

A common misconception is that an AI agent uses an LLM for *every* decision. In real production engineering, **deterministic Python control flow** wraps around LLM reasoning for speed, cost, and safety:

1. **Fast Intent Routing (`if`/`elif`/`else`):** Route obvious keywords (`"503"`, `"outage"`) directly to specialized pipelines without wasting an LLM call.
2. **Safety & Confidence Gates (`and` / `not`):**
   - Never let an agent auto-execute a destructive action (`delete_user`, `refund_payment`) unless `user_approved is True`.
   - If model confidence `< 0.75`, route to human review or ask a clarifying question instead of guessing.
3. **Bounded Agent Loops (`while step < max_steps`):**
   - Agents operate iteratively until `resolved == True` **OR** `step == max_steps`. Without `max_steps` + `break`, a confused agent can loop infinitely and drain API credits.

---

## Part 3: Walkthrough of `example_02.py`

In [example_02.py](example_02.py):
1. **Part A (`Simple Control Flow Basics`):**
   - Classifies `battery_percent = 18` into `"good"`, `"low"`, or `"critical"` using `if`/`elif`/`else`.
   - Loops `range(1, 6)` (which produces `1, 2, 3, 4, 5`—stopping before `6`) and uses `break` when `num == 3`.
2. **Part B (`Agentic Router & Loop Guard`):**
   - Converts `ticket` to lowercase (`ticket.lower()`) so case differences never break keyword matching.
   - Assigns `route` and `confidence` via `if`/`elif`/`else`.
   - Checks `if confidence < 0.75:` as an early-exit safety gate (`return` exits `main()` immediately).
   - Runs `while step < max_steps:`: Step 1 logs an observation and hits `continue`; Step 2 marks `resolved = True` and exits early via `break`.

---

## Part 4: Guide for `exercise_02.py`

In [exercise_02.py](exercise_02.py), implement two functions:

1. **`decide_action(confidence, is_destructive, user_approved)`**
   - Watch branch priority! Check `if is_destructive and not user_approved:` **first** (`return "await_approval"`), even if `confidence` is `0.99`.
   - Next check `elif confidence >= 0.85:` -> `"execute"`, `elif confidence >= 0.50:` -> `"ask_clarification"`, `else:` -> `"escalate"`.

2. **`count_steps_until_done(step_outcomes, max_steps)`**
   - Suppose `step_outcomes = ["continue", "done", "continue"]` and `max_steps = 5`.
   - Step 1 sees `"continue"` (`steps=1`), Step 2 sees `"done"` (`steps=2`) -> `break`! Returns `2`.
   - If `step_outcomes = ["continue", "continue", "continue"]` and `max_steps = 2`, stop once `steps == max_steps` -> returns `2`.

Run both files:
```bash
python module_01_python_agent_foundations/lessons/lesson_02_control_flow_and_agent_routing/example_02.py
python module_01_python_agent_foundations/lessons/lesson_02_control_flow_and_agent_routing/exercise_02.py
```

---

## Common Pitfalls

1. **Using `=` instead of `==`:** `if step = 2:` is a `SyntaxError`; comparisons always use `==`.
2. **Infinite `while` loop:** Forgetting `step += 1` inside `while step < max_steps:` traps the program forever.
3. **Wrong `elif` ordering:** Placing `confidence >= 0.50` before `confidence >= 0.85` shadows the `0.85` branch completely.

### Quick Check Questions
1. What values does `range(1, 5)` generate in Python? *(Answer: `1, 2, 3, 4` — the stop value `5` is excluded.)*
2. Why does `decide_action(0.99, True, False)` check `is_destructive` before `confidence >= 0.85`? *(Answer: High confidence must never bypass human approval for destructive tools.)*
3. What is the difference between `break` and `continue`? *(Answer: `break` exits the loop completely; `continue` skips to the next iteration.)*
