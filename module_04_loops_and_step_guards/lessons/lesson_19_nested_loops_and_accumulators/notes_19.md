# Lesson 19: Nested Loops & Accumulators

**Lesson Goal:** Build running totals, counts, and multi-line trace strings with the accumulator pattern, track outcomes using boolean status flags, and combine loops with nested iteration.  
**Estimated Time:** 25 minutes  
**Prerequisites:** Lessons 16–18 (`for`, `range()`, `while`, `+=`, `break`)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| **Accumulator** | A variable initialized before a loop that builds up a value on every pass (sum, count, or string). | Adding items one by one to a receipt total. | `total_cost += 0.015` |
| **Trace string** | A multi-line string accumulator recording each step taken. | Writing lines in a lab notebook as you test. | `trace += f"attempt {a}: OK\n"` |
| **Status flag** | A `bool` (`False`/`True`) that remembers whether something succeeded. | Raising a flag on a mailbox when mail arrives. | `service_healthy = False` |
| **Nested loop** | One loop placed *inside* another loop. | For each floor (outer), check every room (inner). | `for svc in range(1, 4):` -> `for att in range(1, 4):` |
| **Outer loop** | The enclosing loop; each pass triggers a full run of the inner loop. | Moving from `auth` -> `billing` -> `search`. | `for service_num in range(1, 4):` |
| **Inner loop** | The loop indented inside the outer loop (8 spaces inside its body). | Trying attempts 1, 2, 3 on *one* service. | `for attempt in range(1, 4):` |
| **Resetting per outer pass** | Setting a flag back to `False` inside the outer loop before the inner loop starts. | Clearing the whiteboard before testing the next service. | `service_healthy = False` |
| **Observability trace** *(AI)* | A readable log of every retry, tool call, and outcome across services. | A flight recorder for an AI agent run. | `print(trace)` |

---

## Part 1: Core Python — Step by Step

### 1.1 Numeric accumulator (running total)
```python
total_cost = 0.0
for step in range(1, 4):
    total_cost += 0.02
    print(f"After step {step}: ${total_cost:.2f}")
```
Output:
```text
After step 1: $0.02
After step 2: $0.04
After step 3: $0.06
```

### 1.2 String accumulator (multi-line report)
```python
trace = ""
for step in range(1, 4):
    trace += f"Step {step}: OK\n"
print(trace)
```
Output:
```text
Step 1: OK
Step 2: OK
Step 3: OK
```
Starting with `trace = ""` and appending `"\n"` at the end of each line creates a clean multi-line report you can print once at the end.

### 1.3 Status flag pattern
```python
resolved = False
for attempt in range(1, 4):
    if attempt == 2:
        resolved = True
        break
print(f"Resolved? {resolved}")
```
Output:
```text
Resolved? True
```
Notice `resolved` starts as `False` *before* the loop and only flips to `True` if the condition succeeds.

### 1.4 Simple nested loop
```python
for group in range(1, 3):
    for item in range(1, 3):
        print(f"group={group}, item={item}")
```
Output:
```text
group=1, item=1
group=1, item=2
group=2, item=1
group=2, item=2
```
The inner loop runs **completely** (`1, 2`) for *each* single pass of the outer loop — `2 * 2 = 4` total iterations!

---

## Part 2: Agentic AI Connection

Real AI operations agents rarely check just one thing once. When an outage hits, an agent checks **multiple services** (`auth`, `billing`, `search`), sending **multiple retry attempts** per service — and must return a clean **trace report** showing:
- how many total probes/calls were sent (`total_probes`),
- how many services recovered vs. escalated (`services_recovered`), and
- the exact step-by-step history (`trace`).

Without a **reset status flag** per service, one healthy service (`auth`) could accidentally mark a broken service (`search`) as healthy! And without a `break` inside the inner loop, you would waste extra retries after a service already recovered.

---

## Part 3: Line-by-Line Walkthrough of `example_19.py`

1. **Constants:** `TOTAL_SERVICES = 3`, `MAX_ATTEMPTS = 3`.
2. **Session accumulators (initialized ONCE before the outer loop):**
   - `total_probes = 0` counts *every* retry across *all* services.
   - `services_recovered = 0` counts services that returned OK.
   - `trace = ""` collects the entire multi-line health report.
3. **Outer loop (`for service_num in range(1, TOTAL_SERVICES + 1):`):**
   - Picks `service_name` and simulated `recover_on` (`auth` -> `1`, `billing` -> `2`, `search` -> `99`, meaning it never recovers inside 3 attempts).
   - **Resets `service_healthy = False`** right *here*, inside the outer loop and *before* the inner loop!
   - Appends section header `"\n[Service: {service_name}]\n"` to `trace`.
4. **Inner loop (`for attempt in range(1, MAX_ATTEMPTS + 1):`):**
   - Increments `total_probes += 1`.
   - If `attempt == recover_on`: sets `service_healthy = True`, appends `OK (recovered)` line to `trace`, and calls `break` (exits the **inner** loop only — the outer loop moves on to the next service!).
   - Otherwise appends `503 timeout` line to `trace`.
5. **After the inner loop (back at 4-space indent):**
   - If `service_healthy` is `True`: `services_recovered += 1`.
   - Else: appends `-> ESCALATED: {service_name} failed all 3 attempts\n` to `trace`.
6. **Final output:** Prints the full `trace` report plus summary metrics (`6` total probes: `1 + 2 + 3`).

### Nested Iteration Trace Table

| `service_num` | `service_name` | `attempt` | `total_probes` | `service_healthy` | Action |
| :---: | :--- | :---: | :---: | :---: | :--- |
| `1` | `auth` | `1` | `1` | `True` | `OK` -> `break` inner loop |
| `2` | `billing` | `1` | `2` | `False` | `503 timeout` |
| `2` | `billing` | `2` | `3` | `True` | `OK` -> `break` inner loop |
| `3` | `search` | `1` | `4` | `False` | `503 timeout` |
| `3` | `search` | `2` | `5` | `False` | `503 timeout` |
| `3` | `search` | `3` | `6` | `False` | `503 timeout` -> ESCALATED |

### Exact Output of `example_19.py`

```text
=== Multi-Service Health Check ===

[Service: auth]
  attempt 1/3: OK (recovered)

[Service: billing]
  attempt 1/3: 503 timeout
  attempt 2/3: OK (recovered)

[Service: search]
  attempt 1/3: 503 timeout
  attempt 2/3: 503 timeout
  attempt 3/3: 503 timeout
  -> ESCALATED: search failed all 3 attempts

=== Summary ===
Total probes sent : 6
Services recovered: 2/3
Services escalated: 1/3
```

---

## Part 4: Common Errors & How to Fix Them

### 1. Forgetting to reset `service_healthy = False` inside the outer loop
```python
service_healthy = False  # BUG: set once before outer loop!
for service_num in range(1, 4):
    for attempt in range(1, 4):
        if service_num == 1:
            service_healthy = True  # stays True forever for services 2 and 3!
```
**Symptom:** `search` fails all 3 attempts but is wrongly counted as recovered!  
**Fix:** Move `service_healthy = False` *inside* the outer loop, right before the inner loop.

### 2. Resetting `total_probes = 0` or `trace = ""` inside the outer loop
```python
for service_num in range(1, 4):
    total_probes = 0  # BUG: erases previous services' probes!
```
**Fix:** Session-wide accumulators (`total_probes`, `services_recovered`, `trace`) go **once, above** the outer loop.

### 3. Thinking `break` exits *both* loops
`break` only exits the **innermost** loop it is inside. In `example_19.py`, breaking out of `for attempt ...` is *good* because we still want the outer loop to check the next service!

### 4. Forgetting `"\n"` when building a trace string
```python
trace += f"attempt {attempt}: OK"  # missing \n!
```
**Output:** `attempt 1: OKattempt 2: OK` mashed onto one line!  
**Fix:** End each line with `\n`.

---

## Part 5: Quick Check Quiz

1. In `example_19.py`, why is `total_probes` equal to `6` instead of `9` (`3 * 3`)?
2. Which variable MUST be reset inside the outer loop? Why?
3. Which variables MUST be initialized outside the outer loop? Why?
4. When `break` executes inside the inner `for attempt` loop, does the outer `for service_num` loop stop?
5. What happens if you forget `"\n"` at the end of lines appended to `trace`?

<details>
<summary><b>Click to reveal answers</b></summary>

1. Because `auth` broke out after `1` probe, `billing` broke out after `2` probes, and `search` ran all `3` probes (`1 + 2 + 3 = 6`).
2. `service_healthy = False` — so each service starts fresh and does not inherit `True` from the previous service.
3. `total_probes`, `services_recovered`, and `trace` — because they accumulate results across *all* services.
4. No! `break` exits only the innermost enclosing loop, so the outer loop continues to the next service.
5. All trace entries run together onto one single line without line breaks.

</details>

### Mini Extension Challenge
Add a `total_cost = 0.0` accumulator to `example_19.py` where each probe costs `$0.005`. Print `Total cost        : $0.030` in the `=== Summary ===` section.

---

## Run Commands

```bash
python3 module_04_loops_and_step_guards/lessons/lesson_19_nested_loops_and_accumulators/example_19.py
python3 module_04_loops_and_step_guards/lessons/lesson_19_nested_loops_and_accumulators/exercise_19.py
python3 module_04_loops_and_step_guards/lessons/lesson_19_nested_loops_and_accumulators/solution_19.py
```
