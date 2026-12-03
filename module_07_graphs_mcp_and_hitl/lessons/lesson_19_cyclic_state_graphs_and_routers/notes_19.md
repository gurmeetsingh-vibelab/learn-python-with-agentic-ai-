# Lesson 19: Core Python — Cyclic State Graphs (`StateGraph` Architecture)

---

## Part 1: Core Python — State Transitions, Function Maps & Graph Routing

### Mental Model: What Is a State Graph?
Up to Module 06, our agent logic ran either in a straight line (`step 1 -> step 2 -> step 3`) or a single `while` loop.
Think of a real software workflow instead like a **subway map (a directed graph)**:
- **Nodes** are stations where work happens (each node is simply a Python function taking `state` and returning an updated `state` or partial update dict).
- **Edges** are tracks connecting one station to the next (`"plan" -> "execute"`).
- **Conditional Edges (Routers)** are track switches: a Python function inspects the current `state` and returns the **name of the next node** (`"retry"` vs. `"END"`).

Because a router can point **backward** to an earlier node (for example, `"verify" -> "execute"` if a test failed), this is called a **cyclic state graph**.

### First-Class Functions Stored in a Dictionary
In Python, functions are objects—just like strings or numbers. You can store them inside a dictionary mapped by node name:

```python
def step_a(state: dict) -> dict:
    return {**state, "count": state["count"] + 1}

nodes = {"step_a": step_a}
state = nodes["step_a"]({"count": 0})   # {'count': 1}
```
Notice `{**state, "count": ...}` creates a **new** dictionary with updated keys without mutating the old one in unexpected ways.

### Fixed Edges vs. Conditional Routers + Cycle Guards
- **Fixed Edge (`edges["plan"] = "execute"`):** After `"plan"`, always go to `"execute"`.
- **Conditional Edge (`routers["verify"] = check_fn`):** After `"verify"`, call `check_fn(state)` which returns `"execute"` (loop back!) or `"END"` (finish!).
- **Recursion / Step Limit (`max_steps`):** Every cyclic graph **must** enforce a hard step counter so a broken condition cannot loop forever.

---

## Part 2: Why This Matters in Agentic AI

Modern production agent frameworks (like **LangGraph**) moved away from rigid linear chains (`A -> B -> C`) to **cyclic `StateGraph`s** because real-world agents must:
1. **Self-correct:** Generate SQL or code -> run it -> see an error -> loop back to fix it -> re-verify.
2. **Branch deterministically:** If retrieved evidence confidence is low, route to a `"fallback_search"` node; if high, route to `"synthesize"`.
3. **Stay inspectable and checkpointable:** Because every node reads and returns one explicit `state` object, you can pause, log, or checkpoint at *any* node boundary!

How our `MiniStateGraph` maps directly to `LangGraph`:
| Our Pure Python Concept | LangGraph Equivalent |
| :--- | :--- |
| `StateGraph.add_node(name, fn)` | `graph.add_node(name, fn)` |
| `StateGraph.add_edge(src, dst)` | `graph.add_edge(src, dst)` |
| `StateGraph.add_conditional_edges(src, router)` | `graph.add_conditional_edges(src, router)` |
| `"END"` sentinel | `langgraph.graph.END` |
| `max_steps` guard | `config={"recursion_limit": ...}` |

---

## Part 3: Walkthrough of `example_19.py`

In [example_19.py](example_19.py):
1. **Part A (Simple State Machine Basics):** Models a tiny 2-node order workflow (`"draft" -> "paid" -> "END"`) using a dictionary of node functions and a `while current != "END":` loop.
2. **Part B (`MiniStateGraph` with Cyclic Self-Correction):**
   - Builds a reusable `MiniStateGraph` class supporting `add_node`, `add_edge`, `add_conditional_edges`, and `run(start_node, initial_state, max_steps)`.
   - Connects 3 agent nodes: `plan -> execute -> verify`.
   - `verify_node` checks whether the fix worked (`healthy == True`). On Attempt 1, `healthy` is `False` (first fix didn't clear cache), so `route_after_verify` routes **back** to `"execute"`! On Attempt 2, `"execute"` clears the cache, `"verify"` sees `healthy=True`, and `route_after_verify` returns `"END"`.

---

## Part 4: Guide for `exercise_19.py`

Open [exercise_19.py](exercise_19.py) and complete `MiniGraph`:
1. `add_node(self, name, fn)`: store `fn` in `self._nodes[name]`.
2. `add_edge(self, src, dst)`: store `self._edges[src] = dst`.
3. `add_conditional_edge(self, src, router)`: store `self._routers[src] = router`.
4. `run(self, start, initial_state, max_steps=10)`:
   - Start `current = start`, `state = dict(initial_state)`, `steps = 0`.
   - While `current != "END"`:
     - If `steps >= max_steps`: raise `RuntimeError("Graph recursion limit reached")`.
     - Increment `steps += 1`, look up `state = self._nodes[current](state)`.
     - Pick next node: check `self._routers[current](state)` if `current in self._routers`, else `self._edges.get(current, "END")`.
   - Return `state`.

Run `example_19.py` and `exercise_19.py`:
```bash
python module_07_graphs_mcp_and_hitl/lessons/lesson_19_cyclic_state_graphs_and_routers/example_19.py
python module_07_graphs_mcp_and_hitl/lessons/lesson_19_cyclic_state_graphs_and_routers/exercise_19.py
```

---

## Common Pitfalls

1. **Both a fixed edge AND a conditional router on the same source node:** A node should route via *either* a fixed edge OR a conditional router—never silently overwrite one with the other.
2. **No `max_steps` / recursion limit:** If a conditional router always returns `"execute"`, the graph hangs forever without a `max_steps` guard.
3. **Mutating shared nested lists inside `state` without copying:** When returning updated state, copy lists (`list(state["trace"]) + ["new"]`) so earlier snapshots stay intact!

### Quick Check Questions
1. Why are cyclic state graphs more expressive than linear chains for AI agents?
2. What is the difference between a fixed edge and a conditional edge router?
3. Why must every cyclic agent graph enforce a `recursion_limit` / `max_steps` guard?
