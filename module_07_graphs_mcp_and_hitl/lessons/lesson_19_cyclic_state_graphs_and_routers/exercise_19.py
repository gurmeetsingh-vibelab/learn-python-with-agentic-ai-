"""Lesson 19 Exercise: Implement a Cyclic MiniGraph with Recursion Guard.

THE BIG PICTURE:
  This is Step 1 of 3 for Module 07's **MCP & HITL Ops Agent** (`project_mcp_hitl_ops_agent`).
  You are building the cyclic state-graph engine that will later orchestrate MCP
  tool calls (Lesson 20) and pause for human approval (Lesson 21).

THE PROBLEM WE ARE SOLVING:
  An ops agent needs to retry failed remediation steps via conditional routers while
  guaranteeing an infinite loop is stopped cleanly at `max_steps`.

HOW IT WORKS:
  1. Store node functions in `self._nodes`, fixed transitions in `self._edges`,
     and dynamic routers in `self._routers`.
  2. In `run()`, loop `while current != END`: check `steps >= max_steps` BEFORE
     invoking `self._nodes[current](state)`, then pick the next node from
     `_routers` (if present) or `_edges.get(current, END)`.

Worked usage example (once implemented):
    >>> g = MiniGraph()
    >>> g.add_node("step", lambda s: {**s, "count": int(s["count"]) + 1})
    >>> g.add_conditional_edge("step", lambda s: END if int(s["count"]) >= 2 else "step")
    >>> g.run("step", {"count": 0}, max_steps=5)
    {'count': 2}
"""

import sys
from typing import Callable

END = "END"  # Sentinel returned by routers or `.get(current, END)` to stop execution.


class MiniGraph:
    """Minimal cyclic state graph with fixed edges, conditional routers, and step guard."""

    def __init__(self) -> None:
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
            graph.add_edge("plan", "execute")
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
        2. `while current != END:`
           - Check `if steps >= max_steps: raise RuntimeError("Recursion limit exceeded")` BEFORE running node.
           - Increment `steps += 1` and update `state = self._nodes[current](state)`.
           - Next node: `self._routers[current](state)` if `current in self._routers` else `self._edges.get(current, END)`.
        3. Return `state`.
        """
        # TODO: Implement run
        raise NotImplementedError("Implement run()")


def run_checks() -> None:
    """Self-test checks: verify MiniGraph methods with friendly pass/fail output."""
    try:
        # Check 1: Conditional cycle runs until `n >= 3`, then exits via `END`.
        g = MiniGraph()
        g.add_node("inc", lambda s: {**s, "n": int(s["n"]) + 1})  # type: ignore[arg-type]
        g.add_conditional_edge("inc", lambda s: END if int(s["n"]) >= 3 else "inc")  # type: ignore[arg-type]
        out = g.run("inc", {"n": 0}, max_steps=5)
        assert out["n"] == 3, f"Expected n=3, got {out['n']}"
        print("[PASS] Check 1: Conditional cycle exited cleanly at n=3")

        # Check 2: Unbounded cycle (`loop -> loop`) stops at `max_steps` with RuntimeError.
        bad = MiniGraph()
        bad.add_node("loop", lambda s: s)
        bad.add_edge("loop", "loop")
        try:
            bad.run("loop", {}, max_steps=3)
            raise AssertionError("Expected RuntimeError on infinite graph loop")
        except RuntimeError:
            print("[PASS] Check 2: Recursion guard raised RuntimeError at max_steps=3")
    except NotImplementedError as exc:
        print(f"[TODO] {exc} — complete the TODOs in MiniGraph and re-run.")
        sys.exit(1)
    except AssertionError as exc:
        print(f"[FAIL] {exc}")
        sys.exit(1)
    print("All Lesson 19 checks passed!")


def live_demo() -> None:
    """Run a short Ops retry scenario using the learner's MiniGraph."""
    print("\n--- LIVE SCENARIO DEMO: OPS RETRY GRAPH ---")
    ops = MiniGraph()
    ops.add_node("diagnose", lambda s: {**s, "attempts": 0, "ok": False})
    ops.add_node("retry", lambda s: {**s, "attempts": int(s["attempts"]) + 1, "ok": int(s["attempts"]) + 1 >= 2})  # type: ignore[arg-type]
    ops.add_edge("diagnose", "retry")
    ops.add_conditional_edge("retry", lambda s: END if s["ok"] else "retry")
    result = ops.run("diagnose", {"service": "checkout-api"}, max_steps=6)
    print(f"Recovered {result['service']} in {result['attempts']} attempts (ok={result['ok']}).")


def interactive_playground() -> None:
    """Interactive playground to test retry targets against max_steps."""
    print("\n--- INTERACTIVE PLAYGROUND (Enter for defaults, 'q' to quit) ---")
    while True:
        try:
            raw_target = input("Target attempts to recover [2]: ").strip()
            if raw_target.lower() == "q":
                break
            raw_max = input("Max steps limit [5]: ").strip()
            if raw_max.lower() == "q":
                break
            target, max_steps = int(raw_target or "2"), int(raw_max or "5")
        except (EOFError, KeyboardInterrupt):
            print("\nExiting playground.")
            break
        except ValueError:
            print("Enter valid integers.")
            continue

        g = MiniGraph()
        g.add_node("retry", lambda s: {**s, "attempts": int(s["attempts"]) + 1})  # type: ignore[arg-type]
        g.add_conditional_edge("retry", lambda s, t=target: END if int(s["attempts"]) >= t else "retry")  # type: ignore[arg-type]
        try:
            out = g.run("retry", {"attempts": 0}, max_steps=max_steps)
            print(f"Finished cleanly: attempts={out['attempts']}")
        except RuntimeError as err:
            print(f"Stopped by guard: {err}")


if __name__ == "__main__":
    run_checks()
    live_demo()
    if (sys.stdin.isatty() and "--no-interactive" not in sys.argv) or "--interactive" in sys.argv:
        interactive_playground()
