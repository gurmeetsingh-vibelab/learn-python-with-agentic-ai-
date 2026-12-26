# Lesson 16: `for` Loops & `range()`

**Lesson Goal:** Repeat a known sequence of steps using `for` and `range()`, and scan text one character at a time.  
**Estimated Time:** 20–25 minutes  
**Prerequisites:** Modules 01–03 (`print()`, variables, strings, `len()`, `in`, `if`/`elif`/`else`, f-strings)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| `for` loop | Repeats an indented block once for each item in a sequence. | Checking every envelope in a stack one by one. | `for i in range(3):` |
| **Iteration** | One single pass through the body of a loop. | One lap around a running track. | `Step 1/4` is iteration 1 |
| **Loop variable** | The temporary name holding the current item on each pass. | A sticky note showing whose turn it is right now. | `step` in `for step in range(4):` |
| `range(stop)` | Produces integers from `0` up to `stop - 1`. | Counting 0, 1, 2 for 3 tickets. | `range(3)` -> `0, 1, 2` |
| `range(start, stop)` | Produces integers from `start` up to `stop - 1`. | Pages 1 through 4 stops before page 5. | `range(1, 5)` -> `1, 2, 3, 4` |
| `range(start, stop, step)` | Produces integers jumping by `step` (positive or negative). | Counting by twos: 2, 4, 6, 8. | `range(2, 9, 2)` -> `2, 4, 6, 8` |
| **Character iteration** | Looping over a string gives one 1-character string per pass. | Reading a license plate letter by letter. | `for char in "503!":` |
| **Off-by-one error** | Being 1 short or 1 too high because `range()` stops *before* `stop`. | Stopping on step 3 when you meant 4 steps. | `range(1, 4)` omits `4` |
| **Step numbering** *(AI)* | Labeling each agent thought/action (`Step 1/4`, `Step 2/4`). | Numbered checklist for an incident responder. | `f"Step {step}/{TOTAL_STEPS}"` |
| **Prompt scan** *(AI)* | Inspecting prompt characters (digits, spaces, `!`/`#`) before calling a model. | Quick spam/urgency check before reading an email. | `if char in "0123456789":` |

---

## Part 1: Core Python — Step by Step

### 1.1 `range(stop)` starts at `0`
```python
for i in range(3):
    print(f"Pass {i}")
```
Output:
```text
Pass 0
Pass 1
Pass 2
```
Python counts from `0` and **always stops before `stop`**. So `range(3)` gives exactly 3 values: `0`, `1`, `2`.

### 1.2 `range(start, stop)` starts where you choose
```python
for step in range(1, 5):
    print(f"Step {step}")
```
Output:
```text
Step 1
Step 2
Step 3
Step 4
```
Because `stop` is excluded, use `TOTAL_STEPS + 1` when you want humans to see `1` through `TOTAL_STEPS`.

### 1.3 `range(start, stop, step)` jumps or counts backward
```python
for delay in range(2, 9, 2):
    print(f"wait {delay}s")

for count in range(3, 0, -1):
    print(f"T-{count}")
```
Output:
```text
wait 2s
wait 4s
wait 6s
wait 8s
T-3
T-2
T-1
```
A positive `step` (`2`) skips forward; a negative `step` (`-1`) counts down and stops *before* `0`.

### 1.4 Looping over characters in a string
```python
code = "503!"
for char in code:
    print(f"char = {char!r}")
```
Output:
```text
char = '5'
char = '0'
char = '3'
char = '!'
```
Notice how clean this is: you do not need indexes or slicing to inspect every character one by one.

---

## Part 2: Agentic AI Connection

AI agents run structured, multi-step workflows. Two places where `for` loops appear immediately in real agents:

1. **Numbering reasoning steps and retry schedules:** Instead of copy-pasting four near-identical `print()` blocks, a `for` loop drives `Step 1/4`, `Step 2/4`, `Step 3/4`, `Step 4/4` and computes retry backoff schedules (`2s`, `4s`, `6s`, `8s`).
2. **Scanning raw prompts safely:** Before spending tokens on an LLM call, agents often scan incoming text for clues — error code digits (`503`, `402`), word spacing, or urgency symbols (`!`, `#`).

```python
prompt = "Err 503!!"
digits = 0
for char in prompt:
    if char in "0123456789":
        digits = digits + 1
print(f"Digits found: {digits}")
```
Output:
```text
Digits found: 3
```
Three digits (`5`, `0`, `3`) hint that the message may contain an HTTP status code or ticket number!

---

## Part 3: Line-by-Line Walkthrough of `example_16.py`

1. **Setup (`AGENT_NAME`, `TOTAL_STEPS`, `prompt`):** Defines the agent banner name (`"StepPlanner"`), the fixed number of reasoning steps (`4`), and the sample ticket string `"URGENT: Server 503 outage! Ticket #402"`.
2. **Loop 1 (`for step in range(1, TOTAL_STEPS + 1):`):** Loops over `1, 2, 3, 4`. Inside the loop, `if`/`elif`/`else` picks the action label for that step number and prints `Step {step}/{TOTAL_STEPS}: {action}`.
3. **Loop 2 (`for delay in range(2, 9, 2):`):** Generates retry wait times `2`, `4`, `6`, `8` seconds (stopping before `9`).
4. **Counters initialized before Loop 3:** `digit_count = 0`, `space_count = 0`, `alert_count = 0` start at zero *outside* the loop.
5. **Loop 3 (`for char in prompt:`):** Checks each of the 38 characters in `prompt`. Digits (`5, 0, 3, 4, 0, 2` -> `6`), spaces (`5`), and alert symbols (`!`, `#` -> `2`) increment their matching counter.
6. **Final summary:** Prints the quoted prompt with `!r`, its total length (`len(prompt)` = `38`), and all three counts.

### Iteration Trace Table (Loop 1)

| Iteration | `step` | Branch taken | `action` | Printed line |
| :---: | :---: | :--- | :--- | :--- |
| 1 | `1` | `if step == 1` | `"Read incoming ticket"` | `Step 1/4: Read incoming ticket` |
| 2 | `2` | `elif step == 2` | `"Classify severity"` | `Step 2/4: Classify severity` |
| 3 | `3` | `elif step == 3` | `"Select safe action"` | `Step 3/4: Select safe action` |
| 4 | `4` | `else` | `"Write summary"` | `Step 4/4: Write summary` |

### Exact Output of `example_16.py`

```text
=== StepPlanner: Planned Reasoning Run ===
Step 1/4: Read incoming ticket
Step 2/4: Classify severity
Step 3/4: Select safe action
Step 4/4: Write summary

Retry delay schedule (seconds):
  - wait 2s
  - wait 4s
  - wait 6s
  - wait 8s

Prompt scan: 'URGENT: Server 503 outage! Ticket #402'
Length: 38 chars | Digits: 6 | Spaces: 5 | Alerts (!/#): 2
```

---

## Part 4: Common Errors & How to Fix Them

### 1. Off-by-one `range(1, TOTAL_STEPS)`
```python
TOTAL_STEPS = 4
for step in range(1, TOTAL_STEPS):
    print(f"Step {step}/{TOTAL_STEPS}")
```
Buggy output (missing Step 4!):
```text
Step 1/4
Step 2/4
Step 3/4
```
**Fix:** Use `range(1, TOTAL_STEPS + 1)` so `4` is included.

### 2. Missing colon `:` -> `SyntaxError`
```python
for step in range(1, 5)
    print(step)
```
Error: `SyntaxError: expected ':'`  
**Fix:** Always end the `for` header line with `:`.

### 3. Missing indentation -> `IndentationError`
```python
for step in range(1, 5):
print(step)
```
Error: `IndentationError: expected an indented block after 'for' statement on line 1`  
**Fix:** Indent every line inside the loop by **4 spaces**.

### 4. Resetting a counter *inside* the loop
```python
for char in "503":
    digits = 0  # BUG: wiped back to 0 on every character!
    if char in "0123456789":
        digits = digits + 1
print(digits)  # prints 1 instead of 3!
```
**Fix:** Set `digits = 0` **once, before** the `for` loop starts.

### 5. Positive step when counting down
```python
for n in range(3, 0):  # default step is +1, so 3 -> 0 is empty!
    print(n)
```
Output: *(prints nothing!)*  
**Fix:** Pass a negative step: `range(3, 0, -1)`.

---

## Part 5: Quick Check Quiz

1. What numbers does `range(4)` produce?
2. What numbers does `range(1, 6, 2)` produce?
3. How many times does `for char in "AI 503":` run?
4. Why does `example_16.py` write `range(1, TOTAL_STEPS + 1)` instead of `range(1, TOTAL_STEPS)`?
5. What happens if you write `range(5, 1)` without a third argument?

<details>
<summary><b>Click to reveal answers</b></summary>

1. `0, 1, 2, 3` (four numbers starting at `0`, stopping before `4`).
2. `1, 3, 5`.
3. `6` times (spaces count as characters too: `'A'`, `'I'`, `' '`, `'5'`, `'0'`, `'3'`).
4. Because `range(start, stop)` stops *before* `stop`; adding `+ 1` includes `TOTAL_STEPS` (`4`).
5. Nothing runs (it produces zero numbers) because the default step is `+1`, and you cannot count up from `5` to `1`.

</details>

### Mini Extension Challenge
Add a fourth counter (`upper_count`) to `example_16.py` that counts capital letters using `char in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"`. How many capital letters are in `"URGENT: Server 503 outage! Ticket #402"`?

---

## Run Commands

```bash
python3 module_04_loops_and_step_guards/lessons/lesson_16_for_loops_and_range/example_16.py
python3 module_04_loops_and_step_guards/lessons/lesson_16_for_loops_and_range/exercise_16.py
python3 module_04_loops_and_step_guards/lessons/lesson_16_for_loops_and_range/solution_16.py
```
