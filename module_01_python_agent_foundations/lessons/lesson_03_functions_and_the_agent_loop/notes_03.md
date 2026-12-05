# Lesson 03: Functions, Parameters & The Think-Act-Observe Loop

---

## Glossary: Key Terms Used in This Lesson (With Explanations & Examples)

| Term | Plain-English Explanation | Concrete Example |
| :--- | :--- | :--- |
| **Function (`def`)** | A named, reusable block of code that takes inputs, does work, and returns a result. | `def add(a: int, b: int) -> int: return a + b` |
| **Parameter vs. Argument** | A **parameter** is the variable name in `def f(x):`; an **argument** is the value passed in `f("auth")`. | `service_name` = parameter; `"auth-api"` = argument |
| **Default Parameter** | Fallback value used automatically if the caller omits that argument. | `def price(p: float, disc: int = 10)` |
| **Keyword Argument** | Passing an argument explicitly by name so call sites stay readable in any order. | `calculate_discounted_price(100.0, discount_percent=25)` |
| **Return Value (`return`)** | Exits the function and hands a value back to the caller (unlike `print()`, which returns `None`). | `return "200 OK"` |
| **Docstring (`"""..."""`)** | Documentation right inside `def` explaining what the function does—read by both humans and LLM tool frameworks. | `"""Check health for a service."""` |
| **Local Scope** | Variables created inside a function exist *only* inside that function until it returns. | `summary = ...` inside `reason_next_step` |
| **Method Chaining** | Calling one string method right after another left-to-right. | `email.strip().lower()` |
| **Tuple Unpacking** | Splitting a returned `(a, b)` tuple directly into two named variables in one line. | `action, arg = reason_next_step(...)` |
| **`" \| ".join(items)`** | Joins a `list[str]` into one string with `" \| "` placed between every item. | `" \| ".join(["a", "b"])` -> `"a \| b"` |
| **ReAct Loop** | **Rea**soning + **Act**ing: an agent loop repeating **Think -> Act -> Observe** up to `max_steps`. | `reason_next_step` -> `execute_tool` -> `append` |
| **Agent Tool & Observation** | A Python function exposed to an agent (`tool_*`), and the string result (`observation`) it returns for the next step. | `observations.append(observation)` |

---

## Part 1: Core Python — Functions, Arguments, `return` & Scope

### 1.1 Why We Break Programs Into Functions
Imagine building an entire house out of one single giant brick—impossible to repair or test! Software works the same way: **functions** let you package each distinct job into a small, named unit with clear inputs and a clear output.

```python
def calculate_discounted_price(price: float, discount_percent: int = 10) -> float:
    """Return final price after applying `discount_percent` (defaults to 10%)."""
    discount_amount = price * (discount_percent / 100)
    return price - discount_amount
```
Read the header like an English sentence:
- `def` announces a new function named `calculate_discounted_price`.
- `price: float` is a **required parameter** (`:` + `float` documents its expected type).
- `discount_percent: int = 10` is an **optional parameter**—if the caller leaves it out, Python uses `10`. (Optional parameters must always follow required ones.)
- `-> float` tells readers what type the function returns.
- `"""..."""` is the **docstring** describing what the function does.

### 1.2 Positional vs. Keyword Arguments & `print()` vs. `return`
You can pass values by position (`calculate_discounted_price(100.0, 25)`) or explicitly by name (`calculate_discounted_price(100.0, discount_percent=25)`), which makes call sites self-documenting.

**The Single Most Common Mistake (`print` vs `return`):**
- `print("200 OK")` draws text on the terminal screen and hands **`None`** back to Python—other functions cannot read what was printed!
- `return "200 OK"` sends the string back into your program so another variable or function can inspect it.

### 1.3 Method Chaining, Local Scope & Mini-Preview of Containers
- **Method chaining:** `email.strip().lower()` executes left-to-right: `.strip()` returns a trimmed string, and `.lower()` immediately runs on that trimmed string.
- **Local scope:** Variables created inside a function live *only* inside that function while it runs. Passing data via parameters and `return` keeps functions independent and easy to test.
- **Container preview used in Lesson 03** *(covered deeply in Module 02)*:
  - **Lists (`[ ]`):** `observations: list[str] = []`, `observations.append(obs)`, `len(observations)`, `observations[0]`.
  - **Tuples (`(a, b)`):** `return ("check_health", "billing-api")` returns two values together (`-> tuple[str, str]`), unpacked via `action, arg = ...`.
  - **Dictionaries (`{k: v}`):** `statuses.get(name, "unknown")` looks up `name` safely without crashing if absent.
  - **`" | ".join(observations)`:** Glues a list of strings into one readable summary.
  - **`range(1, max_steps + 1)`:** Generates `1, 2, ..., max_steps` inclusive.

---

## Part 2: Agentic AI Concepts Explained Simply (With Examples & Output)

### 2.1 Functions ARE Agent Tools
In modern Agentic AI frameworks (Gemini Function Calling, OpenAI Tools, LangGraph, FastMCP), **every tool an AI agent can invoke is simply a Python function**:
- Its **function name** becomes the tool identifier.
- Its **parameter names & type hints** generate the JSON argument schema.
- Its **docstring** is literally read by the LLM to understand *when* and *how* to call the tool!

### 2.2 The ReAct Loop (`Think -> Act -> Observe`)
Instead of guessing an answer in one shot, an agent runs an iterative **ReAct** (**Rea**son + **Act**) loop:
1. **Think (`reason_next_step`):** Inspect the user's `goal` + `observations` collected so far and decide either `("tool_name", "arg")` or `("final_answer", "...")`.
2. **Act (`execute_tool`):** Run the chosen Python tool function—returning `"ERROR: Unknown tool ..."` instead of crashing if an invalid tool name appears.
3. **Observe (`observations.append(...)`):** Save the returned string into `observations` so the *next* Think step can react to newly discovered facts!

### 2.3 Example 1: Exposing a Tool Function & Returning Graceful Errors
Watch how a tool function returns an observation string and how `execute_tool` handles both known and unknown tool names safely:

```python
def tool_check_service_health(service_name: str) -> str:
    """Check current health status for a named microservice."""
    statuses = {"billing-api": "degraded (503 errors: 12%)"}
    return statuses.get(service_name, f"unknown service '{service_name}'")

def execute_tool(tool_name: str, arg: str) -> str:
    if tool_name == "check_health":
        return tool_check_service_health(arg)
    return f"ERROR: Unknown tool '{tool_name}'"

print("Known tool  ->", execute_tool("check_health", "billing-api"))
print("Unknown tool->", execute_tool("drop_db", "prod"))
```
**Output:**
```text
Known tool  -> degraded (503 errors: 12%)
Unknown tool-> ERROR: Unknown tool 'drop_db'
```

### 2.4 Example 2: A 2-Step ReAct Investigation (`Think -> Act -> Observe`)
See how Step 1's observation changes Step 2's decision:

```python
observations: list[str] = []

for step in range(1, 4):
    if len(observations) == 0:
        action, arg = ("check_health", "billing-api")
    elif "degraded" in observations[0] and len(observations) == 1:
        action, arg = ("check_deploy", "billing-api")
    else:
        print(f"[Step {step}] Final -> Root cause gathered: {' | '.join(observations)}")
        break

    print(f"[Step {step}] Think -> {action}({arg})")
    obs = "degraded (12%)" if action == "check_health" else "v2.14.0 deployed 10m ago"
    observations.append(obs)
    print(f"[Step {step}] Observe -> {obs}")
```
**Output:**
```text
[Step 1] Think -> check_health(billing-api)
[Step 1] Observe -> degraded (12%)
[Step 2] Think -> check_deploy(billing-api)
[Step 2] Observe -> v2.14.0 deployed 10m ago
[Step 3] Final -> Root cause gathered: degraded (12%) | v2.14.0 deployed 10m ago
```

---

## Practice: Run the Example & Exercise

All step-by-step code explanations, syntax notes, and worked examples are documented directly inside the Python files:

```bash
python module_01_python_agent_foundations/lessons/lesson_03_functions_and_the_agent_loop/example_03.py
python module_01_python_agent_foundations/lessons/lesson_03_functions_and_the_agent_loop/exercise_03.py
```

---

## Common Pitfalls

1. **Calling `print()` instead of `return` inside a tool:** Passes `None` back to `run_agent()`.
2. **Mutable default arguments (`def f(items=[]):`):** Never put `[]` or `{}` after `=` in `def`; Python shares that single container across every call!
3. **Forgetting `.lower()` before `"outage" in issue`:** `"API Outage"` fails a case-sensitive check.

### Quick Check Questions
1. Why does `run_agent` use `range(1, max_steps + 1)` instead of `range(1, max_steps)`? *(Answer: `range(1, stop)` excludes `stop`, so `+ 1` includes `max_steps`.)*
2. What does `" | ".join(["a", "b"])` produce? *(Answer: `"a | b"`.)*
3. Why does `tool_lookup_user_plan` use `plans.get(..., "free")`? *(Answer: Safely returns `"free"` when an email is missing instead of raising `KeyError`.)*
4. Why are docstrings and type hints critical on agent tool functions? *(Answer: Frameworks inspect them to build the schema and instructions sent to the LLM.)*
