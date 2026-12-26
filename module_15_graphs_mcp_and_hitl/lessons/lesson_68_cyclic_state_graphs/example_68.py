# Lesson 68 Example: Cyclic State Graphs
# Demonstrates a minimal LangGraph-style StateGraph using only Python stdlib.

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field, replace

END = "__END__"


class RecursionLimitError(RuntimeError):
    """Raised when a cyclic state graph exceeds its max_steps guard."""


@dataclass(frozen=True)
class DraftState:
    """Immutable state snapshot passed between graph nodes."""

    ticket: str
    draft: str = ""
    score: int = 0
    feedback: str = ""
    revisions: int = 0
    history: tuple[str, ...] = field(default_factory=tuple)


NodeFn = Callable[[DraftState], DraftState]
RouterFn = Callable[[DraftState], str]


class StateGraph:
    """Minimal cyclic state-machine engine with static and conditional edges."""

    def __init__(self, entry_point: str) -> None:
        self.entry_point = entry_point
        self._nodes: dict[str, NodeFn] = {}
        self._static_edges: dict[str, str] = {}
        self._conditional_edges: dict[str, tuple[RouterFn, dict[str, str]]] = {}

    def add_node(self, name: str, fn: NodeFn) -> None:
        if name == END:
            raise ValueError(f"Cannot register a node named {END!r}")
        if name in self._nodes:
            raise ValueError(f"Duplicate node name: {name!r}")
        self._nodes[name] = fn

    def add_edge(self, source: str, target: str) -> None:
        if source in self._conditional_edges:
            raise ValueError(f"Node {source!r} already has a conditional edge")
        self._static_edges[source] = target

    def add_conditional_edges(
        self,
        source: str,
        router: RouterFn,
        path_map: dict[str, str],
    ) -> None:
        if source in self._static_edges:
            raise ValueError(f"Node {source!r} already has a static edge")
        self._conditional_edges[source] = (router, dict(path_map))

    def _next_node(self, current: str, state: DraftState) -> str:
        if current in self._conditional_edges:
            router, path_map = self._conditional_edges[current]
            route_key = router(state)
            if route_key not in path_map:
                raise KeyError(
                    f"Router for {current!r} returned unknown key {route_key!r}; "
                    f"expected one of {sorted(path_map)}"
                )
            return path_map[route_key]
        if current in self._static_edges:
            return self._static_edges[current]
        raise KeyError(f"No outgoing edge registered for node {current!r}")

    def run(self, initial_state: DraftState, max_steps: int = 8) -> DraftState:
        if self.entry_point not in self._nodes:
            raise KeyError(f"Unknown entry point node: {self.entry_point!r}")
        if max_steps < 1:
            raise ValueError("max_steps must be >= 1")

        current = self.entry_point
        state = initial_state
        steps = 0

        while current != END:
            if steps >= max_steps:
                raise RecursionLimitError(
                    f"Graph exceeded max_steps={max_steps} at node {current!r}"
                )
            if current not in self._nodes:
                raise KeyError(f"Unknown target node: {current!r}")

            node_fn = self._nodes[current]
            state = node_fn(state)
            state = replace(state, history=(*state.history, current))
            steps += 1
            current = self._next_node(current, state)

        return state


def draft_node(state: DraftState) -> DraftState:
    """Produce a short first draft that may be missing detail."""
    return replace(state, draft=f"Hi, we see your issue: {state.ticket}.")


def critique_node(state: DraftState) -> DraftState:
    """Score the draft based on clarity, apology, and concrete next steps."""
    lower = state.draft.lower()
    score = 1
    gaps: list[str] = []
    if "sorry" in lower:
        score += 1
    else:
        gaps.append("add apology")
    if "next step" in lower or "eta" in lower:
        score += 1
    else:
        gaps.append("add next step/ETA")
    feedback = "; ".join(gaps) if gaps else "Looks complete and empathetic."
    return replace(state, score=score, feedback=feedback)


def refine_node(state: DraftState) -> DraftState:
    """Improve the draft using critique feedback."""
    addition = ""
    if "add apology" in state.feedback:
        addition = " Sorry for the disruption."
    elif "add next step/ETA" in state.feedback:
        addition = " Next step: engineering is deploying a fix (ETA 15 min)."
    return replace(
        state,
        draft=state.draft + addition,
        revisions=state.revisions + 1,
    )


def route_after_critique(state: DraftState) -> str:
    """Conditional router: loop back to refine until score reaches 3."""
    return "done" if state.score >= 3 else "revise"


def build_self_correcting_graph() -> StateGraph:
    graph = StateGraph(entry_point="draft")
    graph.add_node("draft", draft_node)
    graph.add_node("critique", critique_node)
    graph.add_node("refine", refine_node)

    graph.add_edge("draft", "critique")
    graph.add_conditional_edges(
        "critique",
        route_after_critique,
        {"revise": "refine", "done": END},
    )
    graph.add_edge("refine", "critique")
    return graph


def main() -> None:
    graph = build_self_correcting_graph()
    result = graph.run(DraftState(ticket="checkout returns HTTP 503"), max_steps=10)

    print("=== Cyclic Self-Correction Run ===")
    print("Visited nodes:", " -> ".join(result.history))
    print("Total steps:  ", len(result.history))
    print("Revisions:    ", result.revisions)
    print("Final score:  ", f"{result.score}/3")
    print("Final draft:  ", result.draft)

    print("\n=== Recursion Guard Demo (max_steps=3) ===")
    try:
        graph.run(DraftState(ticket="checkout returns HTTP 503"), max_steps=3)
    except RecursionLimitError as exc:
        print("Caught safely:", exc)


if __name__ == "__main__":
    main()
