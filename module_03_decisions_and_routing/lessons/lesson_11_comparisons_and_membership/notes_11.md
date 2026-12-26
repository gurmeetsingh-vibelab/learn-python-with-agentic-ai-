# Lesson 11: Comparisons & Membership (`==`, `!=`, `<`, `<=`, `>`, `>=`, `in`, `not in`)

- **Lesson Goal:** Turn facts about numbers and text into `True` / `False` signals using comparison and membership operators, and avoid case-sensitivity traps.
- **Estimated Time:** 15–20 minutes
- **Prerequisites:** Module 01 (variables, numbers, `bool`) and Module 02 (strings, `.strip()`, `.lower()`, f-strings).

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Snippet |
| :--- | :--- | :--- | :--- |
| `=` (assignment) | Stores a value inside a variable name | Putting a label on a storage box | `tier = "pro"` |
| `==` (equal to) | Asks whether two values are the same (`True` or `False`) | Checking if two receipts match | `tier == "pro"` |
| `!=` (not equal) | Asks whether two values are different | Checking if the card is *not* expired | `tier != "free"` |
| `<` / `<=` | Less than / less than or equal to | Checking if luggage is under the weight limit | `retry_count < 3` |
| `>` / `>=` | Greater than / greater than or equal to | Checking if you meet the minimum height | `confidence >= 0.80` |
| `in` (membership) | Asks whether a substring appears inside a string | Scanning an email for the word `"invoice"` | `"503" in text` |
| `not in` | Asks whether a substring is absent from a string | Confirming a message does *not* mention `"refund"` | `"refund" not in text` |
| Case-sensitive | Uppercase (`"O"`) and lowercase (`"o"`) count as different characters | A strict password that rejects `"Outage"` for `"outage"` | `"outage" in "OUTAGE"` -> `False` |
| Threshold | A cutoff number that flips a decision from `False` to `True` | Passing grade of 80% on an exam | `score >= 80` |
| Signal (Agentic AI) | A clean `True`/`False` fact extracted from a ticket or metric | Smoke detector ringing `True` or staying quiet `False` | `has_503 = "503" in clean` |

---

## Part 1: Core Python — Step by Step

Every comparison or membership expression produces a **boolean** (`bool`): either `True` or `False`.

### 1. Equality (`==`) and Inequality (`!=`)

Use **two** equals signs `==` to compare. A single `=` *stores* a value.

```python
tier = "enterprise"
print(tier == "enterprise")
print(tier == "free")
print(tier != "free")
```

Output:
```text
True
False
True
```

### 2. Ordering Comparisons (`<`, `<=`, `>`, `>=`)

Watch the difference between **strict** (`<`, `>`) and **inclusive** (`<=`, `>=`):

```python
tokens = 500
limit = 500
print(tokens < limit)
print(tokens <= limit)
print(tokens > limit)
print(tokens >= limit)
```

Output:
```text
False
True
False
True
```

Because `500` equals `500`, `tokens < limit` is `False`, while `tokens <= limit` is `True`.

### 3. Membership (`in` and `not in`)

Use `in` to ask whether a smaller string appears anywhere inside a larger string:

```python
ticket = "payment failed with error 503"
print("503" in ticket)
print("invoice" in ticket)
print("invoice" not in ticket)
```

Output:
```text
True
False
True
```

### 4. Normalize First to Beat Case-Sensitivity

In Python, `"Outage"` and `"outage"` are **not** the same text. Always call `.lower()` before checking keywords:

```python
raw = "  OUTAGE in API  "
clean = raw.strip().lower()
print("outage" in raw)
print("outage" in clean)
```

Output:
```text
False
True
```

---

## Part 2: Agentic AI Connection

Before an AI agent calls an expensive LLM or touches a production system, engineers run fast, free **deterministic checks**:

- **Error-code spotting:** `"503" in clean_ticket` detects a service outage in microseconds with zero API cost.
- **Topic tagging:** `"invoice" in clean_ticket` flags billing tickets before choosing a prompt or tool.
- **Confidence gates:** `confidence >= 0.80` decides whether the agent's classification is trustworthy.
- **Cost & retry guardrails:** `token_count <= max_tokens` and `retry_count < 3` keep agents from overspending or looping forever.

```python
ticket = "URGENT: Invoice PDF shows 503 error".lower()
confidence = 0.85
print("has_invoice:", "invoice" in ticket)
print("has_503:", "503" in ticket)
print("confident:", confidence >= 0.80)
```

Output:
```text
has_invoice: True
has_503: True
confident: True
```

---

## Part 3: Line-by-Line Walkthrough of `example_11.py`

1. **Lines 5–11 (`raw_ticket` through `retry_count`):** Sets up one realistic support ticket plus its tier, model confidence, token budget, and retry count.
2. **Lines 14–15 (`clean_ticket`, `clean_tier`):** Chains `.strip().lower()` on both strings so leading/trailing spaces and capital letters cannot fool our checks.
   - `clean_ticket` becomes `"urgent: http 503 outage on checkout api!"`.
   - `clean_tier` becomes `"enterprise"`.
3. **Lines 24–28 (membership checks):**
   - `raw_has_outage = "outage" in raw_ticket` -> `False` because the raw text has capital `"Outage"`.
   - `clean_has_outage = "outage" in clean_ticket` -> `True` after lowercasing!
   - `has_503 = "503" in clean_ticket` -> `True`.
   - `has_invoice = "invoice" in clean_ticket` -> `False`.
   - `no_refund_mention = "refund" not in clean_ticket` -> `True`.
4. **Lines 39–40 (equality checks):**
   - `is_enterprise = clean_tier == "enterprise"` -> `True`.
   - `is_not_free = clean_tier != "free"` -> `True`.
5. **Lines 48–51 (numeric thresholds):**
   - `is_confident = 0.84 >= 0.80` -> `True`.
   - `within_budget = 412 <= 500` -> `True`.
   - `over_budget = 412 > 500` -> `False`.
   - `retries_left = 2 < 3` -> `True`.

---

## Part 4: Common Errors & How to Fix Them

### 1. Using `=` instead of `==` in a check
```text
    if x = 1:
       ^^^^^
SyntaxError: invalid syntax. Maybe you meant '==' or ':=' instead of '='?
```
**Fix:** Use `==` to compare values (`x == 1`). Reserve `=` for assigning variables.

### 2. Comparing a string number to an integer
```text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
TypeError: '<' not supported between instances of 'str' and 'int'
```
**Fix:** `"503"` is text, not a number. Cast first with `int("503") < 600`.

### 3. Searching for an integer inside a string with `in`
```text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
TypeError: 'in <string>' requires string as left operand, not int
```
**Fix:** Quote the code as a string: `"503" in "HTTP 503 outage"`.

### 4. Silent logic bug: forgetting `.lower()`
`"outage" in "OUTAGE detected"` produces no error — it silently returns `False`!
**Fix:** Always normalize text once with `.strip().lower()` and check against lowercase keywords.

---

## Part 5: Quick Check Quiz

1. What is the difference between `status = "ok"` and `status == "ok"`?
2. What does `500 < 500` evaluate to? What about `500 <= 500`?
3. What does `"Invoice" in "invoice missing"` return, and how do you fix it?
4. Why does `503 in "Error 503"` crash with a `TypeError`?
5. What does `"refund" not in "billing invoice 503"` evaluate to?

<details>
<summary>Show Answers</summary>

1. `=` assigns `"ok"` to `status`; `==` compares `status` to `"ok"` and returns `True` or `False`.
2. `500 < 500` is `False`; `500 <= 500` is `True`.
3. `False` (case-sensitive). Lowercase both sides: `"invoice" in "invoice missing".lower()`.
4. `in` on a string requires a `str` on the left side — use `"503" in "Error 503"`.
5. `True` (because `"refund"` does not appear in that text).

</details>

### Mini Extension Challenge
Add two new checks to `exercise_11.py` (or a scratch copy):
- `has_alert`: True if `"alert"` is in `clean_ticket`.
- `is_exact_max`: True if `token_count == max_tokens`.
Test what happens when you change `token_count` to `500`!

---

## Run Commands

```bash
python3 module_03_decisions_and_routing/lessons/lesson_11_comparisons_and_membership/example_11.py
python3 module_03_decisions_and_routing/lessons/lesson_11_comparisons_and_membership/exercise_11.py
python3 module_03_decisions_and_routing/lessons/lesson_11_comparisons_and_membership/solution_11.py
```
