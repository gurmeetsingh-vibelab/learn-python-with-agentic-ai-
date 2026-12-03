# Lesson 12: Type Hints, `Literal` & Strict Schema Validation

---

## Part 1: Core Python — Type Hints, `Literal` & Strict Schema Validation

### Why Type Hints Matter
Python is dynamically typed—it won't stop you from passing `"hello"` into a function expecting an `int` until that line crashes later. **Type hints** document what types your code expects so editors and tools catch mistakes early:

```python
from typing import Literal

def set_priority(level: Literal["P1", "P2", "P3"]) -> str:
    return f"Priority set to {level}"
```
- `Literal["P1", "P2", "P3"]` means the value may **only** be one of those three exact strings!
- `str | None` (Python 3.10+) means *"either a `str` or `None`"*.

### Runtime Validation (Because Type Hints Alone Don't Stop Bad JSON!)
Important insight: Python type hints are **hints**—when JSON comes from a user or an LLM at runtime, Python does *not* automatically reject `"priority": "P99"`. You must write (or use `pydantic` to generate) a **runtime validator** that checks keys, types, and ranges:

```python
def validate_age(raw: object) -> int:
    if not isinstance(raw, int) or isinstance(raw, bool):
        raise ValueError("age must be an integer")
    if raw < 0 or raw > 120:
        raise ValueError("age must be between 0 and 120")
    return raw
```
*(Notice `isinstance(True, int)` is `True` in Python because `bool` is a subclass of `int`—always guard against `bool` when checking `int`!)*

---

## Part 2: Why This Matters in Agentic AI

LLMs are probabilistic—even when prompted for JSON, they occasionally:
- Misspell a field name (`"severty"` instead of `"severity"`),
- Pass `"amount": "50"` as a string instead of a number,
- Invent an invalid enum (`"action": "destroy_everything"`).

### The Schema Self-Correction Loop (Used by PydanticAI / LangGraph / Instructor)
Instead of crashing on bad LLM output:
1. Parse JSON and validate against your strict schema.
2. If validation fails, **send the exact validation error message back to the LLM** as feedback (e.g., `"Validation failed: severity must be one of P1, P2, P3"`).
3. On the retry, the LLM fixes its JSON to match the contract!

---

## Part 3: Walkthrough of `example_12.py`

In [example_12.py](example_12.py):
1. **Part A (Simple Basics):** Shows runtime type + range validation on a small config dictionary.
2. **Part B (Self-Correcting Structured Output Loop):**
   - `validate_decision(raw_json)` checks JSON syntax, verifies `"action"` is in `{"auto_resolve", "escalate"}` and `"confidence"` is a float between `0.0` and `1.0`.
   - Simulates an LLM whose 1st response has `"confidence": 1.8` (invalid!), receives the validation error feedback, and emits a valid 2nd response (`"confidence": 0.91`).

---

## Part 4: Guide for `exercise_12.py`

Open [exercise_12.py](exercise_12.py) and implement `validate_refund_request(payload)`:
- Check `"order_id"` is a non-empty `str`.
- Check `"amount_usd"` is an `int` or `float` (and NOT `bool`), strictly `> 0` and `<= 500`.
- Check `"reason"` is one of `{"duplicate_charge", "damaged_item", "cancelled"}`.
- Return `(True, normalized_dict)` when valid, or `(False, "<clear error reason>")` when invalid.

Run `example_12.py` and `exercise_12.py`:
```bash
python module_04_oop_typing_and_contracts/lessons/lesson_12_typing_and_schema_validation/example_12.py
python module_04_oop_typing_and_contracts/lessons/lesson_12_typing_and_schema_validation/exercise_12.py
```

---

## Common Pitfalls

1. **Assuming type hints enforce types at runtime:** Type hints help editors/linters, NOT JSON parsing. Always validate untrusted LLM/user input at runtime.
2. **Forgetting `bool` is a subclass of `int` in Python:** `isinstance(True, int)` is `True`! Check `not isinstance(x, bool)` when validating numbers.

### Quick Check Questions
1. Why do we still need runtime validation even when using Python type hints?
2. How does a "validation error feedback loop" make structured LLM outputs reliable?
3. What does `isinstance(True, int)` evaluate to in Python?
