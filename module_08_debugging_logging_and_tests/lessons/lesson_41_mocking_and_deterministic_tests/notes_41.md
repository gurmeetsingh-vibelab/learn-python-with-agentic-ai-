# Lesson 41: Mocking & Deterministic Tests

**Lesson Goal:** Test agent loops and retry logic 100% offline with zero API cost using dependency injection, fake callables, `unittest.mock.Mock`, `side_effect`, and `unittest.mock.patch`.  
**Estimated Time:** 25–30 minutes  
**Prerequisites:** Modules 01–07 & Lesson 40 (`unittest.TestCase`, first-class functions, `json`, `try`/`except`)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| **Flaky test** | A test that randomly passes or fails without code changes. | A doorbell that only rings when the wind blows right. | Live HTTP calls hitting rate limits |
| **Deterministic** | Same input always produces the exact same output, every run. | A vending machine that always gives chips for B4. | `def fake_llm(prompt): return '{"action":"ok"}'` |
| **Dependency injection** | Passing a helper function in as a parameter instead of hardcoding it. | Plugging a practice simulator into a cockpit console. | `decide_with_retry(prompt, llm_fn=fake)` |
| **Fake callable** | A tiny plain function substituting for a real API or tool. | A cardboard stunt prop used during rehearsal. | `def fake(p): return '{"action": "done"}'` |
| `unittest.mock.Mock` | Flexible fake object that returns values *and* remembers calls. | A stunt double wearing a body camera. | `m = Mock(return_value='{"action": "read"}')` |
| `return_value` | Fixed value a `Mock` hands back every time it is called. | A rubber stamp printing the exact same answer. | `Mock(return_value="ok")` |
| `side_effect` | List of responses/exceptions (or single exception) played in order. | A deck of script cards flipped one per call. | `Mock(side_effect=[TimeoutError("429"), "ok"])` |
| `call_count` | Number of times a `Mock` was invoked. | Click-counter tracking how many retries happened. | `self.assertEqual(flaky.call_count, 2)` |
| `assert_called_once_with` | Asserts the mock ran exactly once with exact arguments. | Checking a receipt proves you bought 1 ticket for Austin. | `mock_llm.assert_called_once_with("ping")` |
| `patch(target, ...)` | Temporarily replaces a module attribute inside a `with` block. | Swapping a real car engine with a test dyno, then swapping back. | `with patch(target, return_value="ok"):` |

---

## Part 1: Core Python — Step by Step

### 1.1 Why Live LLM & Network Calls Break Unit Tests
Calling a real LLM inside unit tests creates five immediate problems:
1. **Cost:** Running tests on every save burns API tokens.
2. **Speed:** One test takes 2 seconds instead of 0.002 seconds.
3. **Non-determinism:** Slight wording changes make `assertEqual` fail randomly.
4. **Rate limits & outages:** Wi-Fi drops or HTTP `429` errors break CI unrelated to your code.
5. **Hard-to-reproduce errors:** You cannot easily force the real API to fail twice then succeed on attempt 3!

### 1.2 Dependency Injection with a Plain Fake
Whenever a function accepts `llm_fn=None`, tests can pass a plain 2-line function:

```python
def fake_llm(prompt):
    return '{"action": "search_docs"}'

result = decide_with_retry("Check outage", llm_fn=fake_llm)
```
No internet, no API key, zero cost, and **instant** execution.

### 1.3 Recording Calls with `Mock`
```python
from unittest.mock import Mock

mock_llm = Mock(return_value='{"action": "read_log"}')
result = decide_with_retry("Inspect app.log", llm_fn=mock_llm)
mock_llm.assert_called_once_with("Inspect app.log")
```
Unlike a plain function, `Mock` verifies *both* that your function returned the right answer *and* that it sent the exact prompt once (not zero times, not twice).

### 1.4 Testing Retries & Failures with `side_effect`
Pass a **list** to `side_effect` to script multi-step failures and recovery:

```python
flaky_llm = Mock(
    side_effect=[
        TimeoutError("429 rate limit"),
        '{"action": "finish"}',
    ]
)
```
Call #1 raises `TimeoutError("429 rate limit")`. Call #2 returns `'{"action": "finish"}'`. Or pass a **single exception** (`Mock(side_effect=ConnectionError("down"))`) to verify every attempt fails gracefully.

### 1.5 Replacing Hardcoded Dependencies with `patch`
If a caller does not pass `llm_fn`, `with patch(target, ...):` swaps the module-level function *only inside the `with` block* and automatically restores the original afterward:

```python
with patch(f"{__name__}.call_live_llm", return_value='{"action": "escalate"}') as patched_llm:
    result = decide_with_retry("Critical 503")
patched_llm.assert_called_once_with("Critical 503")
```

---

## Part 2: Agentic AI Connection

Mocking turns AI agent testing from "hope the demo works" into deterministic software engineering:

- **Retry recovery proof:** Force `TimeoutError("429")` on call 1 and valid JSON on call 2; verify `attempts == 2` and `call_count == 2`.
- **Budget / circuit-breaker proof:** Force `ConnectionError` forever; verify the loop stops cleanly at `max_attempts=3` with `"status": "error"`.
- **Safety proof offline:** Script a mock LLM to return malicious JSON like `{"action": "read_log", "args": {"path": "../../secret.txt"}}` and verify your sandbox blocks it every single run — zero API cost!

---

## Part 3: Line-by-Line Walkthrough of `example_41.py`

1. **`call_live_llm(prompt)`:** Deliberately raises `RuntimeError("Live LLM API disabled during offline unit tests!")`. If any test accidentally forgets to mock or inject, it fails loudly instead of silently hitting the network.
2. **`decide_with_retry(prompt, llm_fn=None, max_attempts=3)`:** Uses dependency injection (`chosen_fn = call_live_llm if llm_fn is None else llm_fn`), loops `1..max_attempts`, parses JSON, and retries only `(TimeoutError, ConnectionError)`. After exhausting attempts, returns `{"status": "error", "error": last_error, "attempts": max_attempts}`.
3. **`test_dependency_injection_with_fake_callable`:** Passes plain `fake_llm` and asserts exact dict output.
4. **`test_mock_records_exact_calls`:** Uses `Mock(return_value=...)` and `assert_called_once_with("Inspect app.log")`.
5. **`test_side_effect_recovers_from_transient_timeout`:** Scripts `[TimeoutError("429 rate limit"), '{"action": "finish"}']` and asserts `attempts == 2` and `call_count == 2`.
6. **`test_side_effect_exhausts_retries_cleanly`:** Passes `side_effect=ConnectionError("network unreachable")` and verifies `"status": "error"` after `3` attempts.
7. **`test_patch_replaces_module_level_llm_dependency`:** Uses `with patch(f"{__name__}.call_live_llm", ...)` to intercept the default dependency without passing `llm_fn`.

### Exact Output of `example_41.py`

```text
test_dependency_injection_with_fake_callable (__main__.TestMockedAgent.test_dependency_injection_with_fake_callable) ... ok
test_mock_records_exact_calls (__main__.TestMockedAgent.test_mock_records_exact_calls) ... ok
test_patch_replaces_module_level_llm_dependency (__main__.TestMockedAgent.test_patch_replaces_module_level_llm_dependency) ... ok
test_side_effect_exhausts_retries_cleanly (__main__.TestMockedAgent.test_side_effect_exhausts_retries_cleanly) ... ok
test_side_effect_recovers_from_transient_timeout (__main__.TestMockedAgent.test_side_effect_recovers_from_transient_timeout) ... ok

----------------------------------------------------------------------
Ran 5 tests in 0.003s

OK
```

---

## Part 4: Common Errors & Fixes (Verbatim Python 3.12 Output)

### 1. Calling a `Mock` more times than its `side_effect` list -> `StopIteration`
```text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/unittest/mock.py", line 1139, in __call__
    return self._mock_call(*args, **kwargs)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/unittest/mock.py", line 1143, in _mock_call
    return self._execute_mock_call(*args, **kwargs)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/unittest/mock.py", line 1200, in _execute_mock_call
    result = next(effect)
             ^^^^^^^^^^^^
StopIteration
```
**Fix:** Add one `side_effect` item per expected call (or pass a single exception/value if it should repeat forever).

### 2. Wrong expected arguments -> `AssertionError`
```text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/unittest/mock.py", line 961, in assert_called_once_with
    return self.assert_called_with(*args, **kwargs)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/unittest/mock.py", line 949, in assert_called_with
    raise AssertionError(_error_message()) from cause
AssertionError: expected call not found.
Expected: mock('bye')
  Actual: mock('hi')
```
**Fix:** Check the exact prompt or keyword arguments your agent actually passes to the dependency.

### 3. Typo or wrong module path in `patch(...)` -> `AttributeError`
```text
Traceback (most recent call last):
  File "<string>", line 2, in <module>
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/unittest/mock.py", line 1467, in __enter__
    original, local = self.get_original()
                      ^^^^^^^^^^^^^^^^^^^
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/unittest/mock.py", line 1437, in get_original
    raise AttributeError(
AttributeError: <module 'json' from '/opt/pyenv/versions/3.12.16/lib/python3.12/json/__init__.py'> does not have the attribute 'not_a_real_func'
```
**Fix:** Always patch **where the name is looked up** (exact module + function name).

### 4. Forgot to inject or patch the live dependency -> `RuntimeError`
```text
Traceback (most recent call last):
  File "<string>", line 2, in <module>
  File "<string>", line 1, in call_live_llm
RuntimeError: Live LLM API disabled during offline unit tests!
```
**Fix:** Pass `llm_fn=fake_or_mock` or wrap the call inside `with patch(...):`.

---

## Part 5: Quick Check Quiz

1. When is a plain fake function better than `Mock`?
2. What extra capability does `Mock` give you that a plain function does not?
3. How do you make a `Mock` raise `TimeoutError` on call 1 and return `"ok"` on call 2?
4. Why does `patch()` live inside a `with` block?
5. What happens if a `side_effect` list has 2 entries and your code calls the mock 3 times?

<details>
<summary><b>Click to reveal answers</b></summary>

1. When you only need a simple fixed return value and do not need to assert call count or exact arguments.
2. It automatically tracks every call (`call_count`, `assert_called_once_with(...)`, `call_args_list`) and supports scripted `side_effect` sequences.
3. `Mock(side_effect=[TimeoutError("timeout"), "ok"])`.
4. The `with` block guarantees the original function is restored right after the test step finishes, even if an assertion fails.
5. Python raises `StopIteration` on the 3rd call.

</details>

### Mini Extension Challenge
Add a test to `example_41.py` where `Mock` returns malformed JSON (`"{bad json"`) and confirm `decide_with_retry` raises `json.JSONDecodeError` (or improve `decide_with_retry` to catch it and return `{"status": "malformed_json"}`).

---

## Run Commands

```bash
python3 module_08_debugging_logging_and_tests/lessons/lesson_41_mocking_and_deterministic_tests/example_41.py
python3 -m unittest -v module_08_debugging_logging_and_tests/lessons/lesson_41_mocking_and_deterministic_tests/example_41.py
python3 module_08_debugging_logging_and_tests/lessons/lesson_41_mocking_and_deterministic_tests/exercise_41.py
python3 module_08_debugging_logging_and_tests/lessons/lesson_41_mocking_and_deterministic_tests/solution_41.py
```
