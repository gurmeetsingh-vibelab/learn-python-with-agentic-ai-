# Lesson 19: Cyclic State Graphs (`StateGraph` Architecture)

In earlier modules, your Python programs mostly moved in a straight line: Step 1 -> Step 2 -> Step 3 -> Done. Real autonomous agents rarely succeed on the first try. A coding agent writes a patch, runs tests, sees a failure, and **loops back** to fix its own code. A retrieval agent drafts an answer, detects a missing citation, and **loops back** to search again.

In this lesson, you will build a working, bounded **cyclic state graph** from scratch—the exact core engine behind frameworks like **LangGraph**. Think of this as building your own mini-orchestrator so there is zero magic when you move to production agent frameworks.

---

## Glossary: Key Terms Used in This Lesson (With Explanations & Examples)

| Term | Plain-English Explanation | Concrete Example |
| :--- | :--- | :--- |
| `{**state, ...}` (Dict Unpacking) | Creates a brand-new dictionary containing all key-value pairs from `state`, overwriting or adding the specified keys without mutating the original dict variable. | `new_s = {**s, "status": "paid"}` |
| Shallow List Copy (`list(s.get(...)) + [...]`) | Copies a list inside `state` before appending an item so earlier state snapshots still keep the old list untouched. | `trace = list(state.get("trace", [])) + ["plan"]` |
| `dict(initial_state)` Shallow Copy | Creates a new top-level dictionary copy of `initial_state` at the start of `run()` so the caller's original dictionary is never overwritten. | `state = dict(initial_state)` |
| Type Aliases (`NodeFn`, `RouterFn`) | Short, human-readable names assigned to complex type hints so function signatures stay clean and consistent. | `NodeFn = Callable[[dict[str, object]], dict[str, object]]` |
| `Callable[[ArgTypes], ReturnType]` | A `typing` hint meaning "any function or lambda that accepts `ArgTypes` and returns `ReturnType`." | `router: Callable[[dict[str, object]], str]` |
| `dict[str, object]` | A dictionary whose keys are strings (`str`) and whose values can be any Python value (`int`, `bool`, `str`, `list`, etc.). | `{"goal": "Recover api", "attempts": 0}` |
| `END` Sentinel | A special constant string (`"END"`) returned by a router or used as a fallback target to signal that the graph should stop. | `if state["healthy"]: return END` |
| Cyclic vs. Acyclic Graph (DAG) | An acyclic graph (DAG) only flows forward and can never revisit a node; a cyclic graph allows backward edges so nodes can retry or self-correct. | `"verify" -> "execute"` is a backward cycle |
| Recursion Limit (`max_steps`) | A hard safety counter checked before each node execution that raises `RuntimeError` if a cycle runs too many iterations. | `if steps >= max_steps: raise RuntimeError(...)` |
| Dispatch Table | A dictionary mapping string names (keys) to function objects (values), allowing dynamic lookup by name instead of long `if/elif` chains. | `self._nodes[current](state)` |
| `lambda` (Anonymous Function) | A compact single-expression inline function used when a full `def` block would add unnecessary boilerplate. | `lambda s: {**s, "status": "paid"}` |
| `tuple` Sequence | An immutable, ordered sequence written with parentheses—ideal for fixed step lists that should not be modified at runtime. | `for step_name in ("draft", "paid"):` |
| `dict.get(key, default)` | Safely looks up `key` in a dictionary and returns `default` instead of crashing with `KeyError` when `key` is absent. | `self._edges.get(current, END)` |
| `KeyError` vs. `RuntimeError` | `KeyError` means a requested dictionary key (like a missing node name) does not exist; `RuntimeError` means a valid execution rule failed (like hitting `max_steps`). | `raise KeyError(f"Unknown graph node '{current}'")` |
| F-String & `" -> ".join(...)` | F-strings embed Python expressions inside `{...}`; `.join()` glues a list of strings together with a chosen separator. | `" -> ".join(final_state["trace"])` |
| `# type: ignore[arg-type]` | A comment directive telling static type checkers (`mypy`/`pyright`) to allow an expression whose runtime type is narrower than `object`. | `int(state["attempts"]) # type: ignore[arg-type]` |
| `if __name__ == "__main__":` | Python's entry-point guard: runs `main()` only when the file is executed directly, not when imported by another module or test. | `if __name__ == "__main__": main()` |

---

## Part 1: Core Python — Every Concept & Syntax Used in Lesson 19

### 1.1 `typing.Callable` and Type Aliases (`NodeFn`, `RouterFn`)
In Python, functions are **first-class objects**: you can store them in variables, pass them as arguments to other functions, and put them inside dictionaries just like strings or numbers. When a method accepts a function as an argument, we annotate that parameter using `Callable` from the built-in `typing` module:

```python
from typing import Callable

# Syntax: Callable[[ParamType1, ParamType2], ReturnType]
NodeFn = Callable[[dict[str, object]], dict[str, object]]
RouterFn = Callable[[dict[str, object]], str]
```

Let's read those brackets from left to right so they feel completely natural:
- The **outer brackets** `[...]` belong to `Callable[...]`. Inside them are always two parts separated by a comma: `[parameter_types], return_type`.
- The **inner brackets** `[dict[str, object]]` list the parameter types. Here, both `NodeFn` and `RouterFn` take **one** argument: a dictionary whose keys are strings and whose values can be any Python object.
- The **return type** comes after the comma: a node returns an updated state dictionary (`dict[str, object]`), while a router returns the next node's name (`str`).
- Assigning these expressions to `NodeFn` and `RouterFn` creates **type aliases**. Instead of repeating `Callable[[dict[str, object]], dict[str, object]]` everywhere, we can write `def add_node(self, name: str, fn: NodeFn) -> None:`.

**Why `dict[str, object]`?** Every Python value (integers, booleans, strings, lists) inherits from `object`. Writing `dict[str, object]` tells readers and type checkers: *"keys are always strings, and values may be mixed types."* Because static type checkers (`mypy`/`pyright`) only know each value is a generic `object`, lines like `int(state["attempts"])` or `list(state["trace"])` include `# type: ignore[arg-type]` so strict static checks stay happy while we narrow `object` at runtime.

### 1.2 Functions in Dictionaries (Dispatch Tables) and `lambda`
Beginner code often uses a long `if / elif / elif` chain to decide which function to run for a given step name. A cleaner, extensible pattern is a **dispatch table**—a dictionary that maps string names to function objects:

```python
simple_nodes = {
    "draft": lambda s: {**s, "status": "paid"},
    "paid": lambda s: {**s, "status": "shipped"},
}

order = {"id": "ORD-1", "status": "new"}
for step_name in ("draft", "paid"):
    # 1. Look up the function object: simple_nodes[step_name]
    # 2. Call it immediately with `(order)`
    order = simple_nodes[step_name](order)
```

Look closely at three small but mighty syntax pieces here:
1. **`lambda s: {**s, "status": "paid"}`**: `lambda` creates a compact, single-expression anonymous function. The variable before `:` (`s`) is the parameter, and the expression after `:` is automatically evaluated and returned—no `return` keyword needed.
2. **`simple_nodes[step_name](order)`**: Notice the two sets of brackets/parentheses side by side! First `[step_name]` fetches the function object from the dictionary; then `(order)` invokes that function right away.
3. **`("draft", "paid")`**: Parentheses with comma-separated items create an immutable **tuple**, ideal when a sequence of steps is fixed.

### 1.3 Immutable State Updates (`{**state, ...}`) vs. Shallow-Copy List Mutation
Every graph node accepts the current `state` dictionary and returns an updated `state` dictionary:

```python
def execute_node(state: dict[str, object]) -> dict[str, object]:
    attempts = int(state["attempts"]) + 1
    healthy = attempts >= 2
    trace = list(state["trace"]) + [f"execute#{attempts}"]
    return {**state, "attempts": attempts, "healthy": healthy, "trace": trace}
```

Why do we write `{**state, ...}` and `list(state["trace"]) + [...]` instead of simply doing `state["attempts"] += 1` and `state["trace"].append(...)`?
1. **Outer dictionary unpacking (`{**state, "attempts": attempts, ...}`):** The `**` operator unpacks every key-value pair from `state` into a brand-new dictionary literal `{...}`. Any keys listed afterward (`"attempts"`, `"healthy"`, `"trace"`) overwrite the earlier values. The original `state` dictionary passed in is left untouched.
2. **Inner list shallow copy (`list(state["trace"]) + [...]`):** `{**state}` is only a **shallow copy**—if `"trace"` is a list, both the old dict and the new dict would point to the **exact same list object in memory**! Calling `.append(...)` would silently mutate earlier snapshots too (and `.append()` returns `None`, not the list). Wrapping with `list(...)` allocates a fresh list copy, and `+ [...]` returns a new combined list.
3. **Safe default lookup (`state.get("trace", [])`):** On the very first node (`plan_node`), `"trace"` may not exist in `initial_state` yet. Calling `.get("trace", [])` returns `[]` instead of crashing with `KeyError`.

### 1.4 Class Structure, Private Attributes (`_`), and Default Arguments
`MiniStateGraph` stores its nodes, fixed edges, and conditional routers in three instance attributes:

```python
class MiniStateGraph:
    def __init__(self) -> None:
        self._nodes: dict[str, NodeFn] = {}
        self._edges: dict[str, str] = {}
        self._routers: dict[str, RouterFn] = {}
```

- **Leading underscore (`_nodes`, `_edges`, `_routers`):** In Python, a single leading `_` is a strong convention meaning *"internal implementation detail—callers should use `add_node()`, `add_edge()`, and `run()` rather than mutating these dicts directly."*
- **`-> None`:** Annotates methods like `__init__` and `add_node` that perform an action and return `None`.
- **`max_steps: int = 10`:** A **default parameter**. Callers can omit it (`graph.run("plan", state)`, defaulting to `10`) or pass a custom limit (`graph.run("plan", state, max_steps=8)`).
- **`state = dict(initial_state)`:** Makes a top-level copy of the caller's starting dictionary at the beginning of `run()` so the caller's original dict is never altered.

### 1.5 `while` Loops, Sentinel Constants (`END`), and Guard Exceptions
Unlike a `for` loop over a fixed list, a cyclic graph does not know ahead of time how many steps it will take. That is why `run()` uses a **`while` loop** paired with a **sentinel constant** (`END = "END"`):

```python
while current != END:
    if steps >= max_steps:
        raise RuntimeError(f"Recursion limit ({max_steps}) reached at node '{current}'")
    if current not in self._nodes:
        raise KeyError(f"Unknown graph node '{current}'")

    steps += 1
    state = self._nodes[current](state)

    if current in self._routers:
        current = self._routers[current](state)
    else:
        current = self._edges.get(current, END)
```

Notice two crucial design choices here:
- **Checking `steps >= max_steps` *before* running the node:** If `max_steps=3`, checking before execution guarantees at most **3** node calls run (steps 0, 1, 2 -> at step 3, `3 >= 3` raises `RuntimeError`). Checking *after* would allow 4 executions!
- **`RuntimeError` vs. `KeyError`:** `RuntimeError` means the graph wiring is valid, but a runtime safety boundary (the cycle limit) was hit. `KeyError` means a lookup failure—an edge or router returned a node name that was never registered with `add_node()`.
- **`self._edges.get(current, END)`:** If a node has neither a router nor an outgoing fixed edge, `.get()` falls back to `END`, ending the `while` loop cleanly.

### 1.6 F-Strings, `" -> ".join(...)`, and `if __name__ == "__main__":`
- **F-strings (`f"execute#{attempts}"`):** Prefixing a string with `f` lets you embed Python expressions directly inside `{...}`.
- **`" -> ".join(final_state["trace"])`:** Joins a list of strings into one readable trace (`plan -> execute#1 -> verify(ok=False) -> ...`).
- **`if __name__ == "__main__": main()`:** Python sets `__name__` to `"__main__"` only when you execute a file directly. When another file or test imports `MiniStateGraph`, `__name__` is the module name, so `main()` stays quiet on import.

---

## Part 2: Agentic AI Concepts Explained Simply

### 2.1 Why Linear Chains Break Down
Early LLM pipelines were **chains** or **DAGs (Directed Acyclic Graphs)**: `prompt -> llm -> parser -> output`. A DAG can branch forward, but it **cannot loop backward**.

Real-world agents need feedback loops because tools fail, tests fail, and first drafts miss details:
- **Self-healing ops agent:** `plan -> execute -> verify -> (still broken? loop back to execute!) -> END`
- **Coding agent:** `write_patch -> run_tests -> (failing tests? loop back to write_patch with stderr!) -> END`
- **Grounded RAG agent:** `retrieve -> draft -> verify_citations -> (ungrounded claim? loop back to retrieve!) -> END`

### 2.2 Cyclic `StateGraph` Architecture (Mapping to LangGraph)
A **cyclic `StateGraph`** separates **computation** (nodes), **control flow** (edges & conditional routers), and **shared memory** (`state`):

```text
         ┌──────────────────────────────────────┐
         ▼                                      │
      [plan] ──▶ [execute] ──▶ [verify] ──(healthy == False)
                                  │
                            (healthy == True)
                                  │
                                  ▼
                                [END]
```

| Our `MiniStateGraph` (Lesson 19) | LangGraph Production Equivalent |
| :--- | :--- |
| `MiniStateGraph()` | `StateGraph(AgentState)` |
| `add_node("verify", verify_node)` | `graph.add_node("verify", verify_node)` |
| `add_edge("plan", "execute")` | `graph.add_edge("plan", "execute")` |
| `add_conditional_edges("verify", router)` | `graph.add_conditional_edges("verify", router)` |
| `END = "END"` | `from langgraph.graph import END` |
| `max_steps=8` | `app.invoke(state, config={"recursion_limit": 8})` |

### 2.3 Runnable Examples in Action

**Example 1: Self-Correcting Coding Agent Loop (`draft -> test -> loop`)**
```python
from example_19 import END, MiniStateGraph

def draft_patch(s: dict[str, object]) -> dict[str, object]:
    attempt = int(s["attempt"]) + 1  # type: ignore[arg-type]
    return {**s, "attempt": attempt, "trace": list(s["trace"]) + [f"draft#{attempt}"]}  # type: ignore[arg-type]

def run_tests(s: dict[str, object]) -> dict[str, object]:
    passed = int(s["attempt"]) >= 2  # type: ignore[arg-type]
    return {**s, "passed": passed, "trace": list(s["trace"]) + [f"test(ok={passed})"]}  # type: ignore[arg-type]

g = MiniStateGraph()
g.add_node("draft", draft_patch)
g.add_node("test", run_tests)
g.add_edge("draft", "test")
g.add_conditional_edges("test", lambda s: END if s["passed"] else "draft")

res = g.run("draft", {"attempt": 0, "passed": False, "trace": []}, max_steps=6)
print("Trace:", " -> ".join(res["trace"]))  # type: ignore[arg-type]
print("Final:", res)
```
Output:
```text
Trace: draft#1 -> test(ok=False) -> draft#2 -> test(ok=True)
Final: {'attempt': 2, 'passed': True, 'trace': ['draft#1', 'test(ok=False)', 'draft#2', 'test(ok=True)']}
```

**Example 2: Bounded Retry Guard Catching an Infinite Cycle (`max_steps`)**
```python
from example_19 import MiniStateGraph

bad = MiniStateGraph()
bad.add_node("plan", lambda s: {**s, "tries": int(s["tries"]) + 1})  # type: ignore[arg-type]
bad.add_edge("plan", "plan")  # Unconditional self-loop!

try:
    bad.run("plan", {"tries": 0}, max_steps=3)
except RuntimeError as err:
    print("Caught safety stop:", err)
```
Output:
```text
Caught safety stop: Recursion limit (3) reached at node 'plan'
```

---

## Practice: Run the Example & Exercise

Run the worked example first to observe both the simple dispatch table and the 5-step cyclic remediation trace, then complete `MiniGraph` in the exercise file until all assertions pass:

```bash
python module_07_graphs_mcp_and_hitl/lessons/lesson_19_cyclic_state_graphs_and_routers/example_19.py
python module_07_graphs_mcp_and_hitl/lessons/lesson_19_cyclic_state_graphs_and_routers/exercise_19.py
```

---

## Common Pitfalls

1. **Checking `steps > max_steps` after running the node instead of `steps >= max_steps` before:** If `max_steps=3`, checking afterward allows 4 executions before raising `RuntimeError`.
2. **Mutating nested lists inside `state` with `.append()`:** Because `{**state}` is a shallow copy, `state["trace"].append(...)` alters previous snapshots too. Always build a new list (`list(state.get("trace", [])) + [...]`).
3. **Forgetting `.get(current, END)` for terminal nodes:** If a node has no router and no fixed edge, `self._edges[current]` raises `KeyError` instead of cleanly terminating at `END`.
4. **Registering both a fixed edge and a router on the same source node:** Even though `_routers` takes precedence in `run()`, mixing both on the same node makes graph behavior confusing to read. Pick one transition mechanism per source node.

### Quick Check Questions
1. Why do cyclic state graphs outperform linear chains for self-correcting agents? *(Answer: They allow routing backward from verification or testing nodes to repair/retry nodes until checks pass.)*
2. Why must `steps >= max_steps` be checked *before* invoking `self._nodes[current](state)`? *(Answer: Checking before execution guarantees at most `max_steps` node calls run; checking afterward would permit `max_steps + 1` executions.)*
3. Why does `plan_node` write `list(state.get("trace", [])) + ["plan"]` instead of `state.get("trace", []).append("plan")`? *(Answer: `.append()` returns `None` and mutates an existing list in place across shallow dictionary copies, whereas `list(...) + [...]` creates a fresh list without side effects.)*
4. What is the difference between `KeyError` and `RuntimeError` inside `MiniStateGraph.run()`? *(Answer: `KeyError` flags an invalid/missing node name in `self._nodes`, while `RuntimeError` signals that a valid graph hit the `max_steps` cycle limit.)*
5. In `MiniStateGraph`, what happens if a node has neither a registered router nor an entry in `self._edges`? *(Answer: `self._edges.get(current, END)` returns `END`, so the `while` loop stops cleanly and returns `state`.)*
