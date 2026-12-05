"""Lesson 19 Exercise: Implement a Cyclic MiniGraph with Recursion Guard.

WHAT WE ARE BUILDING:
  Your own `MiniGraph` cyclic state-graph runner supporting `add_node`, `add_edge`,
  `add_conditional_edge`, and `run(..., max_steps=10)`.

WHY IT MATTERS:
  Understanding how nodes, routers, and recursion limits work under the hood
  removes all mystery from LangGraph's `StateGraph` and `recursion_limit`.

HOW IT WORKS:
  1. Store node functions in `self._nodes`, fixed transitions in `self._edges`,
     and dynamic routers in `self._routers`.
  2. In `run()`, loop `while current != END`: check `steps >= max_steps` BEFORE
     invoking `self._nodes[current](state)`, then pick the next node from
     `_routers` (if present) or `_edges.get(current, END)`.

How to solve:
1. Complete `MiniGraph` (`add_node`, `add_edge`, `add_conditional_edge`, `run`).
2. Run this file to verify:
       python module_07_graphs_mcp_and_hitl/lessons/lesson_19_cyclic_state_graphs_and_routers/exercise_19.py

Worked usage example (once implemented):
    >>> g = MiniGraph()
    >>> g.add_node("step", lambda s: {**s, "count": int(s["count"]) + 1})
    >>> g.add_conditional_edge("step", lambda s: END if int(s["count"]) >= 2 else "step")
    >>> g.run("step", {"count": 0}, max_steps=5)
    {'count': 2}
"""

from typing import Callable

# Sentinel string returned by routers (or defaulted by `.get(current, END)`)
# to tell `MiniGraph.run()` when execution should terminate.
END = "END"


class MiniGraph:
    """Minimal cyclic state graph with fixed edges, conditional routers, and step guard."""

    def __init__(self) -> None:
        # `_nodes` maps node_name -> function(state) -> updated_state.
        # `_edges` maps source_node -> fixed next_node_name.
        # `_routers` maps source_node -> router(state) -> next_node_name.
        self._nodes: dict[str, Callable[[dict[str, object]], dict[str, object]]] = {}
        self._edges: dict[str, str] = {}
        self._routers: dict[str, Callable[[dict[str, object]], str]] = {}

    def add_node(self, name: str, fn: Callable[[dict[str, object]], dict[str, object]]) -> None:
        """Register node function `fn` under `name`.

        Example:
            graph.add_node("inc", lambda s: {**s, "n": int(s["n"]) + 1})
        """
        # TODO: Store `fn` in `self._nodes`
        raise NotImplementedError("Implement add_node()")

    def add_edge(self, src: str, dst: str) -> None:
        """Connect `src` unconditionally to `dst`.

        Example:
            graph.add_edge("plan", "execute")  # Always move from "plan" to "execute"
        """
        # TODO: Store `dst` in `self._edges`
        raise NotImplementedError("Implement add_edge()")

    def add_conditional_edge(self, src: str, router: Callable[[dict[str, object]], str]) -> None:
        """Connect `src` to a `router(state) -> next_node_name` function.

        Example:
            graph.add_conditional_edge("inc", lambda s: END if int(s["n"]) >= 3 else "inc")
        """
        # TODO: Store `router` in `self._routers`
        raise NotImplementedError("Implement add_conditional_edge()")

    def run(self, start: str, initial_state: dict[str, object], max_steps: int = 10) -> dict[str, object]:
        """Run the graph from `start` until reaching 'END', raising RuntimeError if `max_steps` is exceeded.

        Step-by-step hints:
        1. `state = dict(initial_state)`, `current = start`, `steps = 0`.
           (Shallow-copy `initial_state` so the caller's original dict is not mutated.)
        2. `while current != END:`
           - Check `if steps >= max_steps: raise RuntimeError("Recursion limit exceeded")`
             BEFORE running the node so at most `max_steps` executions happen.
           - Increment `steps += 1`
           - Update `state = self._nodes[current](state)`
           - Choose next: `self._routers[current](state)` if `current in self._routers` else `self._edges.get(current, END)`
             (Conditional routers take precedence over fixed edges; missing edges default to `END`.)
        3. Return `state`.

        Example trace for `inc` looping 3 times (`n` starts at 0):
            Step 1: n=0 -> n=1 -> router returns "inc"
            Step 2: n=1 -> n=2 -> router returns "inc"
            Step 3: n=2 -> n=3 -> router returns END -> returns {"n": 3}
        """
        # TODO: Implement run
        raise NotImplementedError("Implement run()")


def run_checks() -> None:
    """Self-test checks: do not modify these assertions."""
    # Check 1: Conditional cycle runs until `n >= 3`, then exits via `END`.
    g = MiniGraph()
    g.add_node("inc", lambda s: {**s, "n": int(s["n"]) + 1})  # type: ignore[arg-type]
    g.add_conditional_edge("inc", lambda s: END if int(s["n"]) >= 3 else "inc")  # type: ignore[arg-type]

    out = g.run("inc", {"n": 0}, max_steps=5)
    assert out["n"] == 3  # 3 iterations (0->1->2->3) within max_steps=5

    # Check 2: Verify an unbounded cycle (`loop -> loop`) stops at `max_steps` with RuntimeError.
    bad = MiniGraph()
    bad.add_node("loop", lambda s: s)
    bad.add_edge("loop", "loop")
    try:
        bad.run("loop", {}, max_steps=3)
        raise AssertionError("Expected RuntimeError on infinite graph loop")
    except RuntimeError:
        pass  # Expected: guard triggered once `steps` reached `max_steps=3`
    print("All Lesson 19 checks passed!")


if __name__ == "__main__":
    run_checks()
