# Lesson 68 Exercise: Cyclic State Graphs
# Complete each # TODO section to build a bounded cyclic retry graph.
# Run this file until every check at the bottom prints [PASS]!

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, replace

END = "__END__"


class RecursionLimitError(RuntimeError):
    """Raised when a cyclic state graph exceeds max_steps."""


@dataclass(frozen=True)
class QueryState:
    question: str
    attempts: int = 0
    confidence: float = 0.0
    answer: str = ""
    path: tuple[str, ...] = ()


NodeFn = Callable[[QueryState], QueryState]
RouterFn = Callable[[QueryState], str]


# --- Task 1: Implement a minimal StateGraph runner ---
class MiniStateGraph:
    def __init__(self, entry_point: str) -> None:
        self.entry_point = entry_point
        self._nodes: dict[str, NodeFn] = {}
        self._static_edges: dict[str, str] = {}
        self._conditional_edges: dict[str, tuple[RouterFn, dict[str, str]]] = {}

    def add_node(self, name: str, fn: NodeFn) -> None:
        self._nodes[name] = fn

    def add_edge(self, source: str, target: str) -> None:
        self._static_edges[source] = target

    def add_conditional_edges(
        self,
        source: str,
        router: RouterFn,
        path_map: dict[str, str],
    ) -> None:
        self._conditional_edges[source] = (router, path_map)

    def run(self, initial_state: QueryState, max_steps: int = 6) -> QueryState:
        """Execute nodes from entry_point until END; raise RecursionLimitError past max_steps."""
        # TODO:
        # 1. Start at current = self.entry_point, state = initial_state, steps = 0.
        # 2. While current != END:
        #    - If steps >= max_steps, raise RecursionLimitError.
        #    - Run self._nodes[current](state) and append current to state.path.
        #    - Increment steps.
        #    - Compute next node via _conditional_edges (if present) else _static_edges.
        # 3. Return final state.
        return initial_state


# --- Task 2: Conditional router for retry vs accept ---
def route_confidence(state: QueryState) -> str:
    """Return 'accept' if confidence >= 0.8 or attempts >= 3, else 'retry'."""
    # TODO: Replace placeholder return with threshold check.
    return "todo"


# --- Task 3: Wire the retrieve -> answer -> (accept: END | retry: retrieve) graph ---
def retrieve_and_answer(state: QueryState) -> QueryState:
    attempts = state.attempts + 1
    confidence = min(0.3 * attempts, 1.0)
    return replace(
        state,
        attempts=attempts,
        confidence=round(confidence, 2),
        answer=f"Answer v{attempts} for {state.question}",
    )


def build_retry_graph() -> MiniStateGraph:
    """Register node 'solve' and conditional edge back to 'solve' or END."""
    graph = MiniStateGraph(entry_point="solve")
    # TODO: Register 'solve' node and add conditional edges using route_confidence.
    return graph


# ================= CHECKS (do not edit below) =================
def _run_checks() -> None:
    print("=== Lesson 68 Exercise Checks ===")

    # Task 1 check
    tiny = MiniStateGraph(entry_point="inc")
    tiny.add_node("inc", lambda s: replace(s, attempts=s.attempts + 1))
    tiny.add_conditional_edges(
        "inc",
        lambda s: "stop" if s.attempts >= 2 else "loop",
        {"stop": END, "loop": "inc"},
    )
    out = tiny.run(QueryState(question="ping"), max_steps=5)
    guard_ok = False
    try:
        tiny.run(QueryState(question="ping"), max_steps=1)
    except RecursionLimitError:
        guard_ok = True

    if out.attempts == 0:
        print("[TODO] Task 1: MiniStateGraph.run returned initial state unchanged.")
    elif out.attempts == 2 and out.path == ("inc", "inc") and guard_ok:
        print("[PASS] Task 1: MiniStateGraph handled cycling, path tracking, and max_steps guard.")
    else:
        print(f"[FAIL] Task 1: attempts={out.attempts}, path={out.path}, guard_ok={guard_ok}")

    # Task 2 check
    r_low = route_confidence(QueryState(question="q", attempts=1, confidence=0.3))
    r_high = route_confidence(QueryState(question="q", attempts=1, confidence=0.85))
    r_cap = route_confidence(QueryState(question="q", attempts=3, confidence=0.5))
    if r_low == "todo":
        print("[TODO] Task 2: route_confidence not implemented yet.")
    elif r_low == "retry" and r_high == "accept" and r_cap == "accept":
        print("[PASS] Task 2: route_confidence routed retry/accept/cap correctly.")
    else:
        print(f"[FAIL] Task 2: got low={r_low!r}, high={r_high!r}, cap={r_cap!r}")

    # Task 3 check
    retry_graph = build_retry_graph()
    if "solve" not in retry_graph._nodes:
        print("[TODO] Task 3: 'solve' node not registered in build_retry_graph.")
    else:
        solved = retry_graph.run(QueryState(question="SLA"), max_steps=6)
        if solved.attempts == 3 and solved.confidence == 0.9 and solved.path == ("solve", "solve", "solve"):
            print("[PASS] Task 3: retry graph converged in 3 steps with confidence=0.9.")
        else:
            print(f"[FAIL] Task 3: solved={solved!r}")


if __name__ == "__main__":
    _run_checks()
