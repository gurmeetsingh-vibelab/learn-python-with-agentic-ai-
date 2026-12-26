# Lesson 12: Truthiness & `None` Checks (`bool()`, Truthy/Falsy, `is None`, `is not None`)

- **Lesson Goal:** Understand which values Python treats as `True` or `False`, spot the whitespace trap (`"   "`), and check for missing values safely using `is None` and `is not None`.
- **Estimated Time:** 15–20 minutes
- **Prerequisites:** Module 01 (`bool`, `None`, `int`, `float`) and Module 02 (`.strip()`, f-strings), plus Lesson 11 (`==`, `!=`).

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Snippet |
| :--- | :--- | :--- | :--- |
| Truthiness | Whether Python treats *any* value as `True` or `False` | Treating an empty wallet as "no money" (`False`) | `bool(ticket)` |
| Falsy | Values Python converts to `False`: `""`, `0`, `0.0`, `None`, `False` | Zero balance, blank form, or missing receipt | `bool("")` -> `False` |
| Truthy | Almost everything else: non-empty strings, non-zero numbers, `True` | Any non-zero bill or form with typing inside | `bool("hi")` -> `True` |
| `bool(x)` | Built-in function that reveals whether `x` is truthy or falsy | Turning on a light switch to test if it's on | `bool(0)` -> `False` |
| `None` | Python's special marker meaning "no value / missing" | Leaving a field blank on purpose ("N/A") | `last_error = None` |
| `is` / `is not` | Checks whether two names point to the exact same object | Checking if two keys are literally the same physical key | `last_error is None` |
| `is None` | Idiomatic check for "this value is missing" | Asking "is the error box literally empty (`None`)?" | `err is None` |
| `is not None` | Idiomatic check for "this value was provided" | Asking "did the agent actually return an error?" | `err is not None` |
| Whitespace trap | `"   "` looks empty to humans, but has 3 space characters so it is **truthy** | A form filled with invisible ink spaces | `bool("   ")` -> `True` |
| Missing vs Zero | `None` means "unknown/not recorded"; `0` means "counted zero" | Not checking your bank account vs having \$0 | `0 is None` -> `False` |

---

## Part 1: Core Python — Step by Step

### 1. The Five Falsy Values You Know So Far

In Modules 01–03, memorize these falsy values: `False`, `None`, `0`, `0.0`, and `""` (empty string). Everything else you know so far is **truthy**!

```python
print(bool(""))
print(bool("hello"))
print(bool(0))
print(bool(1))
print(bool(0.0))
print(bool(None))
```

Output:
```text
False
True
False
True
False
False
```

### 2. The Whitespace Trap (`""` vs `"   "`)

A string with spaces inside is **not empty** — its length is greater than `0`, so Python calls it truthy!

```python
blank = "   "
print(len(blank))
print(bool(blank))
print(bool(blank.strip()))
```

Output:
```text
3
True
False
```

Always call `.strip()` *before* checking whether user text is blank!

### 3. `is None` vs `is not None` vs `==`

Use `is None` and `is not None` for `None`. Never confuse `None` with `0` or `""` or `False`:

```python
last_error = None
errors_seen = 0
print(last_error is None)
print(last_error is not None)
print(errors_seen is None)
print(errors_seen == False)
```

Output:
```text
True
False
False
True
```

Notice that `0 == False` is `True` in Python because `bool` is built on top of `int`, whereas `0 is None` is `False` and `0 is False` is `False`. Using `is None` keeps your intent unmistakable!

---

## Part 2: Agentic AI Connection

Real AI agents constantly deal with **optional fields** and **noisy input**:

- **Blank ticket guard:** A customer accidentally hits Send with `"   "`. If you only check `bool(ticket)`, your agent wastes an LLM call replying to invisible spaces! Calling `bool(ticket.strip())` catches it instantly.
- **Did the tool succeed?** Tools often store `last_error = None` when everything works and an error message string when something breaks. Checking `last_error is None` cleanly separates success from failure.
- **Zero cost is not missing cost:** `cost = 0.0` means a local check ran for free. `cost = None` means the API never reported usage! Using `is None` stops you from treating free runs as broken runs.

```python
last_error = None
cost_usd = 0.0
print("tool_ok:", last_error is None)
print("cost_recorded:", cost_usd is not None)
print("cost_is_truthy:", bool(cost_usd))
```

Output:
```text
tool_ok: True
cost_recorded: True
cost_is_truthy: False
```

---

## Part 3: Line-by-Line Walkthrough of `example_12.py`

1. **Lines 5–11:** Defines test values representing both healthy and blank states: `""`, `"   "`, `"Invoice #402 missing PDF"`, `0`, `0.0`, `None`, and `"Timed out after 10s"`.
2. **Lines 14–21:** Prints `bool(...)` for each value. Highlights line 15 (`bool('   ')` -> `True`) right above line 16 (`bool('   '.strip())` -> `False`).
3. **Lines 25–29:** Stores `has_ticket_content = False` and `has_real_content = True` after stripping spaces.
4. **Lines 33–35:** Tests `is None` and `is not None`:
   - `run_succeeded` -> `True` (`last_error` is `None`).
   - `has_last_error` -> `False`.
   - `has_fallback` -> `True` (`fallback_note` is a string, not `None`).
5. **Lines 44–48:** Proves that `retry_budget = 0` is **falsy** (`bool(0)` is `False`) and even equals `False` with `==`, yet `retry_budget is None` is `False` and `retry_budget is False` is `False`.

---

## Part 4: Common Errors & How to Fix Them

### 1. Typing lowercase `none` instead of `None`
```text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
NameError: name 'none' is not defined. Did you mean: 'None'?
```
**Fix:** Python keywords `None`, `True`, and `False` always start with a capital letter.

### 2. Typing lowercase `true` or `false`
```text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
NameError: name 'true' is not defined. Did you mean: 'True'?
```
**Fix:** Capitalize `True` and `False`.

### 3. Calling `.strip()` on `None`
```text
Traceback (most recent call last):
  File "<string>", line 2, in <module>
AttributeError: 'NoneType' object has no attribute 'strip'
```
**Fix:** Make sure the value is a string (check `ticket is not None`) before calling string methods. (In Lesson 14 you will combine both safely on one line!)

### 4. Silent logic bug: forgetting `.strip()` on whitespace
`bool("   ")` silently returns `True`, so blank tickets slip through.
**Fix:** Check `bool(ticket.strip())`.

### 5. Silent logic bug: using truthiness instead of `is None` for numbers
If `error_count = 0`, checking `bool(error_count)` gives `False` — making it look like the count is missing!
**Fix:** Use `error_count is None` when asking "is it missing?"

---

## Part 5: Quick Check Quiz

1. What does `bool("   ")` return? How do you make it check for real characters?
2. List five falsy values taught so far in Modules 01–03.
3. Why should you write `last_error is None` instead of `last_error == None`?
4. Suppose `retries_used = 0`. What do `retries_used is None` and `bool(retries_used)` return?
5. What error happens if you run `None.strip()`?

<details>
<summary>Show Answers</summary>

1. `True` (it has 3 space characters). Use `bool("   ".strip())` -> `False`.
2. `False`, `None`, `0`, `0.0`, and `""`.
3. `is None` checks exact identity with the single `None` object — it's clearer, faster, and Python's standard style (PEP 8).
4. `retries_used is None` is `False`; `bool(retries_used)` is `False`.
5. `AttributeError: 'NoneType' object has no attribute 'strip'`.

</details>

### Mini Extension Challenge
Add two variables to a copy of `example_12.py`: `customer_id = "   \t\n  "` and `latency_ms = 0.0`. Print `bool(customer_id)`, `bool(customer_id.strip())`, `latency_ms is None`, and `bool(latency_ms)`. Confirm that `\t` and `\n` are also removed by `.strip()`!

---

## Run Commands

```bash
python3 module_03_decisions_and_routing/lessons/lesson_12_truthiness_and_none_checks/example_12.py
python3 module_03_decisions_and_routing/lessons/lesson_12_truthiness_and_none_checks/exercise_12.py
python3 module_03_decisions_and_routing/lessons/lesson_12_truthiness_and_none_checks/solution_12.py
```
