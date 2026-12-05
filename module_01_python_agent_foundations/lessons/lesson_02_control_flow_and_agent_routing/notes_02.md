# Lesson 02: Control Flow & Deterministic Agent Routing

---

## Glossary: Key Terms Used in This Lesson (With Explanations & Examples)

| Term | Plain-English Explanation | Concrete Example |
| :--- | :--- | :--- |
| **Control Flow** | Deciding *which* lines of code run (branching) and *how many times* they repeat (loops). | `if confidence >= 0.85: ...` |
| **Indentation** | The 4 spaces at the start of a line showing it belongs inside an `if`, `elif`, `else`, `for`, or `while` block. | `if ok:\n    print("go")` |
| **Condition** | Any expression that evaluates to `True` or `False`. | `step < max_steps` |
| **Membership (`in`)** | Checks whether a substring or item appears inside another (`"503" in text`). Case-sensitive unless normalized! | `"503" in "api 503 error"` -> `True` |
| **Truthiness** | Python treating empty values (`""`, `[]`, `0`, `None`, `False`) as falsy and non-empty values as truthy. | `if resolved:` checks `resolved` directly |
| **Augmented Assignment (`+=`)** | Shorthand to update a variable: `step += 1` means `step = step + 1`. | `step += 1` |
| **`range(start, stop)`** | Built-in sequence generator producing integers from `start` up to (but **excluding**) `stop`. | `range(1, 4)` -> `1, 2, 3` |
| **Early `return`** | Exiting a function immediately with `return` when a guard condition triggers, skipping the rest of the function. | `if confidence < 0.75: return` |
| **`break` vs. `continue`** | `break` exits a loop completely; `continue` skips the rest of the current turn and starts the next turn. | `if outcome == "done": break` |
| **Intent Router** | Logic classifying a user's request (outage vs. billing vs. general) and routing it to the right handler. | `"invoice" in lower_ticket -> "billing_ops"` |
| **Confidence Score** | A `float` (`0.0`–`1.0`) measuring how certain a router or model is about its choice. | `confidence = 0.94` |
| **Approval Gate** | Safety check requiring human permission (`user_approved=True`) before executing a destructive action. | `if is_destructive and not user_approved:` |
| **Loop Guard (`max_steps`)** | A hard upper bound on iterations so an agent cannot loop forever and burn API budget. | `while step < max_steps:` |

---

## Part 1: Core Python — Conditionals, Boolean Logic & Loops

### 1.1 How Python Groups Code: Colons (`:`) and Indentation
In many programming languages, blocks of code are wrapped inside curly braces `{ }`. Python chose a cleaner visual rule: **every control-flow header ends with a colon `:`**, and every line belonging inside that block is **indented by 4 spaces**. The moment indentation returns to the left margin, the block is over.

```python
battery_percent = 18
if battery_percent < 20:
    print("Low battery!")       # Inside the `if` block (runs only when True)
    status = "critical"         # Also inside the `if` block
print("Finished checking.")     # Outside the `if` block (runs every time)
```

### 1.2 Decision Trees: `if`, `elif`, and `else`
When you have multiple mutually exclusive outcomes, Python checks `if` -> `elif` ("else if") -> `else` strictly **from top to bottom** and executes **at most ONE** branch—the first one whose condition is `True`:

```python
score = 82
if score >= 90:
    tier = "gold"
elif score >= 75:       # Checked ONLY if `score >= 90` was False
    tier = "silver"     # Matches! Python skips remaining `elif` and `else`
else:
    tier = "standard"
```
**Why order is everything:** Imagine putting `if score >= 50:` above `if score >= 90:`. A score of `95` is also `>= 50`, so it would match the first branch and never reach `"gold"`! Always write **safety rules and strictest thresholds first**.

### 1.3 Comparisons, `in` Membership & the Classic `or` Trap
- **Comparisons:** `==` (equal), `!=` (not equal), `>`, `>=`, `<`, `<=`.
- **Substring checks (`in`):** `"503" in "HTTP 503 error"` is `True`, whereas `"outage" in "API OUTAGE"` is `False` because Python compares exact letter casing. Normalizing once with `.lower()` solves this cleanly.
- **Boolean Logic:**
  - `A and B` is `True` only when **both** `A` and `B` are `True`.
  - `A or B` is `True` when **at least one** is `True`.
  - `not A` flips `True` <-> `False`.

**Classic `or` Trap:**
```python
# WRONG! Python sees `"outage"` alone as a non-empty truthy string -> ALWAYS True!
if "outage" or "503" in lower_ticket: ...

# RIGHT! Repeat `in lower_ticket` on every side:
if "outage" in lower_ticket or "503" in lower_ticket: ...
```

### 1.4 Repeating Work: `for` Loops vs. `while` Loops
- **`for` loops** are used when you know what sequence you are stepping through:
  - `range(1, 6)` generates `1, 2, 3, 4, 5` (remember: `stop` is always excluded).
  - `for outcome in step_outcomes:` steps through each item in a list directly.
- **`while` loops** are used when you want to keep repeating *as long as* a condition remains `True` (such as `while step < max_steps:`).
- **`break` and `continue`:** `break` exits the loop immediately, while `continue` skips the rest of the current pass and jumps back to the top of the loop. Always increment `step += 1` **before** any `continue`, otherwise `step` never increases and your `while` loop runs forever!

---

## Part 2: Agentic AI Concepts Explained Simply (With Examples & Output)

### 2.1 Why Production Agents Wrap LLMs in Deterministic Control Flow
A common misconception is that an AI agent asks an LLM to decide *everything*. In real engineering systems, calling an LLM for trivial routing wastes both money and latency (0.5–3 seconds per call), and leaving safety approvals solely to LLM judgment is risky.

Instead, production engineers combine **LLM reasoning** with **deterministic Python control flow**:
1. **Fast Intent Router (`if`/`elif`/`else`):** Obvious patterns (`"503"`, `"outage"`, `"invoice"`) route directly in microseconds.
2. **3-Tier Autonomy & Confidence Ladder:**
   - `confidence >= 0.85` -> `"execute"` automatically
   - `0.50 <= confidence < 0.85` -> `"ask_clarification"` from the user
   - `confidence < 0.50` -> `"escalate"` to a human specialist
3. **Human Approval Gate:** Destructive actions (`delete_user`, `restart_service`, `refund`) require `user_approved=True` regardless of how confident the model is.
4. **Bounded Loops (`max_steps`):** Every agent loop has a hard `max_steps` ceiling so a stuck agent stops safely instead of burning infinite API credits.

### 2.2 Example 1: Intent Router + Confidence & Approval Gate
See how deterministic rules classify a ticket and check safety before running:

```python
ticket = "Refund duplicate charge on invoice #402"
text = ticket.lower()

if "503" in text or "outage" in text:
    route, confidence = "incident_response", 0.94
elif "refund" in text or "invoice" in text:
    route, confidence = "billing_ops", 0.88
else:
    route, confidence = "general_support", 0.60

is_destructive = True
user_approved = False

if is_destructive and not user_approved:
    decision = "await_approval"
elif confidence >= 0.85:
    decision = "execute"
else:
    decision = "escalate"

print(f"Route: {route} | Confidence: {confidence:.2f} | Decision: {decision}")
```
**Output:**
```text
Route: billing_ops | Confidence: 0.88 | Decision: await_approval
```

### 2.3 Example 2: Bounded Agent Loop Stopping Early on Resolution
Watch how `max_steps` caps the loop while `break` exits as soon as the issue resolves at Step 2:

```python
max_steps = 4
step = 0
resolved = False

while step < max_steps:
    step += 1
    print(f"[Step {step}/{max_steps}] Checking service...")
    if step == 2:
        resolved = True
        break

print(f"Resolved={resolved} after {step} steps")
```
**Output:**
```text
[Step 1/4] Checking service...
[Step 2/4] Checking service...
Resolved=True after 2 steps
```

---

## Practice: Run the Example & Exercise

All step-by-step code explanations, syntax notes, and worked examples are documented directly inside the Python files:

```bash
python module_01_python_agent_foundations/lessons/lesson_02_control_flow_and_agent_routing/example_02.py
python module_01_python_agent_foundations/lessons/lesson_02_control_flow_and_agent_routing/exercise_02.py
```

---

## Common Pitfalls

1. **Writing `=` instead of `==`:** `if step = 2:` is a `SyntaxError`; comparisons always use `==`.
2. **Writing `"a" or "b" in text`:** Always repeat `in text` on every side.
3. **Infinite `while` loop:** Placing `step += 1` *after* `continue` (or forgetting it) traps the loop forever.
4. **Wrong `elif` ordering:** Safety/destructive checks must come before confidence checks.

### Quick Check Questions
1. Why is `"503" or "down" in text` a bug, and how do you fix it? *(Answer: `"503"` alone is truthy so it's always `True`; write `"503" in text or "down" in text`.)*
2. What numbers does `range(1, 6)` generate? *(Answer: `1, 2, 3, 4, 5` — `6` is excluded.)*
3. Why must `step += 1` appear *before* `continue` inside a `while` loop? *(Answer: Otherwise `continue` skips the increment and causes an infinite loop.)*
4. Why does `decide_action(0.95, True, False)` return `"await_approval"`? *(Answer: Destructive actions without `user_approved=True` must pause regardless of confidence.)*
