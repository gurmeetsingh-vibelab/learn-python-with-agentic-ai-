# Lesson 15: Safety Gates & Nested Decisions

- **Lesson Goal:** Structure multi-step rules cleanly using nested `if` vs flat `elif`, enforce safety-first rule ordering with a 3-tier autonomy ladder, and write compact conditional expressions (`a if cond else b`).
- **Estimated Time:** 20–25 minutes
- **Prerequisites:** Lessons 11–14 (comparisons, `in`, truthiness, `is None`, `if`/`elif`/`else`, `and`/`or`/`not`).

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Snippet |
| :--- | :--- | :--- | :--- |
| Nested `if` | An `if` statement placed *inside* another `if` block (8 spaces deep) | Opening a lobby door, then checking a second locked door inside | `if is_high_risk:\n    if has_approval:` |
| Flat `elif` | Combining rules into a single top-to-bottom chain (4 spaces deep) | A numbered airport security checklist you read straight down | `elif is_high_risk and not has_approval:` |
| Conditional expression (ternary) | One-line `value_if_true if condition else value_if_false` | Quick either/or sticker: "VIP" if paid else "Guest" | `"high" if score >= 80 else "normal"` |
| Safety gate | A mandatory check that blocks risky actions until approval is confirmed | A pilot's pre-flight checklist before takeoff | `elif is_high_risk and not has_approval:` |
| Safety-first ordering | Putting blank checks, errors, and risky-action blocks **above** happy paths | Checking brakes *before* pressing the gas pedal | check `not clean_ticket` first |
| Autonomy ladder | 3-tier agent action policy: `execute`, `ask_clarification`, `escalate` | Green (go), Yellow (ask), Red (call a human!) | `decision = "escalate"` |
| Human approval gate | Requiring `has_approval == True` before destructive or costly actions | Manager key needed for refunds over \$100 | `if refund > 100 and not has_approval:` |

---

## Part 1: Core Python — Step by Step

### 1. Nested `if` (Second Check Inside a First Check)

Inside the outer `if` (4 spaces), a nested `if` indents one level deeper (**8 spaces**):

```python
is_high_risk = True
has_approval = False
if is_high_risk:
    if has_approval:
        print("execute")
    else:
        print("escalate")
else:
    print("execute")
```

Output:
```text
escalate
```

### 2. Flat `elif` (Easier to Read as Rules Grow!)

Deeply nested `if` blocks quickly turn into a hard-to-read staircase. Flattening with `and` keeps every rule at 4 spaces:

```python
is_high_risk = True
has_approval = False
if is_high_risk and not has_approval:
    print("escalate")
else:
    print("execute")
```

Output:
```text
escalate
```

Rule of thumb: **use nested `if` when one outer gate has 2–3 sub-choices**, and **flatten to `elif` whenever rules pile up**!

### 3. Conditional Expression (Ternary)

When you just need to pick between **two short values**, a ternary keeps it readable on one line:

```python
score = 88
priority = "high" if score >= 80 else "normal"
print(priority)
```

Output:
```text
high
```

Always read it aloud from the middle: *give `"high"` if `score >= 80`, otherwise give `"normal"`.*

---

## Part 2: Agentic AI Connection

Production AI agents should **never** blindly run every tool call! They climb a **3-tier autonomy ladder** guarded by **safety-first ordering**:

1. **Blank or ambiguous?** → `ask_clarification`
2. **Tool/system error (`last_error is not None`)?** → `escalate`
3. **High-risk action (`"delete"`, `"drop"`, refund `> $100`) without approval?** → `escalate`
4. **Low confidence (`< 0.70`)?** → `ask_clarification`
5. **All safety gates passed!** → `execute`

Notice the golden rule: **`execute` is always the `else` fallback at the very bottom**, *never* the first `if`!

```python
ticket = "delete production db"
has_approval = False
if "delete" in ticket and not has_approval:
    print("escalate")
else:
    print("execute")
```

Output:
```text
escalate
```

---

## Part 3: Line-by-Line Walkthrough of `example_15.py`

1. **Lines 4–13:** Sets up a `$250.00` duplicate-invoice refund ticket (`confidence = 0.88`, `has_approval = False`, `last_error = None`) and normalizes `clean_ticket` / `clean_tier`.
2. **Lines 16–18:** Uses two ternaries (`priority = "high"`, `approval_label = "pending"`) and computes `is_high_risk` (`True`, because `250.0 > 100.0`).
3. **Lines 27–37 (nested `if` gate):** Outer `if is_high_risk:` is `True`. Inside it, `if has_approval:` is `False`, so the inner `else:` runs (at 8 spaces!) and sets `nested_action = "escalate"`.
4. **Lines 46–61 (flat safety-first ladder):**
   - `if not clean_ticket:` → `False`
   - `elif last_error is not None:` → `False`
   - `elif is_high_risk and (not has_approval):` → **`True`!** Sets `decision = "escalate"`.
   - The `confidence < 0.70` and `else:` (`execute`) branches are skipped completely.

---

## Part 4: Common Errors & How to Fix Them

### 1. Forgetting `else` in a conditional expression (ternary)
```text
    label = "high" if score >= 80
            ^^^^^^^^^^^^^^^^^^^^^
SyntaxError: expected 'else' after 'if' expression
```
**Fix:** A ternary expression must always return a value in both cases: `"high" if score >= 80 else "normal"`.

### 2. Missing the second indentation level in a nested `if`
```text
    print("page")
    ^^^^^
IndentationError: expected an indented block after 'if' statement on line 4
```
**Fix:** Every inner `if` needs **+4 more spaces** (8 spaces total for the first nesting level).

### 3. Silent logic bug: happy-path `execute` placed before the safety gate
```python
if confidence >= 0.80:
    decision = "execute"      # BUG! Runs even for "delete database"!
elif "delete" in ticket:
    decision = "escalate"
```
**Fix:** Put safety gates (`not clean_ticket`, `last_error is not None`, `is_high_risk and not has_approval`) **above** `execute`!

### 4. Misaligned `else` attached to the wrong `if`
If you accidentally align an `else:` at 0 spaces instead of 4 spaces, it pairs with the **outer** `if` instead of the **inner** `if` — completely changing the logic with zero error message!
**Fix:** Double-check the vertical column of every `if` / `else` pair, or flatten to `elif`!

---

## Part 5: Quick Check Quiz

1. How many spaces deep is the body of an `if` nested inside another `if`?
2. Write a ternary that sets `tier_tag` to `"paid"` if `clean_tier != "free"` else `"free"`.
3. Why should `execute` be placed in the final `else:` instead of the first `if`?
4. What error does `x = "yes" if ok` raise?
5. What are the 3 tiers of the autonomy ladder in this lesson?

<details>
<summary>Show Answers</summary>

1. 8 spaces (4 for the outer block + 4 for the inner block).
2. `tier_tag = "paid" if clean_tier != "free" else "free"`.
3. Safety-first ordering guarantees blank inputs, errors, and unapproved high-risk actions are always caught *before* the agent acts.
4. `SyntaxError: expected 'else' after 'if' expression`.
5. `execute`, `ask_clarification`, and `escalate`.

</details>

### Mini Extension Challenge
Copy `example_15.py` and flip `has_approval = True`. Run it and watch both the nested `if` gate and the flat 3-tier ladder move to `execute`. Next, set `last_error = "Stripe 503"` and verify it still escalates *even with* `has_approval = True`!

---

## Run Commands

```bash
python3 module_03_decisions_and_routing/lessons/lesson_15_safety_gates_and_nested_decisions/example_15.py
python3 module_03_decisions_and_routing/lessons/lesson_15_safety_gates_and_nested_decisions/exercise_15.py
python3 module_03_decisions_and_routing/lessons/lesson_15_safety_gates_and_nested_decisions/solution_15.py
```
