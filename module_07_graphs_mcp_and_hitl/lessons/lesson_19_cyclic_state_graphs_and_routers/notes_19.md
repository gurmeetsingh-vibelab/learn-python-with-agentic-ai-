# Lesson 19: Cyclic State Graphs (`StateGraph` Architecture)

---

## Part 1: Core Python — State Transitions, First-Class Functions & Directed Graphs

### 1.1 Functions as First-Class Objects & Dispatch Tables
In Python, a function is an object you can store in a variable, pass to another function, or keep inside a dictionary:
```python
def step_fetch(state: dict) -> dict:
    return {**state, "fetched": True}

def step_parse(state: dict) -> dict:
    return {**state, "parsed": True}

nodes = {"fetch": step_fetch, "parse": step_parse}
state = nodes["fetch"]({"url": "https://example.com"})
```

### 1.2 Immutable State Updates (`{**state, ...}`) & Copying Nested Lists
When a graph transitions through multiple nodes, returning `{**state, "key": new_val}` creates a shallow copy with the updated keys:
```python
trace = list(state.get("trace", [])) + ["execute"]
new_state = {**state, "attempts": state["attempts"] + 1, "trace": trace}
```
> **Subtle Python rule:** `{**state}` only shallow-copies the outer dict! If you do `state["trace"].append("execute")` directly on `state`, you mutate the old list in place. Always build a fresh list (`list(...) + [...]`) when you want clean step-by-step history!

### 1.3 Directed Graphs: Nodes, Fixed Edges & Conditional Routers
A **directed graph** consists of:
- **Nodes:** Named Python functions `node(state) -> updated_state`.
- **Fixed Edges (`src -> dst`):** Deterministic transitions (`"plan" -> "execute"`).
- **Conditional Routers (`src -> router(state) -> next_node`):** Dynamic decisions inspecting `state`—including **backward edges (cycles)** like `"verify" -> "execute"`!
- **`END` Sentinel:** A special string (`"END"`) telling the graph runner to stop and return the final `state`.
- **Recursion / Step Guard (`max_steps`):** Raises `RuntimeError` if a cycle runs past `max_steps`.

---

## Part 2: Why This Matters in Agentic AI

Early LLM frameworks built **DAGs (Directed Acyclic Graphs)** or linear chains (`prompt -> llm -> parser`). Linear chains break the moment an agent needs to **loop, retry, or self-correct**:
- Code-fixing agent: `write_patch -> run_tests -> (failed? loop back to write_patch!) -> END`
- RAG verifier agent: `retrieve -> draft -> verify -> (ungrounded? loop back to retrieve!) -> END`

**LangGraph's `StateGraph`** popularized cyclic state graphs in enterprise Agentic AI because:
1. Every node has one explicit contract: read `state`, return updated `state`.
2. Cycles are explicit and bounded (`recursion_limit`).
3. You can attach SQLite checkpointing and Human-in-the-Loop interrupts cleanly between *any* two nodes.

| Our `MiniStateGraph` | LangGraph Equivalent |
| :--- | :--- |
| `add_node(name, fn)` | `StateGraph.add_node(name, fn)` |
| `add_edge(src, dst)` | `StateGraph.add_edge(src, dst)` |
| `add_conditional_edges(src, router)` | `StateGraph.add_conditional_edges(src, router)` |
| `"END"` | `langgraph.graph.END` |
| `max_steps` | `config={"recursion_limit": ...}` |

---

## Part 3: Walkthrough of `example_19.py`

In [example_19.py](example_19.py):
1. **Part A (`Simple State Transition Basics`):** Runs a 2-step order workflow (`"draft"` -> `"paid"`) using dictionary lookup of lambdas.
2. **Part B (`Cyclic Agent StateGraph`):**
   - `MiniStateGraph.run(...)` tracks `current = entry_point` and `steps = 0`.
   - Execution trace for `goal="Recover checkout-api"`:
     1. `plan` -> sets `attempts=0, healthy=False` -> fixed edge to `execute`
     2. `execute` -> `attempts=1, healthy=False` -> fixed edge to `verify`
     3. `verify` -> `route_after_verify` sees `healthy=False` -> **cycles back to `execute`!**
     4. `execute` -> `attempts=2, healthy=True` -> fixed edge to `verify`
     5. `verify` -> `route_after_verify` sees `healthy=True` -> returns `END`!
   - Final trace: `plan -> execute#1 -> verify(ok=False) -> execute#2 -> verify(ok=True)`.

---

## Part 4: Guide for `exercise_19.py`

In [exercise_19.py](exercise_19.py), complete `MiniGraph`:
1. `add_node(name, fn)` -> `self._nodes[name] = fn`.
2. `add_edge(src, dst)` -> `self._edges[src] = dst`.
3. `add_conditional_edge(src, router)` -> `self._routers[src] = router`.
4. `run(start, initial_state, max_steps=10)`:
   - Loop `while current != END:`
   - Check `if steps >= max_steps: raise RuntimeError(...)` **before** executing the next node!
   - Increment `steps += 1`, run `state = self._nodes[current](state)`, then pick the next node from `self._routers` (if present) or `self._edges.get(current, END)`.

Run both files:
```bash
python module_07_graphs_mcp_and_hitl/lessons/lesson_19_cyclic_state_graphs_and_routers/example_19.py
python module_07_graphs_mcp_and_hitl/lessons/lesson_19_cyclic_state_graphs_and_routers/exercise_19.py
```

---

## Common Pitfalls

1. **Checking `steps > max_steps` after executing instead of `steps >= max_steps` before:** Runs `max_steps + 1` steps instead of stopping strictly at `max_steps`.
2. **Registering both an unconditional edge AND a conditional router on the same node:** Pick one per source node so routing stays unambiguous.
3. **Mutating nested lists inside `state` in place:** Always copy (`list(state["trace"]) + [...]`) so snapshots remain clean.

### Quick Check Questions
1. Why do cyclic state graphs beat linear chains for self-correcting agents? *(Answer: They allow looping back from verification/testing nodes to repair/retry nodes.)*
2. What happens if `route_after_verify` never returns `END` and `max_steps` is missing? *(Answer: Infinite loop.)*
3. What is `END` in a `StateGraph`? *(Answer: The terminal sentinel indicating the graph run is finished.)*
