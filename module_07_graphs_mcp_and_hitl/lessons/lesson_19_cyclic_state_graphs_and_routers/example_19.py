"""Lesson 19 Example: Cyclic State Graphs (Mini LangGraph Architecture).

THE BIG PICTURE:
  This is Step 1 of 3 for Module 07's **MCP & HITL Ops Agent** (`project_mcp_hitl_ops_agent`).
  Step 1 (here) builds the cyclic state-graph engine; Step 2 adds decoupled MCP
  tools over JSON-RPC; Step 3 adds SQLite-backed Human-in-the-Loop (HITL) pause/resume.

THE PROBLEM WE ARE SOLVING:
  Real ops agents rarely fix an incident in one linear pass—they must execute a
  remediation step, verify whether the service recovered, and loop back to retry
  without risking an infinite loop.

HOW IT WORKS:
  - Part A: Dispatching ops-incident steps via a Python dict and updating state
    immutably with dictionary unpacking (`{**s, ...}`).
  - Part B: `MiniStateGraph` with fixed edges, conditional routers (backward cycles),
    an `END` sentinel, and a `max_steps` recursion guard.

Run:
    python module_07_graphs_mcp_and_hitl/lessons/lesson_19_cyclic_state_graphs_and_routers/example_19.py
"""

import sys
from typing import Callable  # `Callable` types variables/params that hold functions.

# Type aliases keep signatures readable: NodeFn transforms state; RouterFn picks next node.
NodeFn = Callable[[dict[str, object]], dict[str, object]]
RouterFn = Callable[[dict[str, object]], str]
END = "END"  # Sentinel constant marking terminal stop state (prevents `"end"` typos).


class MiniStateGraph:
    """Lightweight cyclic state-machine graph modeled after LangGraph's StateGraph."""

    def __init__(self) -> None:
        # Internal dispatch tables (leading `_` signals private implementation state):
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
        """Execute the graph from `entry_point` until `END` or `max_steps`."""
        state = dict(initial_state)  # Shallow copy so caller's dict is never mutated.
        current = entry_point
        steps = 0

        while current != END:
            # Guard BEFORE running the next node so `max_steps=N` runs at most N nodes.
            if steps >= max_steps:
                raise RuntimeError(f"Recursion limit ({max_steps}) reached at node '{current}'")
            if current not in self._nodes:
                raise KeyError(f"Unknown graph node '{current}'")

            steps += 1
            state = self._nodes[current](state)  # Dispatch via dict lookup + call.
            # Conditional router takes priority over fixed edge; missing edge -> END.
            if current in self._routers:
                current = self._routers[current](state)
            else:
                current = self._edges.get(current, END)

        return state


def build_ops_recovery_graph(recover_on_attempt: int = 2) -> MiniStateGraph:
    """Build a cyclic plan -> execute -> verify ops-recovery graph."""

    def plan_node(state: dict[str, object]) -> dict[str, object]:
        # `state.get("trace", [])` defaults to `[]`; `list(...) + [...]` avoids in-place mutation.
        trace = list(state.get("trace", [])) + ["plan"]  # type: ignore[arg-type]
        return {**state, "attempts": 0, "healthy": False, "trace": trace}

    def execute_node(state: dict[str, object]) -> dict[str, object]:
        attempts = int(state["attempts"]) + 1  # type: ignore[arg-type]
        healthy = attempts >= recover_on_attempt
        trace = list(state["trace"]) + [f"execute#{attempts}"]  # type: ignore[arg-type]
        return {**state, "attempts": attempts, "healthy": healthy, "trace": trace}

    def verify_node(state: dict[str, object]) -> dict[str, object]:
        trace = list(state["trace"]) + [f"verify(ok={state['healthy']})"]  # type: ignore[arg-type]
        return {**state, "trace": trace}

    def route_after_verify(state: dict[str, object]) -> str:
        # Cycle backward to `execute` until `healthy` becomes True.
        return END if state["healthy"] else "execute"

    graph = MiniStateGraph()
    graph.add_node("plan", plan_node)
    graph.add_node("execute", execute_node)
    graph.add_node("verify", verify_node)
    graph.add_edge("plan", "execute")
    graph.add_edge("execute", "verify")
    graph.add_conditional_edges("verify", route_after_verify)
    return graph


def interactive_sandbox(graph_builder=build_ops_recovery_graph) -> None:
    """Let the learner test recovery attempts vs max_steps interactively."""
    print("\n--- INTERACTIVE GRAPH SANDBOX (Enter for defaults, 'q' to quit) ---")
    while True:
        try:
            svc = input("Service name [checkout-api]: ").strip()
            if svc.lower() == "q":
                break
            svc = svc or "checkout-api"
            raw_rec = input("Recover on attempt # [2]: ").strip()
            if raw_rec.lower() == "q":
                break
            raw_max = input("Max steps guard [8]: ").strip()
            if raw_max.lower() == "q":
                break
            rec = int(raw_rec or "2")
            max_steps = int(raw_max or "8")
        except (EOFError, KeyboardInterrupt):
            print("\nExiting sandbox.")
            break
        except ValueError:
            print("Please enter valid integers for attempt/max_steps.")
            continue

        try:
            out = graph_builder(rec).run("plan", {"goal": f"Recover {svc}"}, max_steps=max_steps)
            print("Trace:", " -> ".join(out["trace"]))  # type: ignore[arg-type]
            print(f"Result: healthy={out['healthy']}, attempts={out['attempts']}")
        except RuntimeError as err:
            print("Guard triggered:", err)


def main() -> None:
    # PART A: Ops-Incident Dispatch Table & Immutable State Unpacking
    print("=== PART A: OPS STATE TRANSITION BASICS ===")
    # `{**s, ...}` copies all key-value pairs into a new dict and overrides specific keys.
    ops_steps = {
        "triage": lambda s: {**s, "status": "triaged", "severity": "high"},
        "remediate": lambda s: {**s, "status": "mitigated"},
    }
    incident = {"service": "checkout-api", "status": "alerting"}
    for step_name in ("triage", "remediate"):
        incident = ops_steps[step_name](incident)
        print(f"After '{step_name}': {incident}")
    print()

    # PART B: Cyclic Agent StateGraph (plan -> execute -> verify -> loop!)
    print("=== PART B: CYCLIC OPS AGENT STATE GRAPH ===")
    graph = build_ops_recovery_graph(recover_on_attempt=2)
    final_state = graph.run("plan", {"goal": "Recover checkout-api"}, max_steps=8)
    print("Graph execution trace:", " -> ".join(final_state["trace"]))  # type: ignore[arg-type]
    print("Final state:", final_state)

    if (sys.stdin.isatty() and "--no-interactive" not in sys.argv) or "--interactive" in sys.argv:
        interactive_sandbox()


if __name__ == "__main__":
    main()
