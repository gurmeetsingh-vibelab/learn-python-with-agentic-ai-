# Lesson 03: Functions, Parameters & The Think-Act-Observe Loop

---

## Glossary: Key Terms Used in This Lesson

| Term | Plain-English Meaning |
| :--- | :--- |
| **Function (`def`)** | A named, reusable block of code that accepts inputs and returns an output. |
| **Parameter vs. Argument** | A **parameter** is the variable name in `def f(x):`; an **argument** is the actual value you pass in `f("auth-api")`. |
| **Default Parameter** | A fallback value (`code: int = 500`) used automatically if the caller omits that argument. |
| **Keyword Argument** | Passing an argument explicitly by parameter name (`discount_percent=25`). |
| **Return Value (`return`)** | Hands a result back from a function to the caller (and exits the function immediately). |
| **Docstring (`"""..."""`)** | Documentation string right under `def ...:` describing what the function does. |
| **Local Scope** | Variables created inside a function exist *only* inside that function until it finishes. |
| **Method Chaining** | Calling one string method right after another left-to-right: `email.strip().lower()`. |
| **Pure vs. Side-Effect Function** | Pure functions only compute/return values; side-effect functions print, write files, or change external systems. |
| **ReAct Loop** | **Rea**soning + **Act**ing: an agent loop repeating **Think -> Act -> Observe** until solved. |
| **Agent Tool** | A Python function an AI agent can invoke to look up data or perform an external action. |
| **Observation** | The string or data returned by a tool call and fed back into the agent's next Think step. |

---

## Part 1: Core Python — Every Concept & Syntax Used in Lesson 03

### 1.1 Defining & Calling a Function (`def`, Parameters, Type Hints, Docstring, `return`)
Think of a function like a mini machine: inputs go in, work happens inside, and a result comes back out via `return`:

```python
def calculate_discounted_price(price: float, discount_percent: int = 10) -> float:
    """Return final price after applying `discount_percent` (defaults to 10%)."""
    discount_amount = price * (discount_percent / 100)
    return price - discount_amount
```

Let's inspect every symbol in that header:
- `def` — tells Python you are defining a function.
- `calculate_discounted_price` — the function's name (`snake_case`).
- `price: float` — **required parameter** (`:` + `float` is a type hint saying it expects a decimal number).
- `discount_percent: int = 10` — **optional parameter** with default value `10`.
- `-> float` — **return type hint** saying this function hands back a `float`.
- `"""..."""` — **docstring** (readable by humans, editors, and AI agent frameworks!).
- `return ...` — sends the computed answer back to whoever called the function.

### 1.2 Positional vs. Keyword Arguments
You can call the function above in three ways:
```python
calculate_discounted_price(100.0)                      # Uses default discount_percent=10 -> 90.0
calculate_discounted_price(100.0, 25)                  # Positional: 100.0 -> price, 25 -> discount_percent
calculate_discounted_price(100.0, discount_percent=25) # Keyword: super clear and readable!
```
> **Rule:** Required parameters (without `=`) must always appear *before* optional parameters (with `=`) in a `def` line!

### 1.3 `print()` vs. `return` (Most Common Python Mistake!)
- **`print(x)`** only displays `x` on your terminal screen and hands back **`None`** to Python.
- **`return x`** hands the value `x` back to your code so another variable or function can inspect it!
```python
def broken_tool() -> None:
    print("200 OK")           # Missing return -> actually returns None!

def working_tool() -> str:
    return "200 OK"           # Caller receives "200 OK"!
```

### 1.4 Method Chaining (`email.strip().lower()`)
In Python, when a method returns a string, you can chain the next string method right onto it using `.` (evaluated left to right):
```python
raw = "  ALICE@acme.io \n"
clean = raw.strip().lower()
# Step 1: raw.strip() -> "ALICE@acme.io"
# Step 2: "ALICE@acme.io".lower() -> "alice@acme.io"
```

### 1.5 Mini-Preview of Lists, Tuples, Dictionaries & `.join()` Used in `example_03.py`
*(We cover Lists, Tuples, and Dictionaries deeply in Module 02—here is everything you need to read Lesson 03 cleanly right now!)*

1. **Lists (`[ ]`)** hold ordered items:
   - `observations: list[str] = []` creates an empty list of strings.
   - `observations.append(obs)` adds `obs` to the end of the list.
   - `len(observations)` counts how many items are inside; `observations[0]` reads the first item.
2. **Tuples (`(a, b)`) & Unpacking:**
   - A function can return two values together as a tuple: `return ("check_health", "billing-api")` (type hint: `-> tuple[str, str]`).
   - The caller unpacks both values into two variables in one line:
     `action, arg = reason_next_step(goal, observations)`
3. **Dictionaries (`{key: value}`) & `.get(key, default)`:**
   - Used in `tool_check_service_health` and `tool_lookup_user_plan`:
     ```python
     plans = {"alice@acme.io": "enterprise", "bob@startup.dev": "pro"}
     plan = plans.get("unknown@x.com", "free")   # Returns "free" safely if key is missing!
     ```
4. **`" | ".join(observations)`:**
   - Joins a list of strings into one string with `" | "` placed between items:
     `" | ".join(["err=12%", "v2.14.0"])` -> `"err=12% | v2.14.0"`.
5. **`range(1, max_steps + 1)`:**
   - Remember `range(start, stop)` excludes `stop`. Adding `+ 1` (`range(1, 5 + 1)`) gives steps `1, 2, 3, 4, 5` cleanly!

### 1.6 Local Scope & Functions Calling Other Functions
Variables created inside a function (like `summary` or `discount_amount`) live only inside that function (**local scope**). Functions collaborate cleanly by **calling** helper functions and using their return values—for example, `execute_tool` calls `tool_check_service_health`, and `run_triage_once` calls `tool_lookup_user_plan`.

---

## Part 2: Agentic AI Concepts Explained Simply

### 2.1 Why Functions Are the Building Blocks of Every AI Agent
In modern AI frameworks (Gemini Function Calling, OpenAI Tools, LangGraph, FastMCP), **every agent tool is a Python function**:
- **Function name** (`tool_check_service_health`) -> becomes the tool's ID.
- **Parameter names & types** (`service_name: str`) -> become the JSON argument schema sent to the LLM.
- **Docstring** (`"""Check current health status for a named microservice."""`) -> tells the LLM *when* and *how* to use that tool!

### 2.2 The ReAct Loop (`Think -> Act -> Observe`)
Instead of guessing an answer in one shot, an agent runs a **ReAct** (**Rea**son + **Act**) loop:
1. **Think (`reason_next_step`):** Inspect the user's `goal` + `observations` collected so far, and pick either a tool `("check_health", "billing-api")` or `("final_answer", "...")`.
2. **Act (`execute_tool`):** Run the chosen Python tool function (`tool_check_service_health("billing-api")`).
3. **Observe (`observations.append(...)`):** Save the returned string into `observations` so the *next* Think step can react to new facts!

Notice in `execute_tool`: if an unknown tool name is passed, it returns `"ERROR: Unknown tool '...'"` instead of crashing—returning errors as readable observations lets an agent recover gracefully!

---

## Part 3: Line-by-Line Walkthrough of `example_03.py`

Open [example_03.py](example_03.py) and trace what happens when `run_agent("Investigate why billing is failing right now")` executes:

1. **Part A (`Simple Function Demo`, Lines 81–83):**
   - Calls `calculate_discounted_price(100.0)` -> `discount_percent` defaults to `10` -> returns `90.0` (`$90.00` via `:.2f`).
   - Calls `calculate_discounted_price(100.0, discount_percent=25)` -> keyword argument overrides default -> returns `75.0`.
2. **Part B (`Modular ReAct Agent Loop`, Lines 58–88):**
   - Starts with `observations = []`, loops `step` over `1, 2, 3, 4, 5`:
   - **Step 1:** `len(observations) == 0` and `"billing"` in goal -> `reason_next_step` returns `("check_health", "billing-api")`. `execute_tool` calls `tool_check_service_health("billing-api")` -> observes `"degraded (503 errors: 12%)"` -> appended to `observations`.
   - **Step 2:** `len(observations) == 1` and `"degraded" in observations[0]` -> `reason_next_step` returns `("check_deploy", "billing-api")`. `execute_tool` calls `tool_get_recent_deploy("billing-api")` -> observes `"v2.14.0 deployed 10m ago by ci-bot"` -> appended to `observations`.
   - **Step 3:** `len(observations) == 2` -> joins both observations with `" | ".join(observations)` -> returns `("final_answer", "Investigation complete: ...")` -> `if action == "final_answer": return arg` exits `run_agent()` immediately!

---

## Part 4: Step-by-Step Guide for `exercise_03.py`

Open [exercise_03.py](exercise_03.py). Notice `tool_lookup_user_plan(email)` is already implemented for you—it strips/lowercases `email` and uses `plans.get(..., "free")`!

### Task 1: `format_observation(step: int, tool_name: str, result: str) -> str`
- Return `f"[Step {step}] {tool_name} => {result}"`.

### Task 2: `run_triage_once(email: str, issue: str) -> str`
1. Call the helper function and store its returned tier string:
   `plan = tool_lookup_user_plan(email)`
2. Check priority rules in order:
   - `if plan == "enterprise" and "outage" in issue.lower(): return "P1_ESCALATE: enterprise outage"`
   - `elif plan == "enterprise": return "P2_PRIORITY: enterprise support"`
   - `else: return f"P3_STANDARD: {plan} support"`

Run both files:
```bash
python module_01_python_agent_foundations/lessons/lesson_03_functions_and_the_agent_loop/example_03.py
python module_01_python_agent_foundations/lessons/lesson_03_functions_and_the_agent_loop/exercise_03.py
```

---

## Common Pitfalls

1. **Calling `print()` instead of `return` inside a tool function:** Passes `None` back to `run_agent()`, breaking the observation list!
2. **Putting `return` inside a loop on Step 1 unconditionally:** Only `return` early when `action == "final_answer"`.
3. **Mutable default parameters (`def f(items=[]):`):** Never put `[]` or `{}` directly after `=` in a `def` signature—Python shares that single container across every call!
4. **Forgetting `.lower()` when checking `"outage" in issue`:** `"API Outage detected"` fails a case-sensitive check unless lowercased first.

### Quick Check Questions
1. Why does `run_agent` use `range(1, max_steps + 1)` instead of `range(1, max_steps)`? *(Answer: `range(1, stop)` excludes `stop`, so `+ 1` includes `max_steps` itself.)*
2. What does `" | ".join(["a", "b"])` produce? *(Answer: `"a | b"`.)*
3. Why does `tool_lookup_user_plan` use `plans.get(..., "free")` instead of `plans[...]`? *(Answer: `.get()` safely returns `"free"` if the email isn't in the dictionary, instead of crashing with `KeyError`.)*
4. In `action, arg = reason_next_step(...)`, what Python feature splits the returned `tuple[str, str]` into two variables? *(Answer: Tuple unpacking.)*
5. Why are docstrings and parameter type hints critical on functions exposed as AI agent tools? *(Answer: Agent frameworks inspect them to build the schema and description the LLM uses to call the tool.)*
