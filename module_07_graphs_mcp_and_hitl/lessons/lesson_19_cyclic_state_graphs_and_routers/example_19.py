"""Lesson 19 Example: Cyclic State Graphs (Mini LangGraph Architecture).

Run this file:
    python module_07_graphs_mcp_and_hitl/lessons/lesson_19_cyclic_state_graphs_and_routers/example_19.py
"""

from typing import Callable

NodeFn = Callable[[dict[str, object]], dict[str, object]]
RouterFn = Callable[[dict[str, object]], str]
END = "END"


class MiniStateGraph:
    """Lightweight cyclic state-machine graph modeled after LangGraph's StateGraph."""

    def __init__(self) -> None:
        self._nodes: dict[str, NodeFn] = {}
        self._edges: dict[str, str] = {}
        self._routers: dict[str, RouterFn] = {}

    def add_node(self, name: str, fn: NodeFn) -> None:
        self._nodes[name] = fn

    def add_edge(self, src: str, dst: str) -> None:
        self._edges[src] = dst

    def add_conditional_edges(self, src: str, router: RouterFn) -> None:
        self._routers[src] = router

    def run(self, entry_point: str, initial_state: dict[str, object], max_steps: int = 10) -> dict[str, object]:
        state = dict(initial_state)
        current = entry_point
        steps = 0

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

        return state


def main() -> None:
    # ------------------------------------------------------------------
    # PART A: Simple State-Machine Node Map Basics
    # ------------------------------------------------------------------
    print("=== PART A: SIMPLE STATE TRANSITION BASICS ===")
    simple_nodes = {
        "draft": lambda s: {**s, "status": "paid"},
        "paid": lambda s: {**s, "status": "shipped"},
    }
    order = {"id": "ORD-1", "status": "new"}
    for step_name in ("draft", "paid"):
        order = simple_nodes[step_name](order)
        print(f"After '{step_name}': {order}")
    print()

    # ------------------------------------------------------------------
    # PART B: Cyclic Agent StateGraph (plan -> execute -> verify -> loop!)
    # ------------------------------------------------------------------
    print("=== PART B: CYCLIC AGENT STATE GRAPH ===")

    def plan_node(state: dict[str, object]) -> dict[str, object]:
        trace = list(state.get("trace", [])) + ["plan"]  # type: ignore[arg-type]
        return {**state, "attempts": 0, "healthy": False, "trace": trace}

    def execute_node(state: dict[str, object]) -> dict[str, object]:
        attempts = int(state["attempts"]) + 1  # type: ignore[arg-type]
        # Attempt 1 only restarts worker; Attempt 2 also flushes stale cache -> healthy!
        healthy = attempts >= 2
        trace = list(state["trace"]) + [f"execute#{attempts}"]  # type: ignore[arg-type]
        return {**state, "attempts": attempts, "healthy": healthy, "trace": trace}

    def verify_node(state: dict[str, object]) -> dict[str, object]:
        trace = list(state["trace"]) + [f"verify(ok={state['healthy']})"]  # type: ignore[arg-type]
        return {**state, "trace": trace}

    def route_after_verify(state: dict[str, object]) -> str:
        if state["healthy"]:
            return END
        return "execute"  # Cycle back to execute for another remediation attempt!

    graph = MiniStateGraph()
    graph.add_node("plan", plan_node)
    graph.add_node("execute", execute_node)
    graph.add_node("verify", verify_node)
    graph.add_edge("plan", "execute")
    graph.add_edge("execute", "verify")
    graph.add_conditional_edges("verify", route_after_verify)

    final_state = graph.run("plan", {"goal": "Recover checkout-api"}, max_steps=8)
    print("Graph execution trace:", " -> ".join(final_state["trace"]))  # type: ignore[arg-type]
    print("Final state:", final_state)


if __name__ == "__main__":
    main()
