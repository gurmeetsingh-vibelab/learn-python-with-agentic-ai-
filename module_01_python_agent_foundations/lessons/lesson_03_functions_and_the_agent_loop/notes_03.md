# Lesson 03: Functions, Parameters & The Think-Act-Observe Loop

---

## Part 1: Core Python — Functions, Parameters & The Think-Act-Observe Loop

### What Is a Function?
A **function** is a reusable, named block of code that takes inputs (**parameters**), performs work, and hands back an output (**return value**). Think of it like a coffee machine: you pass in beans + water, and it returns coffee.

You define a function with `def`:
```python
def greet_user(name: str) -> str:
    """Return a friendly greeting for `name`."""
    return f"Hello, {name}!"

message = greet_user("Asha")
print(message)  # Hello, Asha!
```
Let's break down every part of that syntax:
- `def` tells Python you are defining a function.
- `greet_user` is the function name.
- `(name: str)` is the input parameter (with an optional type hint `: str` saying `name` should be text).
- `-> str` is a return type hint saying this function returns a string.
- `"""..."""` is a **docstring**—human-readable documentation describing what the function does.
- `return ...` sends the result back to whoever called the function.

### Default Parameters & Keyword Arguments
You can give a parameter a default value so callers can omit it:
```python
def create_alert(service: str, severity: str = "P3") -> str:
    return f"[{severity}] Alert for {service}"

print(create_alert("auth-api"))                  # [P3] Alert for auth-api
print(create_alert("db", severity="P1"))         # [P1] Alert for db (keyword argument)
```

### `print()` vs. `return` (Key Concept!)
- `print(x)` only displays `x` on the terminal screen—the rest of your program **cannot** use that value!
- `return x` hands the value back to your Python code so another variable or function can inspect it.

---

## Part 2: Why This Matters in Agentic AI

Every modern AI agent runs the **Think -> Act -> Observe** cycle (known as the **ReAct** loop):
1. **Think (Reason):** Inspect the user's goal + past observations and decide which tool to call next (or return the final answer).
2. **Act (Tool Call):** Call a Python function representing an external capability (database lookup, API health check, billing check).
3. **Observe:** Capture the tool function's `return` value and pass it into the next Think step.

### Why Function Docstrings & Type Hints Matter for LLMs
In Agentic frameworks (OpenAI Tools, Gemini Function Calling, LangGraph, FastMCP), **function names, parameter types, and docstrings are automatically sent to the LLM** so the model knows what each tool does and what arguments to pass!

```python
def lookup_order_status(order_id: str, include_items: bool = False) -> str:
    """Look up shipping status for a customer order ID (e.g., ORD-101)."""
    if order_id == "ORD-101":
        return "Shipped (ETA: 2 days)"
    return "Order not found"
```

### Pure Functions vs. Side-Effect Functions
- **Pure functions** (`reason_next_step(goal, observations)`) only compute and return a decision—easy to unit-test.
- **Side-effect functions** (sending emails, restarting servers, charging cards) change external systems and should be isolated behind approval checks.

---

## Part 3: Walkthrough of `example_03.py`

In [example_03.py](example_03.py):
1. **Part A (Simple Basics):** Shows a plain `calculate_discounted_price(price, discount_percent=10)` function demonstrating default parameters and `return` vs `print`.
2. **Part B (Modular ReAct Agent):**
   - `tool_check_service_health(service_name)` and `tool_get_recent_deploy(service_name)` act as agent **tools** (returning string observations).
   - `reason_next_step(goal, observations)` acts as the **Think** step, returning `(action, arg)`.
   - `execute_tool(tool_name, arg)` routes the tool name to the right Python function (**Act**).
   - `run_agent(goal, max_steps=5)` connects **Think -> Act -> Observe** inside a bounded `for` loop.

---

## Part 4: Guide for `exercise_03.py`

Open [exercise_03.py](exercise_03.py) and implement two functions:
1. `format_observation(step, tool_name, result)`:
   - Return an f-string formatted exactly as `"[Step <step>] <tool_name> => <result>"`.
2. `run_triage_once(email, issue)`:
   - Call the provided `tool_lookup_user_plan(email)` function and save its return value in `plan`.
   - Use `if`/`elif`/`else` with `plan == "enterprise"` and `"outage" in issue.lower()` to return the matching priority string.

Run `example_03.py` and `exercise_03.py`:
```bash
python module_01_python_agent_foundations/lessons/lesson_03_functions_and_the_agent_loop/example_03.py
python module_01_python_agent_foundations/lessons/lesson_03_functions_and_the_agent_loop/exercise_03.py
```

---

## Common Pitfalls

1. **Printing instead of returning:** If a tool calls `print("Shipped")` without `return "Shipped"`, it returns `None`, and the agent sees nothing!
2. **Putting all code in one giant block:** Splitting `reason_next_step()`, `execute_tool()`, and `run_agent()` into small functions makes debugging and testing easy.

### Quick Check Questions
1. What is the difference between `print()` and `return` inside a Python function?
2. Why do docstrings matter so much for Python functions exposed as AI agent tools?
3. What are the three phases of one ReAct iteration?
