# Lesson 12: Type Hints, `Literal` & Strict Schema Validation

---

## Part 1: Core Python — Type Annotations, Unions, `Literal` & Runtime Validation

### 1.1 Advanced Type Hints You Use Every Day
Beyond basic `str`, `int`, `float`, `bool`, Python's `typing` module adds expressive constraints:

```python
from typing import Literal, TypedDict

# 1. Union types (`X | None` means either X or None)
user_id: str | None = None

# 2. Literal restricts values to an exact fixed set of constants
Severity = Literal["P1", "P2", "P3"]
level: Severity = "P1"

# 3. TypedDict documents exact keys/types expected inside a dictionary
class ToolCallDict(TypedDict):
    tool: str
    args: dict[str, object]
```

### 1.2 Crucial Distinction: Static Type Hints vs. Runtime Validation
Python **does NOT enforce type hints at runtime**!
If you write `def set_level(level: Literal["P1", "P2"]): ...` and an LLM returns JSON `{"level": "P99"}`, Python will happily pass `"P99"` straight into your function!

Static tools like `mypy` or `pyright` check types *before* code runs, whereas **untrusted JSON from users or LLMs arrives at runtime**—so you must validate it explicitly in Python (or via `pydantic.BaseModel`).

### 1.3 Writing Bulletproof Runtime Validators (Including the `bool` Trap!)
```python
def validate_positive_amount(raw: object) -> float:
    # TRAP: In Python, `bool` is a subclass of `int`, so `isinstance(True, int)` is True!
    if isinstance(raw, bool) or not isinstance(raw, (int, float)):
        raise ValueError("amount must be a number, not a bool or string")
    value = float(raw)
    if value <= 0:
        raise ValueError("amount must be > 0")
    return value
```
Look at what happens without `isinstance(raw, bool)`: `validate_positive_amount(True)` would silently treat `True` as `1.0`! Always guard against `bool` when validating numbers.

---

## Part 2: Why This Matters in Agentic AI

LLMs are probabilistic text generators—even with structured output prompts, models occasionally:
- Omit a required field (`"summary"` missing),
- Emit `"confidence": 1.8` outside `[0.0, 1.0]`,
- Pass `"amount_usd": "fifty"` as a string instead of a float,
- Invent an unsupported enum (`"action": "delete_everything"`).

### The Validation Self-Correction Loop (How `PydanticAI` / `Instructor` / `LangGraph` Work)
1. Parse JSON (`json.loads`).
2. Validate every field, type, enum, and numeric bound against a strict schema.
3. If validation fails, **do NOT crash**—send the exact `ValueError` message back to the LLM as a `"tool"` / `"user"` feedback turn (`"Validation error: Field 'confidence' must be between 0.0 and 1.0"`).
4. On retry, the LLM reads the exact error and outputs valid JSON matching the schema!

*(When you install `pydantic>=2.7` from `pyproject.toml`, `BaseModel` generates these exact runtime validators and error messages automatically from class annotations!)*

---

## Part 3: Walkthrough of `example_12.py`

In [example_12.py](example_12.py):
1. **Part A (`Simple Validation Basics`):**
   - Prints `isinstance(True, int)` -> `True` to highlight the `bool`-is-`int` trap.
   - Calls `validate_decision(...)` on `"action": "delete_all"` and catches the clear `ValueError`.
2. **Part B (`Schema Self-Correction Loop`):**
   - `validate_decision(raw_json)` checks: object is a `dict`, `"action"` in `("auto_resolve", "escalate")`, `"confidence"` is a non-bool number in `[0.0, 1.0]`, `"summary"` is a non-empty `str`.
   - Attempt 1 receives `confidence=1.8` -> fails validation -> captures `feedback = "Validation error: ..."`.
   - Attempt 2 sees the feedback, returns `confidence=0.91`, passes validation, and builds `TicketDecision(...)`!

---

## Part 4: Guide for `exercise_12.py`

In [exercise_12.py](exercise_12.py), implement `validate_refund_request(payload)`:
- Check `order_id`: `isinstance(order_id, str)` and `order_id.strip() != ""`.
- Check `amount_usd`: `not isinstance(amount, bool)` and `isinstance(amount, (int, float))` and `0 < float(amount) <= 500.0`.
- Check `reason`: `reason in {"duplicate_charge", "damaged_item", "cancelled"}`.
- Return `(True, {"order_id": clean_id, "amount_usd": float(amount), "reason": reason})` when valid, or `(False, "<clear error message>")` on the first failing check.

Run both files:
```bash
python module_04_oop_typing_and_contracts/lessons/lesson_12_typing_and_schema_validation/example_12.py
python module_04_oop_typing_and_contracts/lessons/lesson_12_typing_and_schema_validation/exercise_12.py
```

---

## Common Pitfalls

1. **Assuming `: int` or `: Literal[...]` blocks bad JSON automatically:** Type hints do nothing at runtime unless you run a validator (`if ...` or `pydantic`).
2. **Forgetting `isinstance(x, bool)` when checking `(int, float)`:** `True` passes `isinstance(True, int)`!
3. **Not trimming whitespace on string fields:** `"   "` passes `isinstance(s, str)` and `len(s) > 0`; always check `s.strip()`.

### Quick Check Questions
1. Does `def f(x: Literal["a", "b"]):` raise an error at runtime if you call `f("z")`? *(Answer: No—type hints are not enforced at runtime without a validator.)*
2. Why does `isinstance(True, (int, float))` evaluate to `True` in Python? *(Answer: `bool` inherits from `int` in Python.)*
3. How does feeding validation error messages back to an LLM improve agent reliability? *(Answer: The model sees the exact broken field/constraint and corrects its JSON on the retry.)*
