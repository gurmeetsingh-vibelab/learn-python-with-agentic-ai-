# Lesson 18: `break`, `continue` & Loop `else`

**Lesson Goal:** Stop a loop early with `break`, skip unwanted iterations safely with `continue`, and handle "finished without finding/resolving" cleanly using loop `else:`.  
**Estimated Time:** 25 minutes  
**Prerequisites:** Lessons 16–17 (`for`, `range()`, `while`, `+=`)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| `break` | Immediately exits the nearest enclosing loop. | Calling off a search the moment you find your keys. | `if "RESOLVED" in current: break` |
| `continue` | Immediately skips the rest of the current iteration and jumps back to the loop check. | Skipping spam emails and moving to the next email. | `if current == "": continue` |
| **Loop `else:`** | Block aligned with `while`/`for` that runs **only if `break` never fired**. | "If you searched every drawer and didn't break out, buy new keys." | `else: print("ESCALATE")` |
| **Early exit** *(AI)* | Stopping an agent loop as soon as the task is solved to save time & tokens. | Closing an incident ticket immediately once healthy. | `break` on `"RESOLVED"` |
| **Noise filtering** *(AI)* | Ignoring blank or heartbeat/log-noise turns instead of wasting reasoning steps. | Filtering out auto-replies from a support inbox. | `continue` on `"[NOISE]"` |
| **Exhaustion escalation** *(AI)* | Handing off to a human when `max_steps` ends with no resolution. | Calling a manager after 3 failed troubleshooting steps. | `while ... else:` escalation |

---

## Part 1: Core Python — Step by Step

### 1.1 Stopping early with `break`
```python
for step in range(1, 6):
    print(f"Checking step {step}")
    if step == 3:
        print("Found it! Stopping.")
        break
```
Output:
```text
Checking step 1
Checking step 2
Checking step 3
Found it! Stopping.
```
Steps `4` and `5` never run because `break` jumps straight out of the loop.

### 1.2 Skipping an iteration with `continue`
```python
step = 0
while step < 4:
    step += 1  # ALWAYS before continue!
    if step == 2:
        print("Skipping step 2")
        continue
    print(f"Processing step {step}")
```
Output:
```text
Processing step 1
Skipping step 2
Processing step 3
Processing step 4
```
Notice `step += 1` is at the **top** of the loop, before `continue`. When `step == 2`, `print(f"Processing step {step}")` is skipped and Python jumps directly to `while step < 4:`.

### 1.3 Loop `else:` (only runs when `break` did NOT run!)
Think of loop `else:` as **"if we never broke out"**:
```python
for char in "timeout 503":
    if char == "!":
        print("Urgent '!' found.")
        break
else:
    print("No '!' found.")
```
Output:
```text
No '!' found.
```
If you change `"timeout 503"` to `"timeout 503!"`, `break` fires and the `else:` block is **completely skipped**!

---

## Part 2: Agentic AI Connection

In a real support or ops agent loop, three things happen constantly:
1. **Noisy/empty turns arrive** (blank messages, `[NOISE] heartbeat ok`) -> skip them with `continue` so you don't waste an LLM call.
2. **The issue gets solved early** (on step 4 out of 5) -> stop immediately with `break` instead of doing useless extra steps.
3. **`max_steps` runs out without a fix** -> Python naturally enters the `while ... else:` block and triggers an **escalation alert** to a human engineer!

```python
step = 0
while step < 2:
    step += 1
    print(f"Attempt {step}: still failing")
else:
    print("ESCALATE: all attempts exhausted!")
```
Output:
```text
Attempt 1: still failing
Attempt 2: still failing
ESCALATE: all attempts exhausted!
```
No messy extra variable needed for simple single-loop escalation — `while ... else:` expresses "loop finished without breaking" directly!

---

## Part 3: Line-by-Line Walkthrough of `example_18.py`

1. **Setup (`MAX_STEPS = 5`, `turn_1`..`turn_5`):** Five simulated observation strings are stored in separate variables (lists arrive in Module 05!).
2. **Loop guard (`while step < MAX_STEPS:`):** Runs at most 5 steps starting from `step = 0`.
3. **Top-of-loop increment (`step += 1`):** Placed *before* any `if` or `continue` so even skipped turns advance the step ceiling and can never cause an infinite loop.
4. **Turn selector:** `if`/`elif`/`else` assigns `current` to `turn_1`..`turn_5`.
5. **Noise filter (`if current.strip() == "" or current.startswith("[NOISE]"):`):** Prints a skip message and calls `continue`, jumping right back to `while step < MAX_STEPS:`.
6. **Useful turn handling:** Increments `useful_turns += 1` and logs the turn.
7. **Early resolution (`if "RESOLVED" in current:`):** Prints resolution message and calls `break`, skipping `turn_5` **and** skipping the `else:` block!
8. **Loop `else:`:** Indented at the same level as `while` (NOT `if`!). It runs only if all 5 steps completed without `break`.
9. **Part B (`for ... else`):** Scans `"503 timeout retry still failing"` for `"!"`. None is found, so `else:` runs.

### Iteration Trace Table (Part A)

| `step` (after `+= 1`) | `current` | Action | `useful_turns` |
| :---: | :--- | :--- | :---: |
| `1` | `"   "` | Blank -> `continue` (skip!) | `0` |
| `2` | `"[NOISE] heartbeat ok"` | Noise -> `continue` (skip!) | `0` |
| `3` | `"ERROR 503 confirmed on checkout"` | Processed | `1` |
| `4` | `"RESOLVED: pod restarted and healthy"` | Processed -> **`break`**! | `2` |
| *(5)* | *(turn_5)* | *Never reached* | `2` |

### Exact Output of `example_18.py`

```text
=== Part A: Incident Loop (stops early with break) ===
Step 1/5: skipped noisy/empty turn
Step 2/5: skipped noisy/empty turn
Step 3/5: processing -> ERROR 503 confirmed on checkout
Step 4/5: processing -> RESOLVED: pod restarted and healthy
Incident resolved on step 4. Stopping immediately!
Useful turns processed: 2

=== Part B: for ... else (no break -> else runs) ===
No '!' marker found — escalate to manual review.
```

---

## Part 4: Common Errors & How to Fix Them

### 1. Putting `step += 1` *after* `continue` (Infinite loop!)
```python
step = 0
while step < 5:
    if step == 0:
        continue  # BUG: skips step += 1 below! Loops forever!
    step += 1
```
**Fix:** Always put `step += 1` **at the top** of your `while` loop, *before* every `continue`.

### 2. Misaligning loop `else:` under `if` instead of `while`
```python
while step < 3:
    step += 1
    if step == 2:
        break
    else:  # BUG: this belongs to 'if', NOT 'while'!
        print("ESCALATE")
```
**Output:** Prints `ESCALATE` on step 1 even though step 2 resolves it!  
**Fix:** Align `else:` straight under the `w` in `while` (or `f` in `for`).

### 3. Thinking loop `else:` runs *after* `break`
It does the **opposite**! Loop `else:` runs only when `break` was **NOT** executed (meaning the loop exhausted every step without finding/resolving the target).

### 4. Using `break` or `continue` outside a loop -> `SyntaxError`
```python
if True:
    break
```
Error: `SyntaxError: 'break' outside loop`  
**Fix:** `break` and `continue` are only valid inside `for` or `while` loops.

---

## Part 5: Quick Check Quiz

1. When does a `while ... else:` block execute?
2. Why does `example_18.py` put `step += 1` on the very first line inside `while step < MAX_STEPS:`?
3. In `example_18.py`, why is `turn_5` never printed?
4. In `example_18.py`, if `turn_4` were `"Still investigating"` instead of `"RESOLVED: ..."`, what would happen at the end of Part A?
5. What happens if `else:` is indented 4 spaces to match `if` instead of 0 spaces to match `for`/`while`?

<details>
<summary><b>Click to reveal answers</b></summary>

1. Only when the `while` loop finishes normally (its condition becomes `False`) **without** hitting `break`.
2. So that `continue` on empty/noisy turns can never skip the counter update and cause an infinite loop.
3. Because `turn_4` contains `"RESOLVED"`, triggering `break` on step 4.
4. All 5 steps would finish without `break`, so the `else:` block would print `ESCALATE: max_steps exhausted without resolution!`.
5. It attaches to the `if` statement and runs on every iteration where the `if` is `False`, instead of once at the end of the loop.

</details>

### Mini Extension Challenge
In `example_18.py`, temporarily change `MAX_STEPS = 3` (leaving `turn_4` unchanged) and run the file. Watch the `else:` branch fire! Then change it back to `5`.

---

## Run Commands

```bash
python3 module_04_loops_and_step_guards/lessons/lesson_18_break_continue_and_loop_else/example_18.py
python3 module_04_loops_and_step_guards/lessons/lesson_18_break_continue_and_loop_else/exercise_18.py
python3 module_04_loops_and_step_guards/lessons/lesson_18_break_continue_and_loop_else/solution_18.py
```
