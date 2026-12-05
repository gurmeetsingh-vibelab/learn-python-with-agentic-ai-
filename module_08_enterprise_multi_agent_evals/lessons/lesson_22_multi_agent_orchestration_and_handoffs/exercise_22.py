"""Lesson 22 Exercise: Implement a Bounded Multi-Agent Supervisor Router.

THE BIG PICTURE
---------------
This is Step 1 of 3 in building the Enterprise Incident & FinOps Platform
(`project_enterprise_incident_finops_platform`):
- Step 1 (Lesson 22): Multi-agent supervisor routing & bounded handoffs (this file).
- Step 2 (Lesson 23): Enterprise guardrails (PII redaction, injection, RBAC, budgets).
- Step 3 (Lesson 24): Span-level trace observability & automated CI trajectory evals.

THE PROBLEM WE ARE SOLVING
--------------------------
In production multi-agent systems, two specialists can accidentally bounce tasks back
and forth (`"a" -> "b" -> "a"`). Enforcing `max_handoffs` *before* each worker runs
guarantees deterministic termination and protects your latency and token budgets.

HOW IT WORKS
------------
1. `WorkerFn = Callable[[str, dict[str, object]], dict[str, object]]` defines the
   function signature every worker must follow: `(task, state) -> {"note": ..., "next_agent": ...}`.
2. `register(name, worker)` stores the callable in `self._workers[name]`.
3. `run(start_agent, task, max_handoffs)` loops `while current is not None:`, checks
   `if handoffs >= max_handoffs:` *before* calling the worker, and tracks `trace` + `notes`.

How to solve:
1. Replace `raise NotImplementedError(...)` inside `SupervisorRouter.register` and
   `SupervisorRouter.run` with your implementation.
2. Run this file to verify:
       python module_08_enterprise_multi_agent_evals/lessons/lesson_22_multi_agent_orchestration_and_handoffs/exercise_22.py
"""

import sys
from typing import Callable


# Type alias for any worker function taking `(task, state)` and returning a handoff dict.
WorkerFn = Callable[[str, dict[str, object]], dict[str, object]]


class SupervisorRouter:
    """Registry and bounded execution loop for specialist worker functions."""

    def __init__(self) -> None:
        # Leading underscore `_workers` marks internal registry state; `dict[str, WorkerFn]` maps name -> function.
        self._workers: dict[str, WorkerFn] = {}

    def register(self, name: str, worker: WorkerFn) -> None:
        """Register a specialist worker function under `name`.

        Worked Example:
        - `router.register("research", fn)` stores `fn` in `self._workers["research"]`
          so `run(...)` can look it up later by agent name.
        """
        # TODO: Save `worker` in `self._workers[name]`
        raise NotImplementedError("Implement register()")

    def run(self, start_agent: str, task: str, max_handoffs: int = 4) -> dict[str, object]:
        """Run worker handoffs starting at `start_agent` until `next_agent` is None or `max_handoffs` reached.

        Worked Example 1 (Normal completion with `max_handoffs=4`):
        - `"research"` returns `{"note": "researched ERR_503", "next_agent": "verify"}` (handoff #1)
        - `"verify"` returns `{"note": "verified ok", "next_agent": None}` (handoff #2)
        - Returns: `{"completed": True, "trace": ["research", "verify"], "notes": ["researched ERR_503", "verified ok"]}`

        Worked Example 2 (Ping-pong loop with `max_handoffs=3`):
        - `"a"` -> `"b"` -> `"a"` consumes 3 handoffs; before step 4, `handoffs >= max_handoffs`:
          `{"completed": False, "reason": "max_handoffs", "trace": ["a", "b", "a"], "notes": ["ping", "pong", "ping"]}`

        Step-by-step hints:
        1. `notes: list[str] = []`, `trace: list[str] = []`, `state: dict[str, object] = {"notes": notes}`
        2. `current: str | None = start_agent` and `handoffs = 0`
        3. `while current is not None:`
           - `if handoffs >= max_handoffs: return {"completed": False, "reason": "max_handoffs", "trace": trace, "notes": notes}`
           - `handoffs += 1`, `trace.append(current)`
           - `res = self._workers[current](task, state)`
           - `notes.append(str(res["note"]))`, `current = res.get("next_agent")`
        4. `return {"completed": True, "trace": trace, "notes": notes}`
        """
        # TODO: Implement run
        raise NotImplementedError("Implement run()")


def run_checks() -> None:
    """Self-test checks: do not modify these assertions."""
    try:
        router = SupervisorRouter()
        router.register("research", lambda task, st: {"note": f"researched {task}", "next_agent": "verify"})
        router.register("verify", lambda task, st: {"note": "verified ok", "next_agent": None})
        print("[PASS] register() stores specialist workers")

        out = router.run("research", "ERR_503", max_handoffs=4)
        assert out["completed"] is True and out["trace"] == ["research", "verify"]
        assert out["notes"] == ["researched ERR_503", "verified ok"]
        print("[PASS] run() completes bounded handoffs (research -> verify)")

        loop_router = SupervisorRouter()
        loop_router.register("a", lambda t, s: {"note": "ping", "next_agent": "b"})
        loop_router.register("b", lambda t, s: {"note": "pong", "next_agent": "a"})
        stopped = loop_router.run("a", "loop", max_handoffs=3)
        assert stopped["completed"] is False and stopped["trace"] == ["a", "b", "a"]
        print("[PASS] run() stops ping-pong loops at max_handoffs=3")
    except NotImplementedError as exc:
        print(f"[TODO] {exc} — finish the TODOs in SupervisorRouter and re-run.")
        sys.exit(1)
    except AssertionError as exc:
        print(f"[FAIL] Assertion failed: {exc}")
        sys.exit(1)
    print("All Lesson 22 checks passed!")


def live_demo() -> None:
    """Run a realistic Incident & FinOps handoff once all checks pass."""
    print("\n--- LIVE SCENARIO DEMO ---")
    router = SupervisorRouter()
    router.register("diagnostics", lambda t, s: {"note": f"Checked logs for '{t}'", "next_agent": "verifier"})
    router.register("finops", lambda t, s: {"note": f"Audited invoice for '{t}'", "next_agent": "verifier"})
    router.register("verifier", lambda t, s: {"note": "Evidence verified", "next_agent": None})
    result = router.run("diagnostics", "checkout-api 503 spike", max_handoffs=4)
    print("Demo result:", result)


def interactive_playground() -> None:
    """Let the learner test starting agents and max_handoffs interactively."""
    router = SupervisorRouter()
    router.register("diagnostics", lambda t, s: {"note": f"Checked logs for '{t}'", "next_agent": "verifier"})
    router.register("finops", lambda t, s: {"note": f"Audited invoice for '{t}'", "next_agent": "verifier"})
    router.register("verifier", lambda t, s: {"note": "Evidence verified", "next_agent": None})
    print("\n--- INTERACTIVE PLAYGROUND (Enter for default, 'q' to quit) ---")
    while True:
        try:
            start = input("Start agent [diagnostics/finops]: ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting playground.")
            break
        if start == "q":
            break
        agent = start if start in {"diagnostics", "finops"} else "diagnostics"
        print("Result:", router.run(agent, "interactive-check", max_handoffs=4))


if __name__ == "__main__":
    run_checks()
    live_demo()
    if (sys.stdin.isatty() and "--no-interactive" not in sys.argv) or "--interactive" in sys.argv:
        interactive_playground()
