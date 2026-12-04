# Lesson 02: Control Flow & Deterministic Agent Routing

---

## Glossary: Key Terms Used in This Lesson

| Term | Plain-English Meaning |
| :--- | :--- |
| **Control Flow** | Deciding *which* lines of code run (branching) and *how many times* they repeat (loops). |
| **Indentation** | The 4 spaces at the start of a line showing that it belongs inside an `if`, `elif`, `else`, `for`, or `while` block. |
| **Condition** | Any expression that evaluates to `True` or `False` (for example, `confidence >= 0.85`). |
| **Membership (`in`)** | Checking whether a substring or item appears inside another (`"503" in lower_ticket`). |
| **Truthiness** | Python treating empty values (`""`, `[]`, `0`, `None`, `False`) as falsy and non-empty values as truthy. |
| **Augmented Assignment (`+=`)** | Shorthand to update a variable: `step += 1` means `step = step + 1`. |
| **`range(start, stop)`** | Built-in sequence generator producing integers from `start` up to (but **excluding**) `stop`. |
| **Early `return`** | Exiting a function immediately with `return` when a guard condition fails (skipping the rest of the function). |
| **`break` / `continue`** | `break` exits a loop immediately; `continue` skips the rest of the current turn and starts the next turn. |
| **Intent Router** | Logic that classifies a user's request (e.g., outage vs. billing vs. general) and sends it to the right handler. |
| **Confidence Score** | A float (`0.0` to `1.0`) measuring how sure a classifier or model is about its decision. |
| **Approval Gate** | A safety check requiring human permission (`user_approved=True`) before running a risky/destructive action. |
| **Loop Guard (`max_steps`)** | A hard upper limit on iterations so an agent cannot loop forever and burn API budget. |

---

## Part 1: Core Python — Every Concept & Syntax Used in Lesson 02

### 1.1 Colons (`:`) and 4-Space Indentation
In Python, **every control-flow header ends with a colon `:`**, and the lines belonging inside that block are **indented by 4 spaces**:
```python
battery_percent = 18
if battery_percent < 20:
    print("Low battery!")       # Inside the `if` block (4 spaces)
    status = "critical"         # Also inside the `if` block
print("Finished checking.")     # Back to 0 spaces -> runs ALWAYS
```
Forgetting `:` causes `SyntaxError`; mixing tabs and spaces or misaligning blocks causes `IndentationError`.

### 1.2 Conditional Branching (`if`, `elif`, `else`)
Python evaluates branches **from top to bottom** and runs **at most ONE** matching branch:
```python
score = 82

if score >= 90:
    tier = "gold"
elif score >= 75:       # Only checked if `score >= 90` was False!
    tier = "silver"     # Matches! Python skips `elif score >= 50` and `else`.
elif score >= 50:
    tier = "bronze"
else:                   # Fallback when NO `if` / `elif` matched
    tier = "needs_review"
```
**Why branch order is critical:** If you put `if score >= 50:` first, then `95` matches `"bronze"` and never reaches `"gold"`. Always check **safety rules and strictest thresholds first**.

### 1.3 Comparisons, `in` Membership & Case Normalization
- **Comparisons:** `==` (equals), `!=` (not equals), `>`, `>=`, `<`, `<=`.
- **Substring check (`in`):** `"outage" in "api outage"` is `True`, whereas `"outage" in "API OUTAGE"` is `False` (case-sensitive!).
  - Solution: normalize text once with `.lower()` (`lower_ticket = ticket.lower()`).

### 1.4 Boolean Operators (`and`, `or`, `not`) & Classic `or` Trap
- `A and B`: `True` only if **both** `A` and `B` are `True`.
- `A or B`: `True` if **at least one** of `A` or `B` is `True`.
- `not A`: Flips `True` -> `False` and `False` -> `True` (`not False` is `True`).

**Classic `or` Trap (Watch Out!):**
```python
# WRONG! Python reads `"outage"` as truthy by itself -> ALWAYS True!
if "outage" or "503" in lower_ticket:
    ...

# RIGHT! Repeat `in lower_ticket` for every keyword:
if "outage" in lower_ticket or "503" in lower_ticket or "down" in lower_ticket:
    ...
```

### 1.5 Checking Booleans Directly (`if resolved:`) & Early `return`
When `resolved` is already a `bool` (`True` or `False`), write `if resolved:` instead of `if resolved == True:`, and `if not user_approved:` instead of `if user_approved == False:`.

Inside a function like `main()`, **`return`** (with no value) exits that function immediately—skipping all remaining lines below it:
```python
if confidence < 0.75:
    print("Confidence too low -> escalating.")
    return   # Stops main() right here!
```

### 1.6 `for` Loops (`range` and Looping Over a `list`)
Use **`for`** when iterating over a fixed sequence:
1. **`range(start, stop)`:** Generates integers starting at `start` and stopping **before** `stop`:
   ```python
   for num in range(1, 6):   # Produces 1, 2, 3, 4, 5 (6 is NOT included!)
       print(num)
   ```
   *(If you give one number like `range(4)`, Python starts at `0`: `0, 1, 2, 3`.)*
2. **Iterating directly over a list** (used in `exercise_02.py`):
   ```python
   for outcome in ["continue", "done", "continue"]:
       print(outcome)
   ```
   Also note `print()` with empty parentheses prints a blank line!

### 1.7 `while` Loops, `+=`, `break`, and `continue`
Use **`while`** when you want to keep looping as long as a condition stays `True`:
```python
max_steps = 4
step = 0
while step < max_steps:
    step += 1          # Increments step BEFORE any `continue`!
    if step == 1:
        continue       # Jumps back to `while step < max_steps:` for step 2
    if step == 2:
        break          # Exits the `while` loop immediately!
```
**Crucial placement rule:** Always put `step += 1` **above** any `continue` statement inside a `while` loop! If `step += 1` were at the bottom after `continue`, `step` would stay `1` forever—creating an infinite loop!

---

## Part 2: Agentic AI Concepts Explained Simply

### 2.1 Why Agents Combine LLM Reasoning with Deterministic Python Control Flow
You don't want an LLM deciding *everything* on its own—LLM calls cost money, take 0.5–3 seconds, and can make unpredictable choices. Production Agentic AI wraps LLM reasoning inside **deterministic Python rules**:

1. **Deterministic Intent Router:**
   - Clear keywords like `"503"`, `"outage"`, or `"refund"` are routed instantly in microseconds without spending an LLM call.
2. **The 3-Tier Autonomy & Confidence Ladder:**
   - `confidence >= 0.85` -> **`"execute"`** (high certainty—agent acts automatically)
   - `0.50 <= confidence < 0.85` -> **`"ask_clarification"`** (medium certainty—ask the user)
   - `confidence < 0.50` -> **`"escalate"`** (low certainty—hand off to a human)
3. **Human Approval Gate for Destructive Actions:**
   - Even with `confidence = 0.99`, actions that delete data, restart servers, or move money (`is_destructive=True`) **must** return `"await_approval"` unless `user_approved=True`!
4. **Bounded Agent Loops (`max_steps`):**
   - Every agent loop checks `step < max_steps` and breaks early as soon as `resolved = True`, protecting both latency and API budget.

---

## Part 3: Line-by-Line Walkthrough of `example_02.py`

Open [example_02.py](example_02.py) and trace its output:

1. **Part A (`Simple Control Flow Basics`, Lines 13–28):**
   - `battery_percent = 18`: `18 >= 50` is `False`; `18 >= 20` is `False`; hits `else:` -> `battery_status = "critical"`.
   - `for num in range(1, 6)`: prints `1`, prints `2`, hits `num == 3` -> prints `"Found 3, breaking out of loop early!"` and exits the loop (`4` and `5` never run). `print()` adds a blank line.
2. **Part B (`Agentic Routing & Loop Guard`, Lines 34–75):**
   - `lower_ticket = ticket.lower()` turns `"Urgent: production API returning 503 outage..."` lowercase.
   - `"503" in lower_ticket` (and `"outage" in lower_ticket`) is `True` -> `route = "incident_response"`, `confidence = 0.94`.
   - Formats `confidence` to 2 decimals with `{confidence:.2f}` (`0.94`).
   - Confidence gate (`0.94 < 0.75` is `False`) lets execution proceed.
   - `while step < 4`:
     - Iteration 1: `step` becomes `1`, prints `[Step 1/4]...`, hits `if step == 1:` -> prints `"Health endpoint returned 503."` and `continue` jumps straight back to `while` (skipping `if step == 2:`).
     - Iteration 2: `step` becomes `2`, prints `[Step 2/4]...`, skips `step == 1`, hits `if step == 2:` -> sets `resolved = True` and `break` exits the loop!
   - `if resolved:` is `True` -> prints `"Result: Incident resolved in 2 steps."`.

---

## Part 4: Step-by-Step Guide for `exercise_02.py`

Open [exercise_02.py](exercise_02.py). Notice the type hints:
- `step_outcomes: list[str]` means a list of strings such as `["continue", "done", "continue"]`.
- `-> str` / `-> int` specify what type each function must `return`.

### Task 1: `decide_action(confidence: float, is_destructive: bool, user_approved: bool) -> str`
Check rules in **exact** priority order:
1. `if is_destructive and not user_approved: return "await_approval"`
2. `elif confidence >= 0.85: return "execute"`
3. `elif confidence >= 0.50: return "ask_clarification"`
4. `else: return "escalate"`

### Task 2: `count_steps_until_done(step_outcomes: list[str], max_steps: int) -> int`
Trace `step_outcomes = ["continue", "done", "continue"]`, `max_steps = 5`:
1. Start `steps = 0`.
2. Loop `for outcome in step_outcomes:`:
   - First check `if steps >= max_steps: break` (prevents exceeding the step budget!).
   - Increment `steps += 1`.
   - If `outcome == "done": break` (goal reached—stop early!).
3. `return steps` (returns `2` for the trace above, or `0` if `step_outcomes` is empty `[]`).

Run both files:
```bash
python module_01_python_agent_foundations/lessons/lesson_02_control_flow_and_agent_routing/example_02.py
python module_01_python_agent_foundations/lessons/lesson_02_control_flow_and_agent_routing/exercise_02.py
```

---

## Common Pitfalls

1. **Writing `=` instead of `==`:** `if step = 2:` is a `SyntaxError`; comparisons always use `==`.
2. **Writing `"a" or "b" in text`:** Always repeat `in text` on every side (`"a" in text or "b" in text`).
3. **Infinite `while` loop:** Placing `step += 1` *after* `continue` (or forgetting it completely) traps the loop forever.
4. **Wrong `elif` ordering:** Checking `confidence >= 0.50` before `confidence >= 0.85` or before `is_destructive` breaks safety and routing!

### Quick Check Questions
1. Why is `"503" or "down" in text` a bug, and how do you fix it? *(Answer: `"503"` alone is truthy so the condition is always `True`; write `"503" in text or "down" in text`.)*
2. What numbers does `range(1, 6)` generate? *(Answer: `1, 2, 3, 4, 5` — `6` is excluded.)*
3. Why must `step += 1` appear *before* `continue` inside a `while` loop? *(Answer: Otherwise `continue` skips the increment and causes an infinite loop.)*
4. Why does `decide_action(0.95, True, False)` return `"await_approval"` instead of `"execute"`? *(Answer: Destructive actions without `user_approved=True` must pause for approval regardless of confidence.)*
5. What does `return` with no value inside `main()` do? *(Answer: Exits `main()` immediately and returns `None`.)*
