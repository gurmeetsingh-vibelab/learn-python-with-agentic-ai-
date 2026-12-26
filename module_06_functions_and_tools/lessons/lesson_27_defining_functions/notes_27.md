# Lesson 27: Defining Functions

**Lesson Goal:** Turn repeated logic and diagnostic checks into reusable, documented Python functions using `def`, parameters, docstrings (`"""..."""`), `return`, and `None`.  
**Estimated Time:** 25 minutes  
**Prerequisites:** Modules 01–05 (`print()`, variables, `None`, strings, f-strings, `if`/`elif`/`else`, lists, dicts)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| `def` | Keyword that defines (creates) a reusable function. | Writing a recipe card before cooking. | `def check_health(name):` |
| **Parameter** | Variable name listed inside `def func(...)` that waits for input. | A blank slot on a printed form. | `def greet(agent_name):` |
| **Argument** | Actual value passed in when calling `func(...)`. | The name you actually write on the form. | `greet("SupportBot")` |
| **Docstring** | Triple-quoted description right under `def` explaining what the function does. | The label printed on a toolbox drawer. | `"""Return service health."""` |
| `.__doc__` | Built-in attribute storing a function's docstring text. | Reading the label on the drawer. | `check_health.__doc__` |
| `return` | Sends a value back to the caller and exits the function immediately. | Handing back a finished coffee cup. | `return len(text) // 4` |
| `None` | Python's "no value" object, returned automatically when a function has no `return`. | An empty receipt tray. | `if result is None:` |
| **Callable tool** *(AI)* | A named function an AI agent can invoke to inspect data or act on the world. | A wrench labeled "Check Checkout". | `check_service_health("billing")` |

---

## Part 1: Core Python — Step by Step

### 1.1 Defining and calling a function
A function is **defined** once with `def`, and does not run until you **call** it with parentheses `()`:
```python
def estimate_tokens(text):
    return len(text) // 4

count = estimate_tokens("Check checkout status")
print(count)
```
Output:
```text
5
```
Here `text` is the **parameter**, and `"Check checkout status"` is the **argument**.

### 1.2 Adding a docstring (`"""..."""`)
Always place a concise triple-quoted docstring on the very first line inside your function body. Python stores it on `.__doc__`:
```python
def check_ping(host):
    """Return a quick ping message for host."""
    return f"{host}: reachable"

print(check_ping.__doc__)
print(check_ping("api"))
```
Output:
```text
Return a quick ping message for host.
api: reachable
```

### 1.3 `return` vs `print()` (the #1 beginner confusion!)
`print()` only displays text on your screen — it does **not** hand a value back to your code. If a function uses `print()` without `return`, Python automatically returns `None`:
```python
def show_only(msg):
    print(f"LOG: {msg}")

def give_back(msg):
    return f"LOG: {msg}"

a = show_only("ready")
b = give_back("ready")
print("a =", a, "| b =", b)
```
Output:
```text
LOG: ready
a = None | b = LOG: ready
```
Rule of thumb: **compute and `return`** inside helper/tool functions, then let the caller decide whether to print, save, or pass that result onward.

### 1.4 Early `return` and returning `None`
`return` exits the function right away, which makes blank-input guards clean and flat:
```python
def find_code(message):
    if message.strip() == "":
        return None
    if "503" in message:
        return "critical"
    return "ok"

print(find_code("   "))
print(find_code("HTTP 503"))
```
Output:
```text
None
critical
```

---

## Part 2: Agentic AI Connection

AI agent frameworks (LangChain, LangGraph, OpenAI/Gemini tool calling, MCP servers) treat Python functions as **tools**. Two habits from this lesson power real agent systems immediately:
1. **Docstrings become tool descriptions.** When you inspect `check_service_health.__doc__`, you see the exact summary string an LLM reads to decide *when* to call that tool.
2. **Tools must `return` data, not just `print()` it.** If a diagnostic tool only prints `"DEGRADED (503)"` and returns `None`, the agent's reasoning loop receives `None` as its observation and goes blind!

```python
def check_ticket_flag(text):
    """Return 'urgent' when a ticket reports a 503 outage, else None."""
    if "503" in text:
        return "urgent"
    return None

obs = check_ticket_flag("Checkout 503")
print(f"Tool doc : {check_ticket_flag.__doc__}")
print(f"Tool obs : {obs}")
```
Output:
```text
Tool doc : Return 'urgent' when a ticket reports a 503 outage, else None.
Tool obs : urgent
```

---

## Part 3: Line-by-Line Walkthrough of `example_27.py`

1. **`check_service_health(service_name)`:**
   - Stores its plain-English description in a docstring on line 6.
   - Normalizes input with `.strip().lower()`.
   - Returns `None` if blank (early exit guard).
   - Returns specific status strings for `"checkout"` and `"billing"`, or an `"UNKNOWN"` fallback.
2. **`estimate_tokens(text)`:** Reusable helper encapsulating the `len(text) // 4` heuristic from Module 01.
3. **`log_agent_event(stage, detail)`:** Intentionally uses `print()` without `return` to prove its return value is `None`.
4. **Section 1 (`Tool Documentation`):** Prints `.__doc__` from two functions — showing how frameworks discover tool descriptions automatically.
5. **Section 2 (`Running Diagnostic Tools`):** Calls `check_service_health` with `"Checkout"`, `"billing"`, and `"   "`, saving each returned value in a variable.
6. **Section 3 (`Reusing a returned value`):** Passes `checkout_status` directly into `estimate_tokens(checkout_status)`.
7. **Section 4 (`print() vs return`):** Saves `log_result = log_agent_event(...)` and proves `log_result is None` is `True`.

### Execution Trace of `example_27.py`

| Call | Returned Value | Printed Side Effect |
| :--- | :--- | :--- |
| `check_service_health("Checkout")` | `"checkout: DEGRADED (HTTP 503 latency spike)"` | *(none)* |
| `check_service_health("billing")` | `"billing: HEALTHY (p95=42ms)"` | *(none)* |
| `check_service_health("   ")` | `None` | *(none)* |
| `estimate_tokens(checkout_status)` | `10` (`43 // 4`) | *(none)* |
| `log_agent_event("observe", checkout_status)` | `None` | `[OBSERVE] checkout: DEGRADED (HTTP 503 latency spike)` |

### Exact Output of `example_27.py`

```text
=== Tool Documentation ===
check_service_health: Return a health status summary for the given service name.
estimate_tokens     : Estimate token count using the rough 4-characters-per-token rule.

=== Running Diagnostic Tools ===
checkout: DEGRADED (HTTP 503 latency spike)
billing: HEALTHY (p95=42ms)
Blank input returned: None | is None: True

Observation length: 43 chars (~10 tokens)

=== print() vs return ===
[OBSERVE] checkout: DEGRADED (HTTP 503 latency spike)
Return value of log_agent_event: None | is None: True
```

---

## Part 4: Common Errors & Fixes

### 1. Calling a function with a missing argument
```python
def check(s): return s
check()
```
Error (Python 3.12):
```text
TypeError: check() missing 1 required positional argument: 's'
```
**Fix:** Pass every required argument (e.g., `check("checkout")`), or give the parameter a default value (Lesson 28).

### 2. Passing too many arguments
```python
def check(s): return s
check('a', 'b')
```
Error (Python 3.12):
```text
TypeError: check() takes 1 positional argument but 2 were given
```
**Fix:** Match the argument count to the parameter list in `def check(s):`.

### 3. Using `print()` instead of `return`, then calling `len()` on `None`
```python
def f(): print('hi')
len(f())
```
Error (Python 3.12):
```text
TypeError: object of type 'NoneType' has no len()
```
**Fix:** Use `return 'hi'` so the caller receives a string instead of `None`.

### 4. Forgetting the colon `:` at the end of `def`
```python
def check(s)
    return s
```
Error (Python 3.12):
```text
SyntaxError: expected ':' (<L27_missing_colon>, line 1)
```
**Fix:** Always end the `def` header line with `:`.

---

## Part 5: Quick Check Quiz

1. What is the difference between a **parameter** and an **argument**?
2. Where must a docstring be placed so Python stores it in `func.__doc__`?
3. If a function has no `return` statement, what value does it return?
4. Why is `return` better than `print()` for agent diagnostic tools?
5. What happens to lines written *after* a `return` statement inside the same branch?

<details>
<summary><b>Click to reveal answers</b></summary>

1. A parameter is the variable name in the `def` line (`service_name`); an argument is the actual value passed when calling it (`"Checkout"`).
2. As the very first statement (a triple-quoted string literal) inside the function body.
3. `None`.
4. Because the agent loop needs the returned value to inspect, count tokens, and feed into its next step; `print()` only writes to the terminal and returns `None`.
5. They are never executed — `return` exits the function immediately.

</details>

### Mini Extension Challenge
Add a new diagnostic tool `check_auth_status(region)` with a clear docstring to `example_27.py`, print its `.__doc__`, and call `estimate_tokens()` on its returned message.

---

## Run Commands

```bash
python3 module_06_functions_and_tools/lessons/lesson_27_defining_functions/example_27.py
python3 module_06_functions_and_tools/lessons/lesson_27_defining_functions/exercise_27.py
python3 module_06_functions_and_tools/lessons/lesson_27_defining_functions/solution_27.py
```
