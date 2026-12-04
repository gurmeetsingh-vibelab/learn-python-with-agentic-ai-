# Lesson 12: Type Hints, `Literal` & Strict Schema Validation

---

## Glossary: Key Terms Used in This Lesson (With Explanations & Examples)

| Term | Plain-English Explanation | Concrete Example |
| :--- | :--- | :--- |
| **`Literal[...]`** | Type hint restricting a value to an exact fixed set of constant strings, ints, or bools during static checking. | `action: Literal["auto_resolve", "escalate"]` |
| **Union Type (`X \| None`)** | Type annotation allowing more than one type—for example, either a validated `dict` or an error `str`. | `tuple[bool, dict[str, object] \| str]` |
| **`TypedDict`** | A `typing` helper that documents exact key names and value types expected inside a Python dictionary. | `class ToolCallDict(TypedDict): tool: str` |
| **`object` Type Hint** | Python's top type representing "any unknown value" before runtime `isinstance(...)` narrowing inspects it. | `payload: dict[str, object]` |
| **Static vs. Runtime Checking** | Static checkers (`mypy`/`pyright`) inspect code *before* it runs; runtime validators check untrusted data *while* it runs. | `Literal` = static; `if action not in ...` = runtime |
| **`# type: ignore[...]`** | Targeted comment telling static checkers to suppress a specific error code (never a bare `# type: ignore`) when you know runtime checks guarantee safety. | `action=raw_action  # type: ignore[arg-type]` |
| **`json.loads()` & `JSONDecodeError`** | Parses raw JSON text into Python objects; raises `json.JSONDecodeError` when the text is malformed JSON. | `try: data = json.loads(raw_json)` |
| **`isinstance(x, (int, float))`** | Checks whether `x` is an instance of *any* class in the tuple (an `int` or a `float`). | `isinstance(49, (int, float))` -> `True` |
| **`isinstance(True, int)` (`bool`-as-`int` Trap)** | Because `bool` inherits from `int` in Python, `True` and `False` pass `isinstance(..., int)` unless explicitly rejected first! | `if isinstance(x, bool) or not isinstance(x, (int, float)):` |
| **Chained Comparison** | Python syntax combining two comparisons with an implicit `and` so range checks read like math. | `0.0 <= float(confidence) <= 1.0` |
| **`.strip()` Whitespace Guard** | Strips leading/trailing spaces, tabs, and newlines so `"   "` is caught as an empty string. | `if not isinstance(s, str) or not s.strip():` |
| **Membership Check (`in (...)` / `in {...}`)** | Tests whether a runtime value belongs to a fixed tuple or set of allowed enum constants. | `if action not in ("auto_resolve", "escalate"):` |
| **`enumerate(..., start=1)`** | Loops over a sequence while producing a counter starting at `1` instead of `0`. | `for attempt, raw in enumerate(outputs, start=1):` |
| **F-string `!r` (`{feedback!r}`)** | Calls `repr()` on a value inside an f-string so quotes, empty strings (`''`), and escapes print unambiguously. | `f"(feedback={feedback!r})"` -> `"(feedback='')"` |
| **Self-Correction Feedback Loop** | Pattern where validation error strings are sent back to the LLM on the next attempt so the model fixes its own JSON. | `feedback = f"Validation error: {err}"` |

---

## Part 1: Core Python — Every Concept & Syntax Used in Lesson 12

### 1.1 Expressive Type Hints: Unions, `Literal`, `TypedDict`, and `object`
Beyond `str`, `int`, `float`, and `bool`, Python's `typing` module lets you describe exact data shapes:

```python
from typing import Literal, TypedDict

# 1. Union types: `|` means "OR" (X | None means X or None)
user_id: str | None = None
Result = tuple[bool, dict[str, object] | str]

# 2. Literal: restricts a variable to exact constant values
Severity = Literal["P1", "P2", "P3"]
level: Severity = "P1"

# 3. TypedDict: documents exact dictionary keys and value types
class ToolCallDict(TypedDict):
    tool: str
    args: dict[str, object]
```

Why use `dict[str, object]` instead of `dict[str, Any]` for untrusted inputs?
- `Any` disables type checking wherever it flows.
- `object` forces you to check the runtime type with `isinstance(...)` before treating a value as a `str`, `float`, or `dict`!

### 1.2 Static Type Hints vs. Runtime Validation (And `# type: ignore[...]`)
Python **does NOT enforce type hints at runtime**!
If you define:
```python
def set_level(level: Literal["P1", "P2"]) -> None:
    print(level)
```
and an LLM returns `{"level": "P99"}` at runtime, Python happily executes `set_level("P99")` with zero error.

Understanding the two layers is essential:
1. **Static type checkers (`mypy`, `pyright`)** analyze your source code *before* execution to catch mismatches between functions in your own codebase.
2. **Runtime validators** (`if` checks or `pydantic.BaseModel`) inspect **untrusted JSON** arriving from users, HTTP APIs, or LLMs while the program is running.

#### Narrowing & When You See `# type: ignore[...]`
When you inspect `payload: dict[str, object]`:
- `isinstance(amount, bool)` + `isinstance(amount, (int, float))` **narrows** `amount` for static checkers from `object` to `int | float`, so `float(amount)` type-checks cleanly.
- Occasionally, a static checker cannot prove a `Literal` narrowing from `if action not in ("auto_resolve", "escalate"):` when `action` has type `object`. In those cases, engineers either write explicit `if action == "auto_resolve": ... elif action == "escalate": ...` branches or—when runtime validation has already guaranteed safety—suppress only that exact rule with a bracketed error code:
  ```python
  # Only suppress the specific check after runtime validation has verified it:
  decision = TicketDecision(action=action, confidence=0.9, summary="ok")  # type: ignore[arg-type]
  ```
  Always include the specific error code (like `[arg-type]`) rather than a bare `# type: ignore`, so real bugs on the same line are still caught!

### 1.3 Bulletproof Runtime Validators & The `isinstance(True, int)` Trap
Look closely at why `validate_positive_amount` checks `bool` first:
```python
def validate_positive_amount(raw: object) -> float:
    # TRAP: In Python, `bool` inherits from `int`, so `isinstance(True, int)` is True!
    if isinstance(raw, bool) or not isinstance(raw, (int, float)):
        raise ValueError("amount must be a number, not a bool or string")
    value = float(raw)
    if value <= 0:
        raise ValueError("amount must be > 0")
    return value
```
Trace what happens if you forget `isinstance(raw, bool)`:
- `isinstance(True, (int, float))` evaluates to `True`!
- `float(True)` silently converts `True` into `1.0`!
- An LLM mistakenly returning `{"amount_usd": true}` would silently issue a `$1.00` refund instead of failing validation.

Also notice these three clean validation idioms:
1. **Chained range comparison:** `0.0 <= float(confidence) <= 1.0` reads directly like mathematics and checks both bounds in one expression.
2. **Whitespace guard (`.strip()`):** `"   "` has `isinstance(s, str) == True` and `len(s) == 3`, yet contains no real text. Checking `not isinstance(summary, str) or not summary.strip()` rejects both non-strings and blank whitespace, and `summary.strip()` normalizes leading/trailing spaces before storing.
3. **Catching multiple exceptions together:** `except (json.JSONDecodeError, ValueError) as err:` catches both malformed JSON syntax and schema rule violations in one retry handler.

### 1.4 Loop Counters (`enumerate`) and Debug Formatting (`!r`)
In the retry loop:
```python
for attempt, raw_output in enumerate(simulated_llm_outputs, start=1):
    print(f"[Attempt {attempt}] Raw LLM output (feedback={feedback!r}): {raw_output}")
```
- `enumerate(iterable, start=1)` pairs each item with a human-friendly 1-based counter (`1, 2, ...`).
- `{feedback!r}` applies `repr(feedback)`, so an empty string prints as `feedback=''` instead of `feedback=` (invisible!).

---

## Part 2: Agentic AI Concepts Explained Simply

### 2.1 Why LLMs Need Runtime Schema Gates
LLMs are probabilistic token generators. Even when given strict JSON instructions, models occasionally:
- Omit a required key (`"summary"` missing -> `.get("summary")` returns `None`),
- Emit an out-of-range score (`"confidence": 1.8` outside `[0.0, 1.0]`),
- Emit the wrong JSON type (`"amount_usd": true` or `"amount_usd": "fifty"`),
- Hallucinate an unsupported enum (`"action": "delete_all"`), or
- Emit malformed JSON syntax (missing closing `}` -> `json.JSONDecodeError`).

### 2.2 The Validation Self-Correction Loop (`PydanticAI` / `Instructor` / `LangGraph`)
Instead of crashing the whole workflow on Attempt 1, production agent runtimes wrap tool/structured outputs in a **bounded validation retry loop**:
1. **Parse:** Run `json.loads(raw_output)` inside `try:`.
2. **Validate:** Check object type, allowed `Literal` enums, non-`bool` numeric types, numeric bounds, and non-empty strings.
3. **Reject with actionable error feedback:** When `JSONDecodeError` or `ValueError` occurs, capture `feedback = f"Validation error: {err}"` and pass that exact message back to the LLM in the next conversation turn.
4. **Self-correct & succeed:** Seeing `"Field 'confidence' must be between 0.0 and 1.0"`, the LLM repairs its JSON (`0.91`) on Attempt 2 and passes validation cleanly!

*(When using `pydantic>=2.7` from `pyproject.toml`, `BaseModel` generates these runtime type checks, range constraints, and structured error messages automatically from Python type annotations.)*

---

## Part 3: Line-by-Line Walkthrough of `example_12.py`

Open [example_12.py](example_12.py) and trace every line:

1. **Lines 14–16:** Imports `json`, `dataclass`, and `Literal`.
2. **Lines 19–27 (`TicketDecision`):** Dataclass declaring `action: Literal["auto_resolve", "escalate"]`, `confidence: float`, and `summary: str` for static checking and clean object representation.
3. **Lines 30–56 (`validate_decision`):**
   - **Lines 34–36:** Parses JSON via `json.loads(raw_json)` (may raise `JSONDecodeError`) and rejects non-object JSON (like `"[1, 2]"` or `"42"`) using `isinstance(data, dict)`.
   - **Lines 38–40:** Reads `data.get("action")` and checks membership in `("auto_resolve", "escalate")`.
   - **Lines 42–49:** Reads `confidence`, rejects `bool` BEFORE `(int, float)` (`if isinstance(confidence, bool) or not isinstance(confidence, (int, float)):`), and enforces `0.0 <= float(confidence) <= 1.0`.
   - **Lines 51–54:** Reads `summary`, ensures it is a `str` with non-empty `.strip()` content.
   - **Line 56:** Returns a normalized `TicketDecision` with `float(confidence)` and `summary.strip()`.
4. **Lines 59–92 (`main()`):**
   - **Part A (lines 63–68):** Prints `isinstance(True, int)` (`True`) to prove the `bool`-as-`int` trap, then passes `"action": "delete_all"` to `validate_decision` inside `try/except ValueError` to show the clean rejection message.
   - **Part B (lines 73–91):** Simulates two LLM attempts (`confidence=1.8` on Attempt 1, `0.91` on Attempt 2) using `enumerate(..., start=1)`. Attempt 1 raises `ValueError`, sets `feedback = f"Validation error: {err}"`, and feeds it into Attempt 2, which validates and breaks out of the loop!
5. **Lines 94–95:** Standard `if __name__ == "__main__": main()` entrypoint.

---

## Part 4: Step-by-Step Guide for `exercise_12.py`

Open [exercise_12.py](exercise_12.py) and implement `validate_refund_request(payload)`:

1. **Validate `order_id`:**
   - Read `order_id = payload.get("order_id")`.
   - If `not isinstance(order_id, str) or not order_id.strip():` return `(False, "Field 'order_id' must be a non-empty string")`.
   - Store `clean_id = order_id.strip()`.
2. **Validate `amount_usd` (remember the `bool` trap!):**
   - Read `amount = payload.get("amount_usd")`.
   - If `isinstance(amount, bool) or not isinstance(amount, (int, float)):` return `(False, "Field 'amount_usd' must be a number, not bool")`.
   - Convert `amount_val = float(amount)` and check `if not (0.0 < amount_val <= 500.0):` return `(False, "Field 'amount_usd' must be > 0 and <= 500.0")`.
3. **Validate `reason`:**
   - Read `reason = payload.get("reason")`.
   - Check `if reason not in {"duplicate_charge", "damaged_item", "cancelled"}:` return `(False, "Field 'reason' must be an allowed refund reason")`.
4. **Return normalized output:**
   - Return `(True, {"order_id": clean_id, "amount_usd": amount_val, "reason": reason})`.

Notice in `run_checks()` (lines 50–71) that valid input returns `" ORD-101 "` trimmed to `"ORD-101"` and integer `49` normalized to `49.0`, while all 5 `bad_cases` return `(False, "<non-empty message>")`.

Run both files from the repository root:
```bash
python module_04_oop_typing_and_contracts/lessons/lesson_12_typing_and_schema_validation/example_12.py
python module_04_oop_typing_and_contracts/lessons/lesson_12_typing_and_schema_validation/exercise_12.py
```

---

## Common Pitfalls

1. **Assuming `: int` or `: Literal[...]` blocks bad JSON automatically:** Type annotations are invisible to Python's runtime unless enforced by explicit validator checks (or `pydantic`).
2. **Forgetting `isinstance(x, bool)` before `isinstance(x, (int, float))`:** `True` passes `isinstance(True, int)` and silently converts to `1.0`!
3. **Forgetting `.strip()` on string fields:** `"   "` passes `isinstance(s, str)` and `len(s) > 0`; always validate `bool(s.strip())` and store the stripped string.
4. **Using `amount >= 0` when the spec requires strictly `> 0`:** A `$0` refund should be rejected (`0.0 < amount_val <= 500.0`).
5. **Using bare `# type: ignore` without an error code:** Always scope suppressions like `# type: ignore[arg-type]` so unrelated type errors on that line are never hidden.

### Quick Check Questions
1. Does `def f(x: Literal["a", "b"]):` raise an error at runtime if called as `f("z")`? *(Answer: No—Python does not enforce `Literal` or other type hints at runtime without an explicit validator.)*
2. Why does `isinstance(True, (int, float))` evaluate to `True` in Python? *(Answer: Because `bool` is a subclass of `int` in Python.)*
3. Why should a string validator check `not s.strip()` instead of `len(s) == 0`? *(Answer: Because whitespace-only strings like `"   "` have `len > 0` yet contain no real content.)*
4. How does feeding validation error messages back to an LLM improve agent reliability? *(Answer: The LLM reads the exact failed field and constraint and repairs its JSON on the next attempt.)*
5. Why is `# type: ignore[arg-type]` safer than a bare `# type: ignore`? *(Answer: It suppresses only that specific expected error code so any other real type bug on the same line still gets reported.)*
