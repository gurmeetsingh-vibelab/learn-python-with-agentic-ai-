# Lesson 40: Unit Testing with `unittest`

**Lesson Goal:** Write repeatable, automated unit tests using Python's built-in `unittest` module (`TestCase`, `setUp`, `assertEqual`, `assertTrue`/`assertFalse`, `assertIn`, `assertRaises`) to protect agent routing, sandboxing, and `max_steps` limits.  
**Estimated Time:** 25–30 minutes  
**Prerequisites:** Modules 01–07 (functions, exceptions, `pathlib.Path`, `tempfile`, Lesson 38 `assert`)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| **Unit test** | A small automated check proving one function behaves right. | Testing one smoke detector before inspecting the whole building. | `def test_route_ticket_incident(self):` |
| **Regression test** | A test keeping an already-fixed bug from ever coming back. | Locking a gate so the same raccoon cannot sneak back in. | `self.assertRaises(ValueError)` |
| `assert` | Plain Python check that raises `AssertionError` if `False`. | A quick courtroom objection: "That can't be true!" | `assert route_ticket("503") == "incident"` |
| `unittest.TestCase` | Built-in test container bundling tests and `assert*` helpers. | A clipboard holding a checklist of inspections. | `class TestAgentSafety(unittest.TestCase):` |
| `setUp(self)` | Hook that runs fresh *before* every `test_*` method. | Resetting a kitchen counter clean before each recipe. | `self.root = Path(self.tmp_dir.name)` |
| `self.addCleanup(fn)` | Registers cleanup to run after each test even if it fails. | Scheduling a dishwasher run when cooking ends. | `self.addCleanup(self.tmp_dir.cleanup)` |
| `assertEqual(a, b)` | Fails with a diff if `a != b`. | Comparing expected receipt total vs. printed total. | `self.assertEqual(result["steps_run"], 3)` |
| `assertTrue` / `assertFalse` | Checks that a condition is truthy / falsy. | Checking a green/red indicator light. | `self.assertTrue(result["truncated"])` |
| `assertIn(item, box)` | Checks membership (`item in box`). | Confirming `"app.log"` appears in the path. | `self.assertIn("s3", result["executed"])` |
| `assertRaises(Err)` | Passes *only if* the code inside raises `Err`. | Testing that an alarm sounds when you pull the handle. | `with self.assertRaises(ValueError):` |
| `python3 -m unittest -v` | Runs tests and prints every test name + `ok`/`FAIL`. | Running the full pre-flight checklist out loud. | `python3 -m unittest -v example_40.py` |

---

## Part 1: Core Python — Step by Step

### 1.1 Starting with Plain `assert`
```python
assert 2 + 2 == 4
assert route_ticket("503 outage") == "incident", "Expected incident route"
```
Plain `assert` is great for quick sanity checks, but it stops at the **first** failure and gives limited context. `unittest` runs *every* test, reports exact diffs, and isolates setup/cleanup.

### 1.2 Minimal `unittest.TestCase` Class Syntax

> **Zero-Forward-Reference Note:** Full OOP (classes, `__init__`, inheritance) is covered in Module 09. For `unittest`, you only need 3 simple rules:
> 1. Put tests inside `class TestSomething(unittest.TestCase):`.
> 2. Name every test method starting with **`test_`** and make its first parameter **`self`**.
> 3. Call assertions via **`self.assertEqual(...)`**, **`self.assertTrue(...)`**, **`self.assertIn(...)`**, etc.

```python
import unittest

class TestQuickMath(unittest.TestCase):
    def test_addition(self):
        self.assertEqual(2 + 2, 4)

if __name__ == "__main__":
    unittest.main(verbosity=2)
```
Output:
```text
test_addition (__main__.TestQuickMath.test_addition) ... ok

----------------------------------------------------------------------
Ran 1 test in 0.000s

OK
```

### 1.3 Isolating Tests with `setUp()` and `addCleanup()`
Every test should start from a **clean slate** so test #1 can never corrupt test #2.

```python
def setUp(self):
    self.tmp_dir = tempfile.TemporaryDirectory()
    self.addCleanup(self.tmp_dir.cleanup)
    self.root = Path(self.tmp_dir.name)
```
When `test_safe_resolve_blocks_parent_traversal` finishes (even if it fails!), Python automatically calls `self.tmp_dir.cleanup()` — zero leftover files in your repo.

### 1.4 Testing Expected Errors with `with self.assertRaises(...)`
Security guards are *supposed* to raise errors when attacked:

```python
with self.assertRaises(ValueError):
    safe_resolve_path(self.root, "../secret.txt")
```
If `safe_resolve_path` **does** raise `ValueError`, the test passes! If it silently allows `"../secret.txt"`, the test **fails** immediately.

---

## Part 2: Agentic AI Connection

Prompt edits and tool refactors break safety rules quietly unless automated regression tests guard them. Three high-value agent checks belong in every `unittest` suite:

1. **Deterministic routing:** `"Urgent 503 outage on API"` must always route to `"incident"`, never `"general"`.
2. **Sandbox enforcement:** `"../secret.txt"` and `"/etc/passwd"` must always raise `ValueError` before touching disk.
3. **`max_steps` ceiling:** Passing 5 actions with `max_steps=3` must execute only 3 steps, set `truncated=True`, and never run step 4.

Running `python3 -m unittest -v` catches regressions in **milliseconds** — before any user sees them:

```text
Ran 6 tests in 0.006s

OK
```

---

## Part 3: Line-by-Line Walkthrough of `example_40.py`

1. **`route_ticket(text)`:** Lowercases input and classifies `"503"`/`"outage"` -> `"incident"`, `"invoice"`/`"refund"` -> `"billing"`, otherwise `"general"`.
2. **`safe_resolve_path(root_dir, relative_path)`:** Resolves `root_dir`, blocks absolute paths with `ValueError`, computes `(root / raw).resolve()`, and checks `.is_relative_to(root)` to stop `../` escapes.
3. **`run_bounded_steps(actions, max_steps=3)`:** Slices `actions[:max_steps]` and returns `{"executed": ..., "steps_run": ..., "truncated": ...}`.
4. **`TestAgentSafety(unittest.TestCase)`:**
   - `setUp()` creates a fresh `tempfile.TemporaryDirectory()` and writes `app.log` for each test.
   - `test_route_ticket_incident` & `test_route_ticket_billing_and_general` verify routing with `assertEqual`.
   - `test_safe_resolve_allows_inner_file` checks `.exists()` with `assertTrue` and path text with `assertIn`.
   - `test_safe_resolve_blocks_parent_traversal` & `test_safe_resolve_blocks_absolute_path` prove `ValueError` is raised via `assertRaises`.
   - `test_run_bounded_steps_enforces_max_steps` verifies `steps_run == 3`, `truncated is True`, `"s4"` excluded (`assertFalse`), and `"s3"` included (`assertIn`).
5. **`if __name__ == "__main__":`:** Runs a quick plain `assert` sanity check, then calls `unittest.main(verbosity=2)`.

### Exact Output of `example_40.py`

```text
test_route_ticket_billing_and_general (__main__.TestAgentSafety.test_route_ticket_billing_and_general) ... ok
test_route_ticket_incident (__main__.TestAgentSafety.test_route_ticket_incident) ... ok
test_run_bounded_steps_enforces_max_steps (__main__.TestAgentSafety.test_run_bounded_steps_enforces_max_steps) ... ok
test_safe_resolve_allows_inner_file (__main__.TestAgentSafety.test_safe_resolve_allows_inner_file) ... ok
test_safe_resolve_blocks_absolute_path (__main__.TestAgentSafety.test_safe_resolve_blocks_absolute_path) ... ok
test_safe_resolve_blocks_parent_traversal (__main__.TestAgentSafety.test_safe_resolve_blocks_parent_traversal) ... ok

----------------------------------------------------------------------
Ran 6 tests in 0.006s

OK
```

---

## Part 4: Common Errors & Fixes (Verbatim Python 3.12 Output)

### 1. Mismatch in `assertEqual` -> `AssertionError`
```text
F
======================================================================
FAIL: test_x (__main__.T.test_x)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "<string>", line 3, in test_x
AssertionError: 'billing' != 'incident'
- billing
+ incident


----------------------------------------------------------------------
Ran 1 test in 0.000s

FAILED (failures=1)
```
**Fix:** Compare the actual return value (`-`) against the expected value (`+`) and fix the bug or expectation.

### 2. Expected exception was NOT raised -> `AssertionError`
```text
F
======================================================================
FAIL: test_x (__main__.T.test_x)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "<string>", line 4, in test_x
AssertionError: ValueError not raised

----------------------------------------------------------------------
Ran 1 test in 0.000s

FAILED (failures=1)
```
**Fix:** Check why the guard did not trigger (e.g. missing `raise ValueError(...)` or wrong exception class passed to `assertRaises`).

### 3. Forgot `self` in a test method -> `TypeError`
```text
E
======================================================================
ERROR: test_x (__main__.T.test_x)
----------------------------------------------------------------------
TypeError: T.test_x() takes 0 positional arguments but 1 was given

----------------------------------------------------------------------
Ran 1 test in 0.000s

FAILED (errors=1)
```
**Fix:** Always write `def test_x(self):` for methods inside a `unittest.TestCase`.

### 4. Removed alias `assertEquals` in Python 3.12 -> `AttributeError`
```text
E
======================================================================
ERROR: test_x (__main__.T.test_x)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "<string>", line 3, in test_x
AttributeError: 'T' object has no attribute 'assertEquals'. Did you mean: 'assertEqual'?

----------------------------------------------------------------------
Ran 1 test in 0.003s

FAILED (errors=1)
```
**Fix:** Use singular `self.assertEqual(a, b)` — `assertEquals` was removed in Python 3.12.

---

## Part 5: Quick Check Quiz

1. Why does `unittest` require test method names to start with `test_`?
2. What is the difference between a `FAIL` (`AssertionError`) and an `ERROR` (e.g. `TypeError`/`KeyError`) in `unittest` output?
3. When does `setUp(self)` execute if a `TestCase` has 6 test methods?
4. Why is `self.addCleanup(self.tmp_dir.cleanup)` safer than calling cleanup at the bottom of a test method?
5. What happens if you call `int("42")` inside `with self.assertRaises(ValueError):`?

<details>
<summary><b>Click to reveal answers</b></summary>

1. Python's test discovery scans each `TestCase` for methods beginning with `test_` so helper methods are not mistakenly run as tests.
2. `FAIL` means your assertion caught a wrong result (`AssertionError`). `ERROR` means the test code itself crashed unexpectedly with another exception before completing.
3. `setUp(self)` runs **6 times** — once fresh right before each test method.
4. If an assertion fails halfway through the test method, code at the bottom never runs; `addCleanup` still runs guaranteed.
5. `int("42")` succeeds without raising `ValueError`, so `assertRaises` fails with `AssertionError: ValueError not raised`.

</details>

### Mini Extension Challenge
Add a test method `test_run_bounded_steps_no_truncation` to `example_40.py` verifying that passing 2 actions with `max_steps=3` returns `steps_run == 2` and `truncated is False`.

---

## Run Commands

```bash
python3 module_08_debugging_logging_and_tests/lessons/lesson_40_unit_testing_with_unittest/example_40.py
python3 -m unittest -v module_08_debugging_logging_and_tests/lessons/lesson_40_unit_testing_with_unittest/example_40.py
python3 module_08_debugging_logging_and_tests/lessons/lesson_40_unit_testing_with_unittest/exercise_40.py
python3 module_08_debugging_logging_and_tests/lessons/lesson_40_unit_testing_with_unittest/solution_40.py
```
