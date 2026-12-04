# Lesson 19: Cyclic State Graphs (`StateGraph` Architecture)

In earlier modules, your Python programs mostly moved in a straight line: Step 1 -> Step 2 -> Step 3 -> Done. Real autonomous agents rarely succeed on the first try. A coding agent writes a patch, runs tests, sees a failure, and **loops back** to fix its own code. A retrieval agent drafts an answer, detects a missing citation, and **loops back** to search again.

In this lesson, you will build a working, bounded **cyclic state graph** from scratch—the exact core engine behind frameworks like **LangGraph**.

---

## Glossary: Key Terms Used in This Lesson (With Explanations & Examples)

| Term | Plain-English Explanation | Concrete Example |
| :--- | :--- | :--- |
| `{**state, ...}` (Dict Unpacking) | Creates a brand-new dictionary containing all key-value pairs from `state`, overwriting or adding the specified keys without mutating the original dict variable. | `new_s = {**s, "status": "paid"}` |
| Shallow List Copy (`list(s.get(...)) + [...]`) | Copies a list inside `state` before appending an item so earlier state snapshots still keep the old list untouched. | `trace = list(state.get("trace", [])) + ["plan"]` |
| Type Aliases (`NodeFn`, `RouterFn`) | Short, human-readable names assigned to complex type hints so function signatures stay clean and consistent. | `NodeFn = Callable[[dict[str, object]], dict[str, object]]` |
| `Callable[[ArgTypes], ReturnType]` | A `typing` hint meaning "any function or lambda that accepts `ArgTypes` and returns `ReturnType`." | `router: Callable[[dict[str, object]], str]` |
| `dict[str, object]` | A dictionary whose keys are strings (`str`) and whose values can be any Python value (`int`, `bool`, `str`, `list`, etc.). | `{"goal": "Recover api", "attempts": 0}` |
| `END` Sentinel | A special constant string (`"END"`) returned by a router or used as a fallback target to signal that the graph should stop. | `if state["healthy"]: return END` |
| Cyclic vs. Acyclic Graph (DAG) | An acyclic graph (DAG) only flows forward and can never revisit a node; a cyclic graph allows backward edges so nodes can retry or self-correct. | `"verify" -> "execute"` is a backward cycle |
| Recursion Limit (`max_steps`) | A hard safety counter checked before each node execution that raises `RuntimeError` if a cycle runs too many iterations. | `if steps >= max_steps: raise RuntimeError(...)` |
| Dispatch Table | A dictionary mapping string names (keys) to function objects (values), allowing dynamic lookup by name instead of long `if/elif` chains. | `self._nodes[current](state)` |
| `lambda` (Anonymous Function) | A compact single-expression inline function used when a full `def` block would add unnecessary boilerplate. | `lambda s: {**s, "status": "paid"}` |
| `dict.get(key, default)` | Safely looks up `key` in a dictionary and returns `default` instead of crashing with `KeyError` when `key` is absent. | `self._edges.get(current, END)` |
| `KeyError` vs. `RuntimeError` | `KeyError` means a requested dictionary key (like a missing node name) does not exist; `RuntimeError` means a valid execution rule failed (like hitting `max_steps`). | `raise KeyError(f"Unknown graph node '{current}'")` |
| `# type: ignore[arg-type]` | A comment directive telling static type checkers (`mypy`/`pyright`) to allow an expression whose runtime type is narrower than `object`. | `int(state["attempts"]) # type: ignore[arg-type]` |
| `if __name__ == "__main__":` | Python's entry-point guard: runs `main()` only when the file is executed directly, not when imported by another module or test. | `if __name__ == "__main__": main()` |

---

## Part 1: Core Python — Every Concept & Syntax Used in Lesson 19

### 1.1 `typing.Callable` and Type Aliases (`NodeFn`, `RouterFn`)
In Python, functions are **first-class objects**: you can store them in variables, pass them as arguments, and put them inside dictionaries. To annotate a parameter that expects a function, import `Callable` from `typing`:

```python
from typing import Callable

# Syntax: Callable[[ParamType1, ParamType2], ReturnType]
NodeFn = Callable[[dict[str, object]], dict[str, object]]
RouterFn = Callable[[dict[str, object]], str]
```

- The **outer brackets** `[...]` belong to `Callable[...]`.
- The **inner brackets** `[dict[str, object]]` list the parameter types (here, a single `dict[str, object]` argument).
- The second element after the comma is the **return type** (`dict[str, object]` for a node, `str` for a router).
- Assigning these to `NodeFn` and `RouterFn` creates **type aliases**—now `def add_node(self, name: str, fn: NodeFn) -> None:` is crystal clear.

Why `dict[str, object]`? Every Python value inherits from `object`, so `dict[str, object]` tells readers and type checkers: *"keys are always strings, and values may be mixed types like `int`, `bool`, `str`, or `list`."* Because static type checkers only know each value is an `object`, lines like `int(state["attempts"])` or `list(state["trace"])` include `# type: ignore[arg-type]` to keep strict static checks quiet when narrowing `object` at runtime.

### 1.2 Functions in Dictionaries (Dispatch Tables) and `lambda`
Instead of writing a giant `if step == "draft": ... elif step == "paid": ...` chain, you can store functions in a dictionary called a **dispatch table**:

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

Notice two syntax details here:
1. **`lambda s: {**s, "status": "paid"}`**: A `lambda` creates a small, unnamed function in one line (`s` is the parameter, and the expression after `:` is automatically returned).
2. **`("draft", "paid")`**: Parentheses with comma-separated strings create an immutable **tuple**, ideal for a fixed sequence of step names.

### 1.3 Immutable State Updates (`{**state, ...}`) vs. Shallow-Copy List Mutation
Every graph node takes the current `state` dictionary and returns an updated `state` dictionary:

```python
def execute_node(state: dict[str, object]) -> dict[str, object]:
    attempts = int(state["attempts"]) + 1
    healthy = attempts >= 2
    trace = list(state["trace"]) + [f"execute#{attempts}"]
    return {**state, "attempts": attempts, "healthy": healthy, "trace": trace}
```

Look closely at **both** copying techniques used here:
1. **Outer dictionary copy (`{**state, "attempts": attempts, ...}`):** The `**` operator unpacks every key-value pair from `state` into a brand-new dictionary, then any keys listed afterward (`"attempts"`, `"healthy"`, `"trace"`) replace the old values.
2. **Inner list copy (`list(state["trace"]) + [f"execute#{attempts}"]`):** Why not write `state["trace"].append(...)`? Because `{**state}` is a **shallow copy**—both the old dict and the new dict would still point to the **exact same list object in memory**! Calling `.append()` would silently mutate earlier snapshots. Wrapping with `list(...)` creates a fresh list, and `+ [...]` returns a new combined list.
3. **`state.get("trace", [])`:** On the very first node (`plan_node`), `"trace"` might not exist in `initial_state` yet. `.get("trace", [])` safely returns an empty list `[]` as a default instead of raising `KeyError`.

### 1.4 Class Structure, Private Attributes (`_`), and Default Arguments
`MiniStateGraph` stores its topology inside three private-by-convention instance attributes (prefixed with `_`):

```python
class MiniStateGraph:
    def __init__(self) -> None:
        self._nodes: dict[str, NodeFn] = {}
        self._edges: dict[str, str] = {}
        self._routers: dict[str, RouterFn] = {}
```

- `-> None` indicates the method returns nothing (`None`), used on `__init__` and `add_*` setup methods.
- `max_steps: int = 10` is a **default parameter**: callers can write `graph.run("plan", state)` (using `10`) or override it with `graph.run("plan", state, max_steps=8)`.
- `state = dict(initial_state)` makes a top-level copy at the start of `run()` so the caller's original `initial_state` dictionary is never accidentally modified.

### 1.5 `while` Loops, Sentinel Constants (`END`), and Guard Exceptions
A graph run has no fixed length ahead of time because cycles can repeat dynamically. That is why we use a **`while` loop** paired with a **sentinel** (`END = "END"`):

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

Notice the two distinct error types and why each is chosen:
- **`RuntimeError`** when `steps >= max_steps`: The graph structure is valid, but a runtime safety boundary (infinite loop guard) was reached. Checking `steps >= max_steps` **before** running the node ensures `max_steps=3` executes strictly 3 node calls, never 4.
- **`KeyError`** when `current not in self._nodes`: A lookup failure—an edge or router returned a node name that was never registered via `add_node()`.
- **`self._edges.get(current, END)`**: If a node has neither a router nor an outgoing fixed edge, `.get()` defaults to `END`, ending the run cleanly.

### 1.6 F-Strings, `" -> ".join(...)`, and `__name__ == "__main__"`
- **F-strings (`f"execute#{attempts}"`)**: Embed Python expressions inside `{...}` directly in strings.
- **`" -> ".join(final_state["trace"])`**: Concatenates a list of strings into one readable trace string (`plan -> execute#1 -> ...`) using `" -> "` as the separator.
- **`if __name__ == "__main__": main()`**: When Python runs a file directly, it sets `__name__` to `"__main__"`. When another script imports the file to reuse `MiniStateGraph`, `__name__` is the module name, so `main()` does not auto-run on import.

---

## Part 2: Agentic AI Concepts Explained Simply

### 2.1 Why Linear Chains Break Down
Early LLM pipelines were **chains** or **DAGs (Directed Acyclic Graphs)**: `prompt -> llm -> parser -> output`. A DAG can branch forward, but it **cannot loop backward**.

That breaks as soon as an agent faces real-world uncertainty:
- **Self-healing ops agent:** `plan -> execute -> verify -> (still broken? loop back to execute!) -> END`
- **Coding agent:** `write_patch -> run_tests -> (failing tests? loop back to write_patch with stderr!) -> END`
- **Grounded RAG agent:** `retrieve -> draft -> verify_citations -> (ungrounded claim? loop back to retrieve!) -> END`

### 2.2 Cyclic `StateGraph` Architecture (How Our Code Maps to LangGraph)
A **cyclic `StateGraph`** solves this by separating **computation** (nodes), **control flow** (edges & conditional routers), and **shared memory** (`state`):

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

1. **Shared State (`dict`):** Every node reads the current state and returns an updated state. No hidden global variables; every step is inspectable.
2. **Nodes (`add_node`):** Pure, single-responsibility steps (`plan`, `execute`, `verify`).
3. **Fixed Edges (`add_edge`):** Always move from `A` to `B` when no decision is needed.
4. **Conditional Routers (`add_conditional_edges`):** Small decision functions that inspect `state` and choose the next node—including backward jumps or `END`.
5. **Bounded Execution (`max_steps` / `recursion_limit`):** Because cycles can theoretically spin forever (for example, if a bug never gets fixed), every production graph runner enforces a hard step cap.

| Our `MiniStateGraph` (Lesson 19) | LangGraph Production Equivalent |
| :--- | :--- |
| `MiniStateGraph()` | `StateGraph(AgentState)` |
| `add_node("verify", verify_node)` | `graph.add_node("verify", verify_node)` |
| `add_edge("plan", "execute")` | `graph.add_edge("plan", "execute")` |
| `add_conditional_edges("verify", router)` | `graph.add_conditional_edges("verify", router)` |
| `END = "END"` | `from langgraph.graph import END` |
| `max_steps=8` | `app.invoke(state, config={"recursion_limit": 8})` |

---

## Part 3: Line-by-Line Walkthrough of `example_19.py`

1. **Lines 15–25 (Imports, Type Aliases, and `END`):** Imports `Callable`, defines `NodeFn` and `RouterFn` so every method signature documents its exact contract, and sets the terminal sentinel `END = "END"`.
2. **Lines 28–50 (`MiniStateGraph` Setup):** `__init__` creates three empty dictionaries (`_nodes`, `_edges`, `_routers`). `add_node`, `add_edge`, and `add_conditional_edges` populate those dictionaries.
3. **Lines 52–90 (`MiniStateGraph.run`):**
   - **Lines 66–68:** Shallow-copies `initial_state`, sets `current = entry_point`, and initializes `steps = 0`.
   - **Lines 71–77:** Loops `while current != END`. Checks `steps >= max_steps` (raises `RuntimeError`) and `current not in self._nodes` (raises `KeyError`) before touching the node.
   - **Lines 79–88:** Increments `steps`, executes `self._nodes[current](state)`, and updates `current` using `_routers` first or `_edges.get(current, END)` second.
   - **Line 90:** Once `current == END`, returns the final accumulated `state`.
4. **Lines 97–109 (Part A — Simple Node Map):** Defines a 2-key dictionary (`"draft"`, `"paid"`) of `lambda` functions using `{**s, ...}` and runs them in sequence over an order dict, printing each intermediate state.
5. **Lines 114–154 (Part B — Cyclic Remediation Graph):**
   - **`plan_node` (Lines 116–122):** Initializes `attempts=0`, `healthy=False`, and appends `"plan"` to a freshly copied `trace` list.
   - **`execute_node` (Lines 124–130):** Increments `attempts`, marks `healthy = (attempts >= 2)` (simulating a fix that succeeds on the second try), and records `"execute#1"` / `"execute#2"` in `trace`.
   - **`verify_node` (Lines 132–134):** Logs `"verify(ok=False)"` or `"verify(ok=True)"` in `trace`.
   - **`route_after_verify` (Lines 136–140):** Returns `END` when `state["healthy"]` is truthy, otherwise returns `"execute"` to cycle backward.
   - **Lines 142–154:** Wires the nodes, runs from `"plan"` with `max_steps=8`, and prints the 5-step cyclic trace:
     `plan -> execute#1 -> verify(ok=False) -> execute#2 -> verify(ok=True)`.

---

## Part 4: Step-by-Step Guide for `exercise_19.py`

In [exercise_19.py](exercise_19.py), you will implement `MiniGraph` so that both self-checks in `run_checks()` pass without modifying the assertions.

1. **`add_node(self, name, fn)`:** Store `fn` inside `self._nodes` under key `name`: `self._nodes[name] = fn`.
2. **`add_edge(self, src, dst)`:** Store the deterministic target `dst` inside `self._edges` under key `src`: `self._edges[src] = dst`.
3. **`add_conditional_edge(self, src, router)`:** Store the dynamic routing callable `router` inside `self._routers` under key `src`: `self._routers[src] = router`.
4. **`run(self, start, initial_state, max_steps=10)`:**
   - Initialize `state = dict(initial_state)`, `current = start`, `steps = 0`.
   - Loop `while current != END:`.
   - **First check:** `if steps >= max_steps: raise RuntimeError("Recursion limit exceeded")`.
   - (Optional good practice: `if current not in self._nodes: raise KeyError(current)`.)
   - Increment `steps += 1`, then run the node: `state = self._nodes[current](state)`.
   - Compute the next node: if `current in self._routers`, call `self._routers[current](state)`; otherwise use `self._edges.get(current, END)`.
   - After the loop exits, `return state`.
5. **What `run_checks()` verifies:**
   - **Check 1:** Registers an `"inc"` node and a conditional self-loop (`END` once `n >= 3`, else `"inc"`), starts at `{"n": 0}` with `max_steps=5`, and asserts `out["n"] == 3` after 3 iterations.
   - **Check 2:** Registers a `"loop"` node with an unconditional edge `"loop" -> "loop"` and asserts that `bad.run("loop", {}, max_steps=3)` raises `RuntimeError` instead of hanging forever.

Run both files to verify:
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
