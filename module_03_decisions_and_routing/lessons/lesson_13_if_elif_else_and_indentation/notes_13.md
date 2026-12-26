# Lesson 13: `if`, `elif`, `else` & Indentation

- **Lesson Goal:** Make Python choose between different code paths using `if`, `elif`, and `else`, master colons `:` and 4-space indentation, and order branches carefully from top to bottom.
- **Estimated Time:** 20–25 minutes
- **Prerequisites:** Lessons 11–12 (comparisons, `in`, truthiness, `is None`).

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Snippet |
| :--- | :--- | :--- | :--- |
| `if` | Runs an indented block *only* when its condition is truthy | "If it rains, bring an umbrella" | `if "503" in text:` |
| `elif` | Short for "else if" — checked only when every earlier branch was `False` | "...otherwise if it's sunny, bring sunglasses" | `elif "invoice" in text:` |
| `else` | Catch-all fallback that runs when *no* earlier `if`/`elif` matched | "...otherwise just wear a light jacket" | `else:` |
| Colon `:` | Punctuation that ends an `if`/`elif`/`else` header and starts a block | The arrow on a flowchart saying "go inside here" | `if score >= 80:` |
| Indentation | Leading spaces (4 spaces standard) showing which lines belong inside a block | Bullet points indented underneath a heading | `    intent = "outage"` |
| Block | One or more consecutive lines indented at the same level | A grouped checklist under one rule | two lines at 4 spaces |
| Branch ordering | Python checks `if`/`elif` top to bottom and stops at the **first** match | A mail sorter checking "URGENT" stamp before "Standard" | check `>= 0.90` before `>= 0.50` |
| Deterministic router | Rule-based `if`/`elif`/`else` traffic cop that always gives the same route | Airport signs directing passengers to Gate A/B/C | `"503"` -> `"outage"` |
| `IndentationError` | Python error when spaces do not line up into valid blocks | Misaligned outline that Python refuses to guess | forgetting 4 spaces after `:` |

---

## Part 1: Core Python — Step by Step

### 1. One-Way Decision (`if`)

```python
ticket = "503 outage"
if "503" in ticket:
    print("Alert: outage detected!")
print("Check complete.")
```

Output:
```text
Alert: outage detected!
Check complete.
```

The indented line only runs when `"503" in ticket` is `True`. `print("Check complete.")` is back at 0 spaces, so it **always** runs.

### 2. Two-Way Decision (`if` / `else`)

```python
confidence = 0.62
if confidence >= 0.80:
    print("Auto-handle")
else:
    print("Ask for review")
```

Output:
```text
Ask for review
```

### 3. Multi-Way Decision (`if` / `elif` / `else`)

Python checks branches **from top to bottom** and runs **at most one** branch:

```python
ticket = "invoice failed with 503"
if "503" in ticket:
    print("outage")
elif "invoice" in ticket:
    print("billing")
else:
    print("general")
```

Output:
```text
outage
```

Even though `"invoice"` is ALSO in the ticket, Python matched `"503"` first and skipped every remaining `elif` and `else`. That's why **most urgent / most specific rules go first!**

### 4. Why Branch Order Breaks Thresholds

If you put the broader condition first, the narrower one becomes **unreachable**:

```python
score = 95
if score >= 50:
    print("Pass")
elif score >= 90:
    print("Honor roll")
```

Output:
```text
Pass
```

Because `95 >= 50` is already `True`, `"Honor roll"` never runs! Always check `>= 90` **before** `>= 50`.

---

## Part 2: Agentic AI Connection

Modern agent systems use **fast deterministic routers** (`if`/`elif`/`else`) in front of LLMs:

- **Cost & speed:** Checking `"503"` or `"invoice"` takes microseconds and costs \$0.00.
- **Urgent-first safety:** Putting `"outage"` above `"billing"` guarantees a site-down ticket mentioning an invoice still wakes up `on-call-sre` in 15 minutes instead of waiting 2 hours in `billing-team`.
- **Predictability:** The same ticket always gets the same queue — easy to audit and test!

```python
ticket = "billing page shows 503".lower()
if "503" in ticket:
    queue = "on-call-sre"
elif "billing" in ticket:
    queue = "billing-team"
else:
    queue = "general-inbox"
print(f"Queue: {queue}")
```

Output:
```text
Queue: on-call-sre
```

---

## Part 3: Line-by-Line Walkthrough of `example_13.py`

1. **Lines 4–7:** Defines `raw_ticket` (`"  API returned 503 during checkout  "`) and `confidence` (`0.91`), then creates `clean_ticket` with `.strip().lower()`.
2. **Lines 13–14 (simple `if`):** Checks `len(clean_ticket) == 0`. It is `False`, so the warning is skipped.
3. **Lines 17–20 (`if`/`else`):** `0.91 >= 0.80` is `True`, so `confidence_status` becomes `"high"`.
4. **Lines 26–43 (intent router):** Checks `"503"` -> `"outage"` -> `"invoice"` -> `"refund"` -> `"password"` -> `else`. `"503"` matches on line 26, setting `intent = "outage"` and `queue = "on-call-sre"`. Both lines are indented 4 spaces so they run together as one block.
5. **Lines 49–54 (branch ordering):** Checks `confidence >= 0.90` *before* `>= 0.70`, so `0.91` properly lands in `"auto-trusted"`.
6. **Lines 59–64 (SLA lookup):** Uses `intent == "outage"` to set `sla_minutes = 15`.

---

## Part 4: Common Errors & How to Fix Them

### 1. Forgetting the colon `:`
```text
    if score >= 80
                  ^
SyntaxError: expected ':'
```
**Fix:** Add `:` at the end of every `if`, `elif`, and `else` line.

### 2. Forgetting to indent the block inside `if`
```text
    print("high")
    ^^^^^
IndentationError: expected an indented block after 'if' statement on line 2
```
**Fix:** Indent every line inside the branch by **4 spaces**.

### 3. Inconsistent indentation inside the same block
```text
    print("b")
              ^
IndentationError: unindent does not match any outer indentation level
```
**Fix:** Use **4 spaces per level** consistently — never mix 2 spaces, 3 spaces, or tabs.

### 4. Writing `=` instead of `==` after `if`
```text
    if x = 1:
       ^^^^^
SyntaxError: invalid syntax. Maybe you meant '==' or ':=' instead of '='?
```
**Fix:** Use `if x == 1:`.

### 5. Silent logic bug: putting broad condition before specific condition
Checking `confidence >= 0.50` before `confidence >= 0.90` traps `0.95` in the lower band with zero error messages.
**Fix:** Order numeric thresholds from **strictest to broadest** (or lowest to highest when using `<`).

---

## Part 5: Quick Check Quiz

1. How many branches of an `if` / `elif` / `else` chain can run during one execution?
2. What punctuation character must end every `if`, `elif`, and `else` header?
3. How many spaces is the standard Python indentation per block level?
4. If `ticket = "invoice outage"`, which branch wins when `"outage"` is checked before `"invoice"`?
5. Why is `if score >= 50:` followed by `elif score >= 90:` a bug?

<details>
<summary>Show Answers</summary>

1. At most one — Python stops at the first matching branch.
2. A colon (`:`).
3. 4 spaces.
4. `"outage"` wins because Python checks top to bottom and stops at the first `True` condition.
5. Any score `>= 90` is also `>= 50`, so the `elif score >= 90:` branch can never run.

</details>

### Mini Extension Challenge
Copy `example_13.py` and add an `elif "security" in clean_ticket:` branch *above* `"invoice"` that sets `intent = "security"`, `queue = "security-ops"`, and `sla_minutes = 10`. Test with `raw_ticket = "SECURITY: leaked invoice link"`.

---

## Run Commands

```bash
python3 module_03_decisions_and_routing/lessons/lesson_13_if_elif_else_and_indentation/example_13.py
python3 module_03_decisions_and_routing/lessons/lesson_13_if_elif_else_and_indentation/exercise_13.py
python3 module_03_decisions_and_routing/lessons/lesson_13_if_elif_else_and_indentation/solution_13.py
```
