# Lesson 02: Control Flow & Deterministic Agent Routing

---

## Part 1: Core Python — Control Flow & Deterministic Agent Routing

By default, Python runs code from **top to bottom, one line at a time**. **Control flow** lets your program make decisions (`if` / `elif` / `else`) and repeat work (`for` and `while` loops).

### Indentation Matters in Python!
Python uses **4 spaces of indentation** (instead of `{ }` brackets) to group lines that belong inside an `if` or a loop:
```python
temperature = 35
if temperature > 30:
    print("It is hot!")   # Inside the if block (indented 4 spaces)
print("Done checking.")   # Outside the if block (runs every time)
```

### Making Decisions: `if`, `elif`, `else`
- `if`: Check the first condition.
- `elif` ("else if"): Check another condition *only if* the previous ones were `False`.
- `else`: Run when none of the above conditions matched.

```python
score = 78
if score >= 90:
    grade = "A"
elif score >= 75:
    grade = "B"
else:
    grade = "C"
print(grade)  # B
```

### Comparison & Logical Operators
- **Comparisons:** `==` (equals), `!=` (not equals), `>`, `>=`, `<`, `<=`, `in` (checks if text/item is inside another, e.g. `"error" in "503 error"` -> `True`).
- **Combine conditions:**
  - `and`: Both sides must be `True`.
  - `or`: At least one side must be `True`.
  - `not`: Flips `True` to `False` (and `False` to `True`).

### Repeating Work: `for` Loops vs. `while` Loops
Use a **`for` loop** when you know the items or exact number of repeats:
```python
for step in range(1, 4):   # range(1, 4) produces 1, 2, 3
    print(f"Checking step {step}")
```
Use a **`while` loop** when you want to keep looping *as long as* a condition stays `True`:
```python
attempts = 0
while attempts < 3:
    attempts += 1   # Same as: attempts = attempts + 1
    print(f"Attempt {attempts}")
```
Inside any loop:
- `break` stops the loop immediately and exits.
- `continue` skips the rest of the current turn and jumps to the next iteration.

---

## Part 2: Why This Matters in Agentic AI

Not everything in an AI agent should be decided by an LLM. Production engineers combine **LLM reasoning** with **deterministic Python control flow**:
- **Intent Routing (`if`/`elif`/`else`):** Route `"outage"` tickets to Incident Response, `"refund"` tickets to Billing Ops, and everything else to General Support.
- **Confidence & Safety Gates (`if`):** Auto-execute only when `confidence >= 0.85` AND the action is safe; otherwise pause for human approval or ask clarification.
- **Bounded Execution Loops (`while step < max_steps`):** An AI agent loops until it solves the task OR hits `max_steps`. Without a `max_steps` guard, a confused agent can loop forever and burn API budget!

---

## Part 3: Walkthrough of `example_02.py`

In [example_02.py](example_02.py):
1. **Part A (Simple Basics):** Shows a plain `if`/`elif`/`else` grade/status check and a simple `for` loop with `break`.
2. **Part B (Agentic Router & Loop Guard):**
   - Lowercases the ticket text (`ticket.lower()`) so `"OUTAGE"`, `"Outage"`, and `"outage"` all match cleanly.
   - Uses `if`/`elif`/`else` with `in` and `or` to pick `route` and `confidence`.
   - Checks a confidence threshold (`if confidence < 0.75:`) before doing any work.
   - Runs a `while step < max_steps:` loop where Step 1 inspects health (`continue`) and Step 2 verifies recovery (`break` early when `resolved = True`).

---

## Part 4: Guide for `exercise_02.py`

Open [exercise_02.py](exercise_02.py) and implement two functions:
1. `decide_action(confidence, is_destructive, user_approved)`:
   - Check the safety rule **first**: if `is_destructive` is `True` and `not user_approved`, return `"await_approval"`.
   - Then check `confidence >= 0.85` -> `"execute"`, `confidence >= 0.50` -> `"ask_clarification"`, else `"escalate"`.
2. `count_steps_until_done(step_outcomes, max_steps)`:
   - Loop through `step_outcomes` (for example with `for outcome in step_outcomes:`).
   - Stop if you reach `max_steps` (`if steps >= max_steps: break`), increment `steps += 1`, and stop immediately (`break`) if `outcome == "done"`.

Run `example_02.py` and `exercise_02.py`:
```bash
python module_01_python_agent_foundations/lessons/lesson_02_control_flow_and_agent_routing/example_02.py
python module_01_python_agent_foundations/lessons/lesson_02_control_flow_and_agent_routing/exercise_02.py
```

---

## Common Pitfalls

1. **Infinite `while` loops:** Forgetting `step += 1` inside a `while` loop makes it run forever.
2. **Using `=` instead of `==`:** `=` assigns a value; `==` checks equality.
3. **Ordering `elif` branches backwards:** Checking `confidence >= 0.5` *before* `confidence >= 0.85` means `0.95` matches the first branch and never reaches `0.85`! Always check stricter conditions first.

### Quick Check Questions
1. What is the difference between `=` and `==` in Python?
2. Why should a production agent loop always pair `while` with a `max_steps` counter?
3. What is the difference between `continue` and `break` inside a loop?
