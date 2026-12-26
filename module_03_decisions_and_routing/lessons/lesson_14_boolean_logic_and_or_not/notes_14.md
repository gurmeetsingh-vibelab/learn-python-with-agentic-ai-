# Lesson 14: Boolean Logic (`and`, `or`, `not`)

- **Lesson Goal:** Combine multiple conditions safely using `and`, `or`, and `not`, understand precedence and short-circuiting, and eliminate the classic `"outage" or "503" in text` bug forever.
- **Estimated Time:** 20–25 minutes
- **Prerequisites:** Lessons 11–13 (comparisons, `in`, truthiness, `is None`, `if`/`elif`/`else`).

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Snippet |
| :--- | :--- | :--- | :--- |
| `and` | True only when **both** sides are truthy | Door opens only with keycard **and** PIN | `is_vip and is_outage` |
| `or` | True when **at least one** side is truthy | Umbrella needed if raining **or** snowing | `"503" in t or "outage" in t` |
| `not` | Flips truthiness (`True` -> `False`, `False` -> `True`) | "Do not enter" flips "enter" | `not has_approval` |
| Precedence | The order Python evaluates operators: **`not` -> `and` -> `or`** | PEMDAS (`*` before `+`) for logic | `True or False and False` |
| Parentheses `(...)` | Override precedence and make complex rules easy to read | Putting brackets around `(2 + 3) * 4` | `(a or b) and c` |
| Short-circuiting | Python stops evaluating `and`/`or` as soon as the answer is known | Stopping a checklist the moment a required item fails | `err is not None and "503" in err` |
| The `or` trap | Writing `"a" or "b" in text`, which checks `bool("a")` (always `True`!) | Asking "is the word 'apple' true, OR is 'banana' in the bowl?" | Always repeat `in text`! |

---

## Part 1: Core Python — Step by Step

### 1. Truth Table for `and`, `or`, `not`

```python
print(True and True, True and False)
print(True or False, False or False)
print(not True, not False)
```

Output:
```text
True False
True False
False True
```

### 2. Operator Precedence (`not` → `and` → `or`)

`and` binds tighter than `or`, just like multiplication binds tighter than addition:

```python
print(True or False and False)
print((True or False) and False)
```

Output:
```text
True
False
```

Whenever you mix `and` and `or` in the same expression, **add parentheses** so future-you never has to guess!

### 3. Short-Circuiting Protects Against Crashes

With `and`, if the **left** side is `False`, Python skips the **right** side completely:

```python
last_error = None
has_503 = (last_error is not None) and ("503" in last_error)
print(has_503)
```

Output:
```text
False
```

Even though `"503" in None` would crash, Python stopped at `last_error is not None` (`False`) and never touched the right side!

### 4. The Classic `"outage" or "503" in text` Trap

Watch what happens when you forget to repeat `in text`:

```python
text = "how do i update my avatar?"
print("outage" or "503" in text)
print(("outage" in text) or ("503" in text))
```

Output:
```text
outage
False
```

Python read the first line as `("outage") or ("503" in text)`. Because `"outage"` is a non-empty string, it is **always truthy** — so `if "outage" or "503" in text:` fires on **every single ticket**, even avatar questions!

---

## Part 2: Agentic AI Connection

Real routing and policy rules combine several signals at once:

- **Escalation rule:** `(tier == "enterprise" or tier == "pro") and is_outage` — page on-call immediately.
- **Null-safe error check:** `last_error is not None and "timeout" in last_error.lower()` — never crashes when `last_error` is `None`.
- **Auto-execution gate:** `(not is_outage) and (confidence >= 0.80) and (estimated_cost <= 100.0)` — only execute automatically when *every* safety condition holds.

```python
tier = "enterprise"
is_outage = True
has_approval = False
print("page:", is_outage and (tier == "enterprise" or tier == "pro"))
print("can_run:", (not is_outage) and has_approval)
```

Output:
```text
page: True
can_run: False
```

---

## Part 3: Line-by-Line Walkthrough of `example_14.py`

1. **Lines 4–13:** Sets up an Enterprise checkout `503` ticket with `has_approval = False`, `last_error = None`, `confidence = 0.88`, `estimated_cost = 45.0`, and `max_auto_cost = 100.0`, then normalizes `clean_ticket` and `clean_tier`.
2. **Lines 19–22 (the `or` trap vs fix):** Prints `'outage'` for the broken expression and `True` (a real `bool`!) for `("outage" in clean_ticket) or ("503" in clean_ticket)`.
3. **Lines 26–27 (short-circuit guard):** Checks `last_error is not None` *first*, safely returning `False` without crashing on `None.lower()`.
4. **Lines 31–34 (precedence demo):** Shows `True or False and False` (`True`) vs `(True or False) and False` (`False`).
5. **Lines 37–43 (combined policy flags):**
   - `is_paid_tier` -> `True`
   - `needs_urgent_page` -> `True` (`is_outage` is `True` and `clean_tier == "enterprise"` is `True`)
   - `can_auto_execute` -> `False` (`not is_outage` is `False`)
   - `blocked_missing_approval` -> `False` (`45.0 > 100.0` is `False`)
6. **Lines 54–63 (flat decision chain):** Evaluates `needs_urgent_page` first and prints `Final Decision: page_oncall`.

---

## Part 4: Common Errors & How to Fix Them

### 1. The `"outage" or "503" in text` logic bug
Zero error message — Python silently evaluates `bool("outage")` as `True` and treats *every* ticket as an outage!
**Fix:** Repeat `in clean_ticket` on both sides: `("outage" in clean_ticket) or ("503" in clean_ticket)`.

### 2. Checking `in last_error` before `last_error is not None`
```text
Traceback (most recent call last):
  File "<string>", line 2, in <module>
TypeError: argument of type 'NoneType' is not iterable
```
**Fix:** Put the `None` guard on the **left** side of `and`: `(last_error is not None) and ("timeout" in last_error)`.

### 3. Using `&&`, `||`, or `!` (from JavaScript / C / Java)
```text
    print(a && b)
             ^
SyntaxError: invalid syntax
```
```text
    print(a || b)
             ^
SyntaxError: invalid syntax
```
```text
    print(!a)
          ^
SyntaxError: invalid syntax
```
**Fix:** Python uses English words: `and`, `or`, and `not`.

### 4. Precedence trap without parentheses
`is_vip or is_enterprise and is_outage` reads like `(is_vip or is_enterprise) and is_outage`, but Python runs `is_vip or (is_enterprise and is_outage)`! A VIP asking a trivial question accidentally pages on-call!
**Fix:** Always wrap `or` groups in parentheses when combining with `and`.

---

## Part 5: Quick Check Quiz

1. What is Python's evaluation order between `and`, `or`, and `not`?
2. Why does `if "billing" or "invoice" in ticket:` always run, even when `ticket = "hello"`?
3. Rewrite `last_error = None; "503" in last_error and last_error is not None` so it never crashes.
4. What does `False and (1 / 0)` return in Python, and why?
5. What Python keywords replace `&&`, `||`, and `!`?

<details>
<summary>Show Answers</summary>

1. `not` first, then `and`, then `or`.
2. Python parses it as `("billing") or ("invoice" in ticket)`, and `"billing"` is a non-empty (always truthy) string.
3. `(last_error is not None) and ("503" in last_error)`.
4. `False` — because `and` short-circuits when the left side is `False`, Python never runs `1 / 0`.
5. `and`, `or`, and `not`.

</details>

### Mini Extension Challenge
In a copy of `example_14.py`, set `last_error = "Gateway TIMEOUT after 30s"` and change the ticket to `"Dashboard looks slow"`. Run it and watch `is_timeout_error` flip to `True` and `needs_urgent_page` stay `False` (because `is_outage` is `False`).

---

## Run Commands

```bash
python3 module_03_decisions_and_routing/lessons/lesson_14_boolean_logic_and_or_not/example_14.py
python3 module_03_decisions_and_routing/lessons/lesson_14_boolean_logic_and_or_not/exercise_14.py
python3 module_03_decisions_and_routing/lessons/lesson_14_boolean_logic_and_or_not/solution_14.py
```
