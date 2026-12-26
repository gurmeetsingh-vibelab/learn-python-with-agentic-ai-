# Lesson 17: `while` Loops & Counters

**Lesson Goal:** Repeat work while a condition stays `True`, update variables with `+=` / `-=`, and enforce hard `max_steps` / budget guards to prevent infinite loops.  
**Estimated Time:** 20–25 minutes  
**Prerequisites:** Lesson 16 (`for` loops), Modules 01–03 (comparisons, `and`, `if`/`else`, f-strings)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| `while` loop | Keeps repeating as long as its condition evaluates to `True`. | "Keep stirring *while* the soup is still lumpy." | `while step <= MAX_STEPS:` |
| **Loop condition** | The `True`/`False` check tested before every iteration. | Checking fuel before starting the next lap. | `step <= 4 and budget >= 0.015` |
| `+=` | Shorthand that adds to a variable and saves the result back. | Clicking a hand tally counter up by 1. | `step += 1` |
| `-=` | Shorthand that subtracts from a variable and saves the result back. | Taking \$5 out of your wallet. | `budget -= 0.015` |
| **Counter** | A variable that moves toward the stopping condition each pass. | Lap counter on a stopwatch. | `step = 1` ... `step += 1` |
| **Infinite loop** | A loop whose condition never becomes `False` — it runs forever. | A stuck elevator repeating "going up" endlessly. | `while step <= 4:` *(forgets `step += 1`)* |
| `max_steps` *(AI)* | Hard ceiling on how many reasoning/tool turns an agent may take. | A taxi fare cap: stop even if not done yet. | `MAX_STEPS = 4` |
| **Budget guard** *(AI)* | Condition that stops an agent when remaining API money drops too low. | Prepaid phone plan stopping calls at \$0.00. | `budget_remaining >= COST_PER_STEP` |

---

## Part 1: Core Python — Step by Step

### 1.1 Counting up with `while` and `+=`
```python
step = 1
while step <= 3:
    print(f"Running step {step}")
    step += 1
print(f"Done! Final step value: {step}")
```
Output:
```text
Running step 1
Running step 2
Running step 3
Done! Final step value: 4
```
When `step` becomes `4`, Python checks `4 <= 3` -> `False`, so the loop stops!

### 1.2 Counting down with `-=`
```python
retries_left = 3
while retries_left > 0:
    print(f"Retries left: {retries_left}")
    retries_left -= 1
print("No retries left.")
```
Output:
```text
Retries left: 3
Retries left: 2
Retries left: 1
No retries left.
```
Notice `retries_left -= 1` moves the variable *toward* `0`, guaranteeing the loop ends.

### 1.3 Combining two guards with `and`
```python
step = 1
tokens_left = 250
while step <= 5 and tokens_left >= 100:
    print(f"Step {step}: using 100 tokens")
    tokens_left -= 100
    step += 1
print(f"Stopped with {tokens_left} tokens left.")
```
Output:
```text
Step 1: using 100 tokens
Step 2: using 100 tokens
Stopped with 50 tokens left.
```
The loop stops as soon as **either** condition turns `False` (here, `tokens_left` dropped to `50 < 100` before `step` reached `5`).

### 1.4 `while` vs. `for`
- Use **`for`** when you know the exact count or string ahead of time (`for step in range(1, 5):`).
- Use **`while`** when you must stop based on a changing condition (`step <= MAX_STEPS and budget_remaining >= COST_PER_STEP`).

---

## Part 2: Agentic AI Connection

Real AI agents call paid LLM APIs in a loop. Without a **hard ceiling**, a confused agent can retry the same broken tool call thousands of times and burn hundreds of dollars overnight.

Production agents therefore combine **two independent stop guards**:
1. **`max_steps` guard (`step <= MAX_STEPS`)** — caps total turns even if each turn is cheap.
2. **Cost/budget guard (`budget_remaining >= COST_PER_STEP`)** — caps total spend even if `MAX_STEPS` is large.

Even if your budget could pay for 100 tiny steps, `MAX_STEPS` stops a loop bug. Even if `MAX_STEPS` is 20, the budget guard prevents spending more than you approved.

```python
step = 1
budget = 0.04
while step <= 10 and budget >= 0.015:
    budget -= 0.015
    print(f"Step {step} OK, ${budget:.3f} left")
    step += 1
```
Output:
```text
Step 1 OK, $0.025 left
Step 2 OK, $0.010 left
```
Only 2 steps ran even though `max_steps` was `10` — the budget guard protected your wallet!

---

## Part 3: Line-by-Line Walkthrough of `example_17.py`

1. **Constants:** `AGENT_NAME = "BudgetGuard"`, `MAX_STEPS = 4`, `COST_PER_STEP = 0.015`.
2. **State variables:** `step = 1` (first step to attempt) and `budget_remaining = 0.05` (starting budget).
3. **Banner:** Prints the starting limits formatted to 3 decimal places (`${budget_remaining:.3f}` -> `$0.050`).
4. **Main guard loop:** `while step <= MAX_STEPS and budget_remaining >= COST_PER_STEP:` checks both guards *before* every step.
   - Subtracts `COST_PER_STEP` with `budget_remaining -= COST_PER_STEP`.
   - Prints step number, cost spent, and remaining budget.
   - Advances `step += 1` so the loop always progresses.
5. **Post-loop report:** Computes `steps_taken = step - 1` (because `step` was incremented *after* step 3 ran, so `step` is `4` even though only `3` steps executed!).
6. **Guard reason check:** Uses `if budget_remaining < COST_PER_STEP:` to explain *which* guard stopped the agent.
7. **Cooldown loop:** `cooldown_seconds = 3` counts down `3 -> 2 -> 1 -> 0` with `cooldown_seconds -= 1`, then prints `ready!`.

### Iteration Trace Table (Main Guard Loop)

| Check # | `step` | `step <= 4`? | `budget_remaining` | `>= 0.015`? | Enters loop? | After body: `budget_remaining`, `step` |
| :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| 1 | `1` | `True` | `0.050` | `True` | Yes | `0.035`, `step=2` |
| 2 | `2` | `True` | `0.035` | `True` | Yes | `0.020`, `step=3` |
| 3 | `3` | `True` | `0.020` | `True` | Yes | `0.005`, `step=4` |
| 4 | `4` | `True` | `0.005` | **`False`** | **No (stops!)** | — |

### Exact Output of `example_17.py`

```text
=== BudgetGuard: Bounded Run (max_steps=4, budget=$0.050) ===
Step 1/4: spent $0.015 | remaining $0.035
Step 2/4: spent $0.015 | remaining $0.020
Step 3/4: spent $0.015 | remaining $0.005

Stopped after 3 step(s). Remaining budget: $0.005
Guard reason: budget too low for another step.

Cooldown before next run:
  waiting... 3s left
  waiting... 2s left
  waiting... 1s left
  ready!
```

---

## Part 4: Common Errors & How to Fix Them

### 1. Forgetting `step += 1` (Infinite loop!)
```python
step = 1
while step <= 4:
    print(f"Step {step}")
    # BUG: step stays 1 forever!
```
**Symptom:** Your terminal floods endlessly with `Step 1`. Press **`Ctrl + C`** to stop it!  
**Fix:** Always update the condition variable (`step += 1`) inside the loop.

### 2. Updating in the *wrong direction* (Infinite loop!)
```python
cooldown = 3
while cooldown > 0:
    print(cooldown)
    cooldown += 1  # BUG: moving AWAY from 0!
```
**Fix:** Use `cooldown -= 1` when counting down toward `0`.

### 3. `=+` instead of `+=` (Silent bug!)
```python
step = 1
step =+ 1  # BUG: sets step to positive 1 (NOT step + 1!)
```
Python treats `=+ 1` as assigning `+1`, so `step` stays `1` forever!  
**Fix:** Put `+` *before* `=`: `step += 1`.

### 4. Off-by-one `step < MAX_STEPS` starting at `1`
```python
step = 1
while step < 4:  # runs only 1, 2, 3 (3 steps instead of 4!)
    print(step)
    step += 1
```
**Fix:** Either start at `step = 0` with `while step < MAX_STEPS:`, or start at `step = 1` with `while step <= MAX_STEPS:`.

### 5. Floating-point surprise with `budget`
Because decimal floats like `0.01` cannot be stored exactly in binary, `0.10 - 0.03 - 0.03 - 0.03` is `0.010000000000000009` in Python!  
**Fix:** Format display output with `:.3f` / `:.2f` or compare with `round(budget, 2)` when checking exact cents (just like `exercise_17.py` does).

---

## Part 5: Quick Check Quiz

1. What is the difference between `step += 1` and `step =+ 1`?
2. How do you stop an accidental infinite loop in your terminal?
3. If `step = 1` and `while step <= 4:`, what is the value of `step` *after* the loop finishes?
4. In `example_17.py`, why did the agent stop after 3 steps instead of 4?
5. Why should production agents check **both** `max_steps` and `budget_remaining`?

<details>
<summary><b>Click to reveal answers</b></summary>

1. `step += 1` adds `1` to `step`; `step =+ 1` overwrites `step` with `+1` (causing an infinite loop!).
2. Press `Ctrl + C`.
3. `5` (it increments to `5` on the 4th iteration, then `5 <= 4` is `False`).
4. After step 3, `budget_remaining` dropped to `$0.005`, which is less than `COST_PER_STEP` (`$0.015`).
5. Defense in depth: `max_steps` stops runaway turn loops even when calls are cheap, and `budget_remaining` stops overspending even when `max_steps` is high.

</details>

### Mini Extension Challenge
Change `budget_remaining` in `example_17.py` to `0.10` and re-run it. Confirm that the output switches from `budget too low for another step.` to `reached max_steps ceiling.` after 4 steps!

---

## Run Commands

```bash
python3 module_04_loops_and_step_guards/lessons/lesson_17_while_loops_and_counters/example_17.py
python3 module_04_loops_and_step_guards/lessons/lesson_17_while_loops_and_counters/exercise_17.py
python3 module_04_loops_and_step_guards/lessons/lesson_17_while_loops_and_counters/solution_17.py
```
