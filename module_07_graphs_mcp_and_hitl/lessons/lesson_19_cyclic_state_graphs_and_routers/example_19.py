"""Lesson 19 Example: Cyclic State Graphs (Mini LangGraph Architecture).

WHAT WE ARE BUILDING:
  A self-contained cyclic state-machine engine (`MiniStateGraph`) and two
  progressive demonstrations:
  - Part A: How a Python dictionary maps string step names to functions (dispatch table)
    and updates state immutably with dictionary unpacking (`{**s, ...}`).
  - Part B: A full `MiniStateGraph` runner supporting fixed edges, conditional
    routers (including backward cycles), an `END` sentinel, and a strict
    `max_steps` recursion guard.

WHY IT MATTERS:
  Real agents (coding, RAG, ops) rarely succeed in one linear pass—they need
  to verify output, detect failures, and loop back to retry with bounded safety.

HOW IT WORKS:
  1. Nodes are registered in `self._nodes` (`dict[str, NodeFn]`).
  2. Transitions live in `self._edges` (fixed) or `self._routers` (conditional).
  3. `run()` loops `while current != END`, enforcing `steps >= max_steps` BEFORE
     each node call and updating `state` immutably on every step.

Run this file:
    python module_07_graphs_mcp_and_hitl/lessons/lesson_19_cyclic_state_graphs_and_routers/example_19.py
"""

# `Callable` lets us write type hints for variables/parameters that hold functions.
from typing import Callable

# Type aliases keep complex function signatures readable across the file:
# - A NodeFn takes a state dict (`dict[str, object]`) and returns a new state dict.
# - A RouterFn inspects a state dict and returns the next node's string name (or END).
NodeFn = Callable[[dict[str, object]], dict[str, object]]
RouterFn = Callable[[dict[str, object]], str]

# Sentinel constant marking the terminal stop state of any graph run.
# Using a named constant prevents typos like `"end"` vs `"END"`.
END = "END"


class MiniStateGraph:
    """Lightweight cyclic state-machine graph modeled after LangGraph's StateGraph."""

    def __init__(self) -> None:
        # Internal dispatch tables (leading `_` signals private implementation state):
        # 1. `_nodes`: maps node name -> node function `fn(state) -> new_state`
        # 2. `_edges`: maps source node -> fixed destination node name
        # 3. `_routers`: maps source node -> conditional router `fn(state) -> next_name`
        self._nodes: dict[str, NodeFn] = {}
        self._edges: dict[str, str] = {}
        self._routers: dict[str, RouterFn] = {}

    def add_node(self, name: str, fn: NodeFn) -> None:
        """Register a node function under a unique string name."""
        self._nodes[name] = fn

    def add_edge(self, src: str, dst: str) -> None:
        """Register an unconditional (deterministic) transition from `src` to `dst`."""
        self._edges[src] = dst

    def add_conditional_edges(self, src: str, router: RouterFn) -> None:
        """Register a dynamic router function evaluated after `src` finishes."""
        self._routers[src] = router

    def run(
        self,
        entry_point: str,
        initial_state: dict[str, object],
        max_steps: int = 10,
    ) -> dict[str, object]:
        """Execute the graph starting at `entry_point` until `END` or `max_steps`.

        Args:
            entry_point: Name of the first node to execute.
            initial_state: Starting payload dictionary (copied so caller is untouched).
            max_steps: Maximum node executions allowed before raising `RuntimeError`.
        """
        # Shallow-copy `initial_state` so running the graph never mutates caller's dict.
        state = dict(initial_state)
        current = entry_point
        steps = 0

        # Continue looping until a router or missing edge directs flow to `END`.
        while current != END:
            # Guard BEFORE running the next node so `max_steps=N` executes at most N nodes.
            if steps >= max_steps:
                raise RuntimeError(f"Recursion limit ({max_steps}) reached at node '{current}'")
            # Fail fast with KeyError if an edge/router points to an unregistered node.
            if current not in self._nodes:
                raise KeyError(f"Unknown graph node '{current}'")

            steps += 1
            # Look up the callable for `current`, invoke it with `state`, and rebind `state`.
            state = self._nodes[current](state)

            # Decide the next node: conditional router takes priority over fixed edge.
            # If neither exists, `.get(current, END)` safely terminates at `END`.
            if current in self._routers:
                current = self._routers[current](state)
            else:
                current = self._edges.get(current, END)

        return state


def main() -> None:
    # ------------------------------------------------------------------
    # PART A: Simple State-Machine Node Map Basics
    # ------------------------------------------------------------------
    print("=== PART A: SIMPLE STATE TRANSITION BASICS ===")
    # `{**s, "status": "paid"}` unpacks all key-value pairs from `s` into a brand-new
    # dict and overwrites `"status"`. The original dict `s` is left unmodified.
    simple_nodes = {
        "draft": lambda s: {**s, "status": "paid"},
        "paid": lambda s: {**s, "status": "shipped"},
    }
    order = {"id": "ORD-1", "status": "new"}
    # Iterate over a fixed 2-item tuple of step names in sequence.
    for step_name in ("draft", "paid"):
        order = simple_nodes[step_name](order)
        print(f"After '{step_name}': {order}")
    print()

    # ------------------------------------------------------------------
    # PART B: Cyclic Agent StateGraph (plan -> execute -> verify -> loop!)
    # ------------------------------------------------------------------
    print("=== PART B: CYCLIC AGENT STATE GRAPH ===")

    def plan_node(state: dict[str, object]) -> dict[str, object]:
        # `state.get("trace", [])` returns `[]` if `"trace"` isn't in `state` yet.
        # `list(...) + ["plan"]` builds a fresh list instead of mutating in place.
        # `# type: ignore[arg-type]` silences mypy because `dict[str, object]` values
        # are typed broadly as `object` rather than `list[str]`.
        trace = list(state.get("trace", [])) + ["plan"]  # type: ignore[arg-type]
        return {**state, "attempts": 0, "healthy": False, "trace": trace}

    def execute_node(state: dict[str, object]) -> dict[str, object]:
        # Convert `state["attempts"]` via `int(...)` so arithmetic is explicit and safe.
        attempts = int(state["attempts"]) + 1  # type: ignore[arg-type]
        # Attempt 1 only restarts worker; Attempt 2 also flushes stale cache -> healthy!
        healthy = attempts >= 2
        trace = list(state["trace"]) + [f"execute#{attempts}"]  # type: ignore[arg-type]
        return {**state, "attempts": attempts, "healthy": healthy, "trace": trace}

    def verify_node(state: dict[str, object]) -> dict[str, object]:
        trace = list(state["trace"]) + [f"verify(ok={state['healthy']})"]  # type: ignore[arg-type]
        return {**state, "trace": trace}

    def route_after_verify(state: dict[str, object]) -> str:
        # Conditional router: inspect `state` and either stop (END) or cycle backward.
        if state["healthy"]:
            return END
        return "execute"  # Cycle back to execute for another remediation attempt!

    graph = MiniStateGraph()
    graph.add_node("plan", plan_node)
    graph.add_node("execute", execute_node)
    graph.add_node("verify", verify_node)
    # Fixed edges: plan -> execute -> verify
    graph.add_edge("plan", "execute")
    graph.add_edge("execute", "verify")
    # Conditional edge: verify -> END (if healthy) OR verify -> execute (cycle!)
    graph.add_conditional_edges("verify", route_after_verify)

    final_state = graph.run("plan", {"goal": "Recover checkout-api"}, max_steps=8)
    print("Graph execution trace:", " -> ".join(final_state["trace"]))  # type: ignore[arg-type]
    print("Final state:", final_state)


# Standard Python entry-point guard: run `main()` only when executed directly,
# not when imported as a module by another script or test suite.
if __name__ == "__main__":
    main()
