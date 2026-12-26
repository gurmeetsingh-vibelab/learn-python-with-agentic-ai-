# Lesson 68: Cyclic State Graphs

**Lesson Goal:** Build a LangGraph-style `StateGraph` engine in pure Python using state-transition nodes, static and conditional edges, an `END` sentinel, self-correcting cycles, and a hard `max_steps` recursion guard.  
**Estimated Time:** 35–40 minutes  
**Prerequisites:** Modules 01–14 (functions, `Callable`, frozen dataclasses, `replace()`, dicts, `while` loops, custom exceptions)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| **State graph** | Workflow where steps are nodes and transitions are edges over shared state. | A subway map connecting stations by fixed or switchable tracks. | `graph = StateGraph("draft")` |
| **Node** | Function taking current state and returning updated state. | An assembly-line station that stamps one change onto a clipboard. | `def draft(s: State) -> State: ...` |
| **Static edge** | Unconditional arrow from node A straight to node B. | A one-way escalator that always drops you at the next floor. | `graph.add_edge("draft", "critique")` |
| **Conditional edge** | Router function choosing the next node based on state. | A railway switch that checks the ticket before picking a track. | `graph.add_conditional_edges("critique", router, path_map)` |
| `END` sentinel | Special marker constant meaning "stop executing the graph." | The "Terminus — Exit Train" sign at the final station. | `END = "__END__"` |
| **Cycle** | Directed path that loops back to an earlier node for refinement. | Revising an essay draft until the editor marks it ready. | `graph.add_edge("refine", "critique")` |
| **`max_steps` guard** | Hard ceiling on node executions to prevent infinite loops. | A referee blowing the whistle when overtime hits the limit. | `graph.run(state, max_steps=10)` |
| `RecursionLimitError` | Custom exception raised when `steps >= max_steps`. | Pulling the emergency brake before a train loops forever. | `raise RecursionLimitError(...)` |
| `replace(state, ...)` | Returns a modified copy of a frozen dataclass without mutating history. | Photocopying a form and editing the copy so the original stays intact. | `replace(state, score=3)` |

---

## Part 1: Core Python — Step by Step

### 1.1 Modeling Nodes as Pure State-Transition Functions
Every graph node follows one simple contract: accept a state snapshot, return the next state snapshot. Keeping state immutable (`@dataclass(frozen=True)`) makes every transition predictable, testable, and easy to checkpoint later.

```python
from dataclasses import dataclass, replace

@dataclass(frozen=True)
class S:
    count: int = 0

def bump(state: S) -> S:
    return replace(state, count=state.count + 1)

print(bump(S()))
```

**Exact output:**
```text
S(count=1)
```

### 1.2 Static Edges vs. Conditional Edge Routers
A **static edge** is just a dictionary entry mapping `source -> target`. A **conditional edge** pairs a `router(state) -> key` function with a `path_map` dictionary translating that key into the next node name (or `END`).

Keeping the router's return value as a symbolic string (`"revise"` / `"done"`) rather than hard-coding node names keeps the routing logic decoupled from the graph wiring.

### 1.3 Why `END` Is a Sentinel String
`END = "__END__"` is a constant the runner checks in its `while current != END:` loop. Registering a real node named `"__END__"` is explicitly forbidden so you can never accidentally trap the runner in a node disguised as the exit.

### 1.4 Bounding Cycles with `max_steps`
In a linear chain, termination is guaranteed because you never go backward. The moment you add a cycle (`refine -> critique -> refine`), a bug in your scoring logic or prompt can spin forever.

```python
while current != END:
    if steps >= max_steps:
        raise RecursionLimitError(f"Graph exceeded max_steps={max_steps} at node {current!r}")
    state = self._nodes[current](state)
    steps += 1
    current = self._next_node(current, state)
```

Notice the guard runs **before** executing the next node, so `max_steps=3` guarantees at most 3 node executions—never 4.

---

## Part 2: Agentic AI Connection

### 2.1 Replacing Linear Chains with Self-Correcting Workflows
Linear chains (`retrieve -> draft -> send`) fail silently when the first draft is weak, misses a policy rule, or produces invalid JSON. Cyclic agent graphs turn quality checks into first-class control flow:

```text
  [draft] ──▶ [critique] ──(score >= 3)──▶ [END]
                  ▲              │
                  │         (score < 3)
                  │              ▼
                  └────────── [refine]
```

Each loop iteration records its node name in `state.history`, giving you a built-in execution trace for debugging, evals, and UI progress displays.

### 2.2 Optional Bridge: Real `langgraph.graph.StateGraph`
Our zero-dependency `StateGraph` mirrors LangGraph's exact API shape. In a project where `langgraph` *is* installed (not imported in this module), the same graph looks like this:

```python
# Optional reference snippet — NOT imported or required in Module 15
from langgraph.graph import StateGraph, END

builder = StateGraph(DraftState)
builder.add_node("draft", draft_node)
builder.add_node("critique", critique_node)
builder.add_node("refine", refine_node)
builder.set_entry_point("draft")
builder.add_edge("draft", "critique")
builder.add_conditional_edges(
    "critique",
    route_after_critique,
    {"revise": "refine", "done": END},
)
builder.add_edge("refine", "critique")
app = builder.compile()
# app.invoke(initial_state, config={"recursion_limit": 10})
```

Understanding the 60-line stdlib version first means LangGraph feels transparent instead of magical.

---

## Part 3: Line-by-Line Walkthrough of `example_68.py`

1. **Sentinel & Exception (lines 10–14):** Defines `END = "__END__"` and `RecursionLimitError(RuntimeError)` for bounded cycle protection.
2. **`DraftState` (lines 17–26):** Frozen dataclass storing `ticket`, `draft`, `score`, `feedback`, `revisions`, and an immutable `history` tuple of visited node names.
3. **`StateGraph` Registration (lines 33–58):** Stores nodes in `_nodes`, static edges in `_static_edges`, and `(router, path_map)` pairs in `_conditional_edges`. Rejects duplicate node names, registering `END`, or mixing static + conditional edges on the same source node.
4. **`_next_node(...)` (lines 60–73):** Prefers `_conditional_edges`, validates that the router's returned key exists in `path_map`, otherwise falls back to `_static_edges`.
5. **`run(...)` (lines 75–97):** Validates `entry_point` and `max_steps >= 1`, loops until `current == END`, checks `steps >= max_steps` before every node call, appends the node name to `state.history`, and computes the next node.
6. **Self-Correction Nodes (lines 100–137):** `draft_node` writes a bare-bones reply, `critique_node` scores out of 3 (checking for apology and next step/ETA), `refine_node` patches one missing gap per pass, and `route_after_critique` returns `"done"` at `score >= 3` else `"revise"`.
7. **Wiring & Demo (lines 140–176):** Connects `draft -> critique -> (refine | END)` with `refine -> critique`, runs once with `max_steps=10` (succeeds in 6 steps), and once with `max_steps=3` (triggers `RecursionLimitError` cleanly).

**Verified output from `example_68.py`:**
```text
=== Cyclic Self-Correction Run ===
Visited nodes: draft -> critique -> refine -> critique -> refine -> critique
Total steps:   6
Revisions:     2
Final score:   3/3
Final draft:   Hi, we see your issue: checkout returns HTTP 503. Sorry for the disruption. Next step: engineering is deploying a fix (ETA 15 min).

=== Recursion Guard Demo (max_steps=3) ===
Caught safely: Graph exceeded max_steps=3 at node 'critique'
```

---

## Part 4: Common Errors & Fixes

All four error lines below were reproduced verbatim on Python 3.12.16:

### 1. Router returns a key missing from `path_map`
```text
KeyError: 'retry'
```
**Fix:** Ensure every string your router can return is present as a key in `path_map` (and consider using `Literal["revise", "done"]` type hints).

### 2. Trying to mutate a frozen state dataclass in place
```text
dataclasses.FrozenInstanceError: cannot assign to field 'x'
```
**Fix:** Never write `state.score = 3`. Return a new snapshot with `dataclasses.replace(state, score=3)`.

### 3. Edge points to an unregistered node name
```text
KeyError: 'refine'
```
**Fix:** Check spelling and make sure `graph.add_node("refine", refine_node)` is called before `graph.run(...)`.

### 4. Registering `None` instead of a callable node function
```text
TypeError: 'NoneType' object is not callable
```
**Fix:** Pass the function object itself (`draft_node`), not the result of calling it (`draft_node()`).

---

## Part 5: Quick Check Quiz & Mini Challenge

1. **What distinguishes a conditional edge from a static edge in a `StateGraph`?**
   <details><summary>Show Answer</summary>A static edge always jumps to the same target node, whereas a conditional edge runs a router function on the current state and looks up the target node in a <code>path_map</code>.</details>

2. **Why does `StateGraph.run()` check `steps >= max_steps` *before* calling the node?**
   <details><summary>Show Answer</summary>So that <code>max_steps</code> is a strict upper bound on executed nodes—preventing an extra side-effecting node call after the limit is already reached.</details>

3. **Why use a frozen dataclass with `replace()` instead of mutating a shared dict?**
   <details><summary>Show Answer</summary>Immutable snapshots preserve previous states safely, making retries, time-travel debugging, and checkpointing deterministic.</details>

4. **Why shouldn't a node function return `END` directly as the state?**
   <details><summary>Show Answer</summary>Nodes transform <i>state</i>; edge routers decide <i>control flow</i>. Keeping those responsibilities separate makes graphs composable and reusable.</details>

5. **In `example_68.py`, why did `Visited nodes` end on `critique` instead of `END`?**
   <details><summary>Show Answer</summary><code>END</code> is a stop sentinel, not a runnable node, so the loop exits before executing or appending it to <code>state.history</code>.</details>

### Mini Extension Challenge
Add a **fallback node** named `"escalate"` to `example_68.py`. Update `route_after_critique` so that if `state.revisions >= 2` and `state.score < 3`, the graph routes to `"escalate"` → `END` instead of looping forever.

---

## Run Commands

Run from the repository root (`learn-python-with-agentic-ai-`):

```bash
python3 module_15_graphs_mcp_and_hitl/lessons/lesson_68_cyclic_state_graphs/example_68.py
python3 module_15_graphs_mcp_and_hitl/lessons/lesson_68_cyclic_state_graphs/exercise_68.py
python3 module_15_graphs_mcp_and_hitl/lessons/lesson_68_cyclic_state_graphs/solution_68.py
```
