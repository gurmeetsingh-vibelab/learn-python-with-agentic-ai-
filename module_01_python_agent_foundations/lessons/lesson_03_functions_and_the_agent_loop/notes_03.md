# Lesson 03: Functions, Parameters & The Think-Act-Observe Loop

---

## Part 1: Core Python — Defining, Calling & Composing Functions

### 1.1 Anatomy of a Python Function
A **function** packages a reusable piece of behavior with clear inputs and outputs:
```python
def format_alert(service: str, code: int = 500) -> str:
    """Build a short status alert string for a microservice."""
    return f"[{code}] Alert on {service}"
```
Every part has a specific role:
- `def` starts the definition.
- `format_alert` is the function name (`snake_case`).
- `(service: str, code: int = 500)` are **parameters**: `service` is required, while `code` is optional with default `500`.
- `-> str` is the **return type hint** (documents that the function returns text).
- `"""..."""` is the **docstring** describing what the function does.
- `return ...` exits the function and hands the value back to the caller.

### 1.2 Positional vs. Keyword Arguments & Multiple Return Values
You can pass arguments by position OR explicitly by name (**keyword arguments**):
```python
print(format_alert("auth-api"))                  # Uses default code=500
print(format_alert("billing-api", 503))          # Positional arguments
print(format_alert(code=502, service="edge"))    # Keyword arguments (any order!)
```
A function can also return multiple values packed into a tuple (which callers unpack directly):
```python
def parse_action() -> tuple[str, str]:
    return ("check_health", "billing-api")

action, target = parse_action()
```

### 1.3 `print()` vs. `return` (A Critical Distinction!)
- `print("200 OK")` writes text to the screen and returns **`None`**. Other functions **cannot** inspect what was printed!
- `return "200 OK"` passes the string back into your Python code so it can be stored in a variable, checked with `if`, or logged.
> If you ever see `None` appearing unexpectedly in your output, check whether you forgot a `return` statement!

### 1.4 Variable Scope (`Local` vs. `Global`)
Variables created *inside* a function only exist inside that function (**local scope**). Passing inputs via parameters and returning outputs keeps functions predictable and bug-free—avoid relying on global variables that any function can silently overwrite.

---

## Part 2: Why This Matters in Agentic AI

Every modern AI agent—from simple ReAct scripts to LangGraph and MCP servers—is built out of **functions** in two ways:

### 1. Functions ARE Agent Tools
When you expose Python functions to an LLM (via OpenAI Tool Calling, Gemini Function Calling, or `FastMCP`):
- The **function name** (`tool_check_service_health`) tells the model what capability exists.
- The **parameter names & type hints** (`service_name: str`) generate the tool's JSON parameter schema.
- The **docstring** (`"""Check current health status for a named microservice."""`) becomes the tool description the LLM reads to decide *when* to call it!

### 2. The Think -> Act -> Observe (ReAct) Loop
Splitting the agent loop into single-purpose functions makes it clean and testable:
1. **`reason_next_step(goal, observations)` (Think):** Pure decision step—looks at the goal + observations gathered so far and decides either `("tool_name", "arg")` or `("final_answer", "...")`.
2. **`execute_tool(tool_name, arg)` (Act):** Dispatches the requested tool function and captures its `return` value.
3. **`run_agent(goal, max_steps)` (Loop):** Repeats **Think -> Act -> Observe** up to `max_steps`, appending each observation so the next Think step sees what happened!

### Pure Functions vs. Side-Effect Functions
- **Pure functions** (`reason_next_step`) always produce the same output for the same inputs and change nothing outside—trivial to unit-test.
- **Side-effect functions** (restarting servers, writing DB rows, sending emails) alter external state and should sit behind validation and approval gates.

---

## Part 3: Walkthrough of `example_03.py`

In [example_03.py](example_03.py):
1. **Part A (`Simple Function Demo`):** Calls `calculate_discounted_price(100.0)` with its default `discount_percent=10`, then overrides it with a keyword argument `discount_percent=25`.
2. **Part B (`Modular ReAct Agent Loop`):**
   - Step 1: `observations` is `[]`. `reason_next_step` sees `"billing"` in the goal -> returns `("check_health", "billing-api")`. `execute_tool` runs `tool_check_service_health("billing-api")` and appends `"degraded (503 errors: 12%)"`.
   - Step 2: `observations` now has 1 item containing `"degraded"`. `reason_next_step` returns `("check_deploy", "billing-api")`. `execute_tool` runs `tool_get_recent_deploy("billing-api")` and appends `"v2.14.0 deployed 10m ago by ci-bot"`.
   - Step 3: `observations` has 2 items -> `reason_next_step` returns `("final_answer", "Investigation complete: ...")`, and `run_agent` returns the final answer immediately!

---

## Part 4: Guide for `exercise_03.py`

In [exercise_03.py](exercise_03.py), you complete two helper functions:

1. **`format_observation(step, tool_name, result)`**
   - Return `f"[Step {step}] {tool_name} => {result}"`.

2. **`run_triage_once(email, issue)`**
   - Call the provided `tool_lookup_user_plan(email)` function and capture its returned string in `plan`.
   - Apply the exact branching order:
     - `plan == "enterprise"` and `"outage" in issue.lower()` -> `"P1_ESCALATE: enterprise outage"`
     - `plan == "enterprise"` -> `"P2_PRIORITY: enterprise support"`
     - anything else -> `f"P3_STANDARD: {plan} support"`

Run both files:
```bash
python module_01_python_agent_foundations/lessons/lesson_03_functions_and_the_agent_loop/example_03.py
python module_01_python_agent_foundations/lessons/lesson_03_functions_and_the_agent_loop/exercise_03.py
```

---

## Common Pitfalls

1. **Printing instead of returning:** A tool function that calls `print(result)` without `return result` passes `None` back to the agent loop.
2. **Mutable default arguments (`def f(items=[]):`):** Never use `[]` or `{}` as a default parameter value—Python shares that single list across every call! Use `items: list[str] | None = None` and create `[]` inside the function.
3. **One giant 100-line `main()` function:** Break reasoning, tool dispatch, and looping into small functions with clear docstrings.

### Quick Check Questions
1. What does a Python function return if it has no `return` statement? *(Answer: `None`.)*
2. Why are docstrings and parameter type hints especially important on agent tool functions? *(Answer: LLM frameworks read them to build the tool schema and instructions seen by the model.)*
3. Why shouldn't you write `def add_obs(obs_list=[]):` in Python? *(Answer: Default mutable objects are shared across calls instead of creating a fresh list each time.)*
