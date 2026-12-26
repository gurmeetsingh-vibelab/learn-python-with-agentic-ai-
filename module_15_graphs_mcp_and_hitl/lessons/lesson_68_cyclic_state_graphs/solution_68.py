# Lesson 68 Solution: Cyclic State Graphs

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
        current = self.entry_point
        state = initial_state
        steps = 0

        while current != END:
            if steps >= max_steps:
                raise RecursionLimitError(
                    f"Graph exceeded max_steps={max_steps} at node {current!r}"
                )
            state = self._nodes[current](state)
            state = replace(state, path=(*state.path, current))
            steps += 1
            if current in self._conditional_edges:
                router, path_map = self._conditional_edges[current]
                route_key = router(state)
                current = path_map[route_key]
            else:
                current = self._static_edges[current]

        return state


# --- Task 2: Conditional router for retry vs accept ---
def route_confidence(state: QueryState) -> str:
    """Return 'accept' if confidence >= 0.8 or attempts >= 3, else 'retry'."""
    if state.confidence >= 0.8 or state.attempts >= 3:
        return "accept"
    return "retry"


# --- Task 3: Wire the solve -> (accept: END | retry: solve) graph ---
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
    graph.add_node("solve", retrieve_and_answer)
    graph.add_conditional_edges(
        "solve",
        route_confidence,
        {"retry": "solve", "accept": END},
    )
    return graph


# ================= CHECKS (do not edit below) =================
def _run_checks() -> None:
    print("=== Lesson 68 Exercise Checks ===")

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

    if out.attempts == 2 and out.path == ("inc", "inc") and guard_ok:
        print("[PASS] Task 1: MiniStateGraph handled cycling, path tracking, and max_steps guard.")
    else:
        print(f"[FAIL] Task 1: attempts={out.attempts}, path={out.path}, guard_ok={guard_ok}")

    r_low = route_confidence(QueryState(question="q", attempts=1, confidence=0.3))
    r_high = route_confidence(QueryState(question="q", attempts=1, confidence=0.85))
    r_cap = route_confidence(QueryState(question="q", attempts=3, confidence=0.5))
    if r_low == "retry" and r_high == "accept" and r_cap == "accept":
        print("[PASS] Task 2: route_confidence routed retry/accept/cap correctly.")
    else:
        print(f"[FAIL] Task 2: got low={r_low!r}, high={r_high!r}, cap={r_cap!r}")

    retry_graph = build_retry_graph()
    solved = retry_graph.run(QueryState(question="SLA"), max_steps=6)
    if solved.attempts == 3 and solved.confidence == 0.9 and solved.path == ("solve", "solve", "solve"):
        print("[PASS] Task 3: retry graph converged in 3 steps with confidence=0.9.")
    else:
        print(f"[FAIL] Task 3: solved={solved!r}")


if __name__ == "__main__":
    _run_checks()
