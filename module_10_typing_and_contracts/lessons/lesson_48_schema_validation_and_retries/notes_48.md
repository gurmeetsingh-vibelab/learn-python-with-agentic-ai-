# Lesson 48: Schema Validation, `StrEnum` & Retry-with-Feedback

**Lesson Goal:** Validate untrusted JSON outputs from LLMs at runtime using `StrEnum`, structured `ValidationError`, dataclasses, and a retry-with-error-feedback loop (zero external packages).  
**Estimated Time:** 30 minutes  
**Prerequisites:** Modules 01–09 & Lessons 46–47 (`json.loads`, `try`/`except`/`raise`, `@dataclass`, type hints)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| **Schema validation** | Checking raw data's keys, types, and value ranges at runtime. | A TSA checkpoint verifying passport + boarding pass before boarding. | `validate_ticket_decision(payload)` |
| `enum.Enum` | Fixed set of named constant choices. | A dropdown menu where users can only pick listed options. | `class Mode(Enum): FAST = 1` |
| `enum.StrEnum` | `Enum` whose members are also genuine `str` objects (Python 3.11+). | A dropdown whose items print cleanly as plain words. | `class Priority(StrEnum): HIGH = "high"` |
| `ValidationError` | Custom exception carrying a list of *every* failed field check. | A teacher returning all wrong quiz answers at once, not just #1. | `raise ValidationError(errors)` |
| `bool` trap | In Python, `isinstance(True, int)` is `True`! | A light switch accidentally passing a ruler check. | `if isinstance(x, bool): reject()` |
| `@dataclass(frozen=True)` | Immutable typed container whose fields cannot be overwritten later. | A laminated receipt — safe to pass around without edits. | `TicketDecision("escalate", ...)` |
| **Retry-with-feedback** | Appending the exact validation error to the prompt and re-asking the LLM. | Telling a contractor "fix door #2 and window #4" instead of "redo it." | `prompt += f"\nFix: {last_error}"` |
| **Self-correction** | The LLM fixing its broken JSON or invalid enum value on the next attempt. | Proofreading your own form after the website highlights red boxes. | Attempt 2/3 returns valid JSON |

---

## Part 1: Core Python — Step by Step

### 1.1 `StrEnum` for Fixed String Choices (Python 3.11+)
```python
from enum import StrEnum

class Priority(StrEnum):
    LOW = "low"
    HIGH = "high"

p = Priority("high")
print(p.value, p == "high", isinstance(p, str))
```
Exact output:
```text
high True True
```
Because `Priority` inherits from `StrEnum`, `p` works seamlessly with `json.dumps`, string comparisons, and enum validation (`Priority("urgent")` raises `ValueError`).

### 1.2 Collect *All* Errors, Don't Stop at the First
If an LLM returns three broken fields, stopping on the first error wastes three retry calls. Collecting every issue into `errors: list[str]` lets the model fix everything in **one** retry:
```python
class ValidationError(ValueError):
    def __init__(self, errors: list[str]) -> None:
        self.errors = list(errors)
        super().__init__("; ".join(self.errors))

err = ValidationError(["bad action", "confidence out of range"])
print(err.errors)
print(str(err))
```
Exact output:
```text
['bad action', 'confidence out of range']
bad action; confidence out of range
```

### 1.3 Watch Out for the `bool` Subclass Trap!
```python
print(isinstance(True, int))
print(isinstance(False, (int, float)))
```
Exact output:
```text
True
True
```
Always check `isinstance(val, bool)` **before** accepting `int` or `float` from JSON (where `true`/`false` decode directly to Python `bool`!).

### 1.4 Optional Comparison: `pydantic.BaseModel` (No Import Needed!)
In production enterprise repos (see `pyproject.toml`'s `[project.optional-dependencies]`), teams often replace manual validator functions with **Pydantic v2** once they install external dependencies. Here is the conceptual equivalent of our stdlib `TicketDecision`:

```python
# Optional external-library preview — NOT imported or required in this repo!
# pip install pydantic>=2.7
from enum import StrEnum
from pydantic import BaseModel, Field

class Priority(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class TicketDecision(BaseModel):
    action: str
    priority: Priority
    summary: str = Field(min_length=5)
    confidence: float = Field(ge=0.0, le=1.0)
```
Under the hood, Pydantic does the exact same thing you just built in plain Python: runtime checks + structured error lists + helpful messages for feedback loops!

---

## Part 2: Agentic AI Connection

LLMs are probabilistic text generators — even with great prompts, they occasionally emit:
1. Broken JSON syntax (trailing comma, missing quote, markdown fences).
2. Hallucinated enum values (`"priority": "urgent"` instead of `"high"`).
3. Out-of-range numbers (`"confidence": 1.5` instead of `0.0..1.0`).
4. Wrong JSON types (`"retries": true` instead of `1`).

With **retry-with-error-feedback**, your validation layer acts as a strict contract guardrail:
```text
Attempt 1 -> "{not valid json"
Feedback  -> "Invalid JSON: Expecting property name enclosed in double quotes at pos 1"
Attempt 2 -> {"action": "delete_all", "priority": "urgent", "summary": "hi", "confidence": 1.5}
Feedback  -> "Schema validation failed: action must be one of ...; priority must be one of ...; ..."
Attempt 3 -> {"action": "escalate", "priority": "high", "summary": "Checkout API returning 503", "confidence": 0.92}
Result    -> TicketDecision(action='escalate', priority=<Priority.HIGH: 'high'>, ...)
```
Notice how giving **precise, actionable errors** back to the model turns unreliable raw text into typed, trustworthy data structures.

---

## Part 3: Line-by-Line Walkthrough of `example_48.py`

1. **`Priority(StrEnum)`:** Locks priority values to `"low"`, `"medium"`, `"high"`, `"critical"`.
2. **`ValidationError(ValueError)`:** Stores `self.errors: list[str]` and formats them with `"; ".join(errors)`.
3. **`@dataclass(frozen=True) class TicketDecision`:** Immutable output object returned only after *every* field passes validation.
4. **`validate_ticket_decision(raw)`:**
   - Rejects non-`dict` JSON payloads (like lists or strings).
   - Checks `action` against `ALLOWED_ACTIONS`.
   - Converts `raw_priority.lower()` through `Priority(...)`.
   - Checks `summary` length (`>= 5` after stripping).
   - Checks `confidence` is `int | float`, **not** `bool`, and between `0.0` and `1.0`.
   - Raises `ValidationError(errors)` containing all failures together.
5. **`call_and_validate(base_prompt, llm_fn, max_retries=3)`:** Catches both `json.JSONDecodeError` and `ValidationError`, appends the exact error to `prompt`, and retries up to `max_retries` times.
6. **`main()`:** Uses a deterministic `flaky_llm` that fails JSON parsing on attempt 1, fails 4 schema checks on attempt 2, and succeeds on attempt 3.

### Exact Output of `example_48.py`

```text
=== Lesson 48: Schema Validation & Retry-with-Feedback ===
  [Attempt 1] Raw LLM output: {not valid json
  [Attempt 1] Feedback sent back -> Invalid JSON: Expecting property name enclosed in double quotes at pos 1
  [Attempt 2] Raw LLM output: {"action": "delete_all", "priority": "urgent", "summary": "hi", "confidence": 1.5}
  [Attempt 2] Feedback sent back -> Schema validation failed: action must be one of ['close', 'escalate', 'respond'], got 'delete_all'; priority must be one of ['low', 'medium', 'high', 'critical'], got 'urgent'; summary must be a non-empty string with at least 5 characters; confidence must be a float between 0.0 and 1.0, got 1.5
  [Attempt 3] Raw LLM output: {"action": "escalate", "priority": "high", "summary": "Checkout API returning 503", "confidence": 0.92}
Validated on attempt 3: TicketDecision(action='escalate', priority=<Priority.HIGH: 'high'>, summary='Checkout API returning 503', confidence=0.92)
Priority value: high (is str? True)
```

---

## Part 4: Common Errors & Fixes (Verbatim Python 3.12 Output)

### 1. Invalid `StrEnum` value -> `ValueError`
```text
Traceback (most recent call last):
  File "<string>", line 4, in <module>
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/enum.py", line 751, in __call__
    return cls.__new__(cls, value)
           ^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/enum.py", line 1170, in __new__
    raise ve_exc
ValueError: 'urgent' is not a valid P
```
**Fix:** Catch `ValueError` inside your validator and list the allowed values (`[p.value for p in Priority]`) in the feedback message.

### 2. Malformed LLM JSON -> `json.decoder.JSONDecodeError`
```text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/json/__init__.py", line 346, in loads
    return _default_decoder.decode(s)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/json/decoder.py", line 338, in decode
    obj, end = self.raw_decode(s, idx=_w(s, 0).end())
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/json/decoder.py", line 354, in raw_decode
    obj, end = self.scan_once(s, idx)
               ^^^^^^^^^^^^^^^^^^^^^^
json.decoder.JSONDecodeError: Expecting property name enclosed in double quotes: line 1 column 2 (char 1)
```
**Fix:** Catch `json.JSONDecodeError` inside the retry loop and tell the model to emit valid JSON with double-quoted keys.

### 3. Trying to mutate an `Enum` member -> `AttributeError`
```text
Traceback (most recent call last):
  File "<string>", line 4, in <module>
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/enum.py", line 859, in __setattr__
    raise AttributeError('cannot reassign member %r' % (name, ))
AttributeError: cannot reassign member 'LOW'
```
**Fix:** Enum members are immutable constants; compare against them or pass values to `Priority(raw)` instead of reassigning.

### 4. Trying to mutate a frozen dataclass -> `FrozenInstanceError`
```text
Traceback (most recent call last):
  File "<string>", line 5, in <module>
  File "<string>", line 4, in __setattr__
dataclasses.FrozenInstanceError: cannot assign to field 'name'
```
**Fix:** Frozen validated objects protect your agent from accidental edits; create a new instance (`dataclasses.replace(...)`) if you need a modified copy.

---

## Part 5: Quick Check Quiz

1. What advantage does `StrEnum` have over a plain `Enum` for JSON APIs?
2. Why should validators collect *all* errors in a list instead of raising on the first bad field?
3. Why must numeric validators explicitly reject `isinstance(value, bool)`?
4. Why is `prompt += f"Fix: {last_error}"` better than simply retrying the exact same prompt?
5. What happens in `call_and_validate` if all `max_retries` attempts fail?

<details>
<summary><b>Click to reveal answers</b></summary>

1. Every `StrEnum` member is also an instance of `str`, so it compares cleanly to strings and serializes naturally to JSON.
2. Returning all failures together lets the LLM fix every broken field in a single retry instead of burning one API call per field.
3. Because `bool` subclasses `int` in Python, so `isinstance(True, int)` is `True`.
4. Without the specific error message, the LLM doesn't know which field or syntax rule it broke and often repeats the mistake.
5. It raises `ValidationError` summarizing the exhausted attempts and the `last_error`.

</details>

### Mini Extension Challenge
Add a `tags: list[str]` field to `TicketDecision` that must be a non-empty list of non-empty strings, and verify `validate_ticket_decision` rejects `{"tags": [123]}` with a clear error message.

---

## Run Commands

```bash
python3 module_10_typing_and_contracts/lessons/lesson_48_schema_validation_and_retries/example_48.py
python3 module_10_typing_and_contracts/lessons/lesson_48_schema_validation_and_retries/exercise_48.py
python3 module_10_typing_and_contracts/lessons/lesson_48_schema_validation_and_retries/solution_48.py
```
