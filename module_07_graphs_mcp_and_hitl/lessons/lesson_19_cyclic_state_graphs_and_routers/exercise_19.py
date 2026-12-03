"""Lesson 19 Exercise: Implement a Cyclic MiniGraph with Recursion Guard.

Goal:
Practice storing node functions and routers in dictionaries, transitioning immutable
state copies step by step, and enforcing a strict `max_steps` cycle limit.

How to solve:
1. Complete `MiniGraph` (`add_node`, `add_edge`, `add_conditional_edge`, `run`).
2. Run this file to verify:
       python module_07_graphs_mcp_and_hitl/lessons/lesson_19_cyclic_state_graphs_and_routers/exercise_19.py
"""

from typing import Callable

END = "END"


class MiniGraph:
    def __init__(self) -> None:
        self._nodes: dict[str, Callable[[dict[str, object]], dict[str, object]]] = {}
        self._edges: dict[str, str] = {}
        self._routers: dict[str, Callable[[dict[str, object]], str]] = {}

    def add_node(self, name: str, fn: Callable[[dict[str, object]], dict[str, object]]) -> None:
        """Register node function `fn` under `name`."""
        # TODO: Store `fn` in `self._nodes`
        raise NotImplementedError("Implement add_node()")

    def add_edge(self, src: str, dst: str) -> None:
        """Connect `src` unconditionally to `dst`."""
        # TODO: Store `dst` in `self._edges`
        raise NotImplementedError("Implement add_edge()")

    def add_conditional_edge(self, src: str, router: Callable[[dict[str, object]], str]) -> None:
        """Connect `src` to a `router(state) -> next_node_name` function."""
        # TODO: Store `router` in `self._routers`
        raise NotImplementedError("Implement add_conditional_edge()")

    def run(self, start: str, initial_state: dict[str, object], max_steps: int = 10) -> dict[str, object]:
        """Run the graph from `start` until reaching 'END', raising RuntimeError if `max_steps` is exceeded.

        Step-by-step hints:
        1. `state = dict(initial_state)`, `current = start`, `steps = 0`.
        2. `while current != END:`
           - If `steps >= max_steps`: `raise RuntimeError("Recursion limit exceeded")`
           - Increment `steps += 1`
           - Update `state = self._nodes[current](state)`
           - Choose next: `self._routers[current](state)` if `current in self._routers` else `self._edges.get(current, END)`
        3. Return `state`.
        """
        # TODO: Implement run
        raise NotImplementedError("Implement run()")


def run_checks() -> None:
    """Self-test checks: do not modify these assertions."""
    g = MiniGraph()
    g.add_node("inc", lambda s: {**s, "n": int(s["n"]) + 1})  # type: ignore[arg-type]
    g.add_conditional_edge("inc", lambda s: END if int(s["n"]) >= 3 else "inc")  # type: ignore[arg-type]

    out = g.run("inc", {"n": 0}, max_steps=5)
    assert out["n"] == 3

    # Verify infinite cycle triggers RuntimeError at max_steps
    bad = MiniGraph()
    bad.add_node("loop", lambda s: s)
    bad.add_edge("loop", "loop")
    try:
        bad.run("loop", {}, max_steps=3)
        raise AssertionError("Expected RuntimeError on infinite graph loop")
    except RuntimeError:
        pass
    print("All Lesson 19 checks passed!")


if __name__ == "__main__":
    run_checks()
