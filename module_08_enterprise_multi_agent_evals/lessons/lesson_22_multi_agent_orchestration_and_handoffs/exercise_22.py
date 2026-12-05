"""Lesson 22 Exercise: Implement a Bounded Multi-Agent Supervisor Router.

WHAT WE ARE BUILDING
--------------------
A lightweight `SupervisorRouter` that registers specialist worker functions by name and
executes bounded handoffs (`register()` + `run()`), returning a structured trace and
stopping safely if `max_handoffs` is reached.

WHY IT MATTERS
--------------
In production multi-agent systems, two specialists can accidentally bounce tasks back
and forth (`"a" -> "b" -> "a"`). Enforcing `max_handoffs` *before* each worker runs
guarantees deterministic termination and protects your latency and token budgets.

HOW IT WORKS
------------
1. `WorkerFn = Callable[[str, dict[str, object]], dict[str, object]]` defines the
   function signature every worker must follow: `(task, state) -> {"note": ..., "next_agent": ...}`.
2. `register(name, worker)` stores the callable in `self._workers[name]`.
3. `run(start_agent, task, max_handoffs)` loops `while current is not None:`, checks
   `if handoffs >= max_handoffs:` *before* calling the worker, appends `current` to
   `trace`, appends `str(res["note"])` to `notes`, and advances `current = res.get("next_agent")`.

How to solve:
1. Replace `raise NotImplementedError(...)` inside `SupervisorRouter.register` and
   `SupervisorRouter.run` with your implementation.
2. Run this file to verify:
       python module_08_enterprise_multi_agent_evals/lessons/lesson_22_multi_agent_orchestration_and_handoffs/exercise_22.py
"""

from typing import Callable


# Type alias for any worker function taking `(task, state)` and returning a handoff dict.
# Outer `Callable[[Arg1, Arg2], Return]`: takes `(str, dict[str, object])`, returns `dict[str, object]`.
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

        Each `worker(task, state)` returns `{"note": "...", "next_agent": "<name>" or None}`.

        Worked Example 1 (Normal completion with `max_handoffs=4`):
        - `"research"` returns `{"note": "researched ERR_503", "next_agent": "verify"}` (handoff #1)
        - `"verify"` returns `{"note": "verified ok", "next_agent": None}` (handoff #2)
        - Returns:
          `{"completed": True, "trace": ["research", "verify"], "notes": ["researched ERR_503", "verified ok"]}`

        Worked Example 2 (Ping-pong loop with `max_handoffs=3`):
        - `"a"` -> `"b"` -> `"a"` consumes 3 handoffs; before running `"b"` a 4th time,
          `handoffs >= max_handoffs` (`3 >= 3`) triggers early exit:
          `{"completed": False, "reason": "max_handoffs", "trace": ["a", "b", "a"], "notes": ["ping", "pong", "ping"]}`

        Step-by-step hints:
        1. Maintain `notes: list[str] = []`, `trace: list[str] = []`, `state: dict[str, object] = {"notes": notes}`.
           (Because `state["notes"]` aliases `notes`, workers inspecting `state["notes"]` see updates immediately.)
        2. Start `current: str | None = start_agent` and `handoffs = 0`.
        3. `while current is not None:`
           - Check budget BEFORE running the worker (prevents off-by-one `max_handoffs + 1` execution):
             `if handoffs >= max_handoffs: return {"completed": False, "reason": "max_handoffs", "trace": trace, "notes": notes}`
           - Increment `handoffs += 1` and append `current` to `trace`.
           - Call `res = self._workers[current](task, state)`.
           - Append `str(res["note"])` to `notes` and set `current = res.get("next_agent")` (`.get()` returns `None` if omitted).
        4. Return `{"completed": True, "trace": trace, "notes": notes}`.
        """
        # TODO: Implement run
        raise NotImplementedError("Implement run()")


def run_checks() -> None:
    """Self-test checks: do not modify these assertions."""
    router = SupervisorRouter()
    router.register("research", lambda task, st: {"note": f"researched {task}", "next_agent": "verify"})
    router.register("verify", lambda task, st: {"note": "verified ok", "next_agent": None})

    # Normal bounded handoff: research -> verify -> None (2 steps <= max_handoffs=4)
    out = router.run("research", "ERR_503", max_handoffs=4)
    assert out["completed"] is True
    assert out["trace"] == ["research", "verify"]
    assert out["notes"] == ["researched ERR_503", "verified ok"]

    # Ping-pong loop must stop safely at max_handoffs=3 (runs "a", "b", "a", then stops before step 4)
    loop_router = SupervisorRouter()
    loop_router.register("a", lambda t, s: {"note": "ping", "next_agent": "b"})
    loop_router.register("b", lambda t, s: {"note": "pong", "next_agent": "a"})
    stopped = loop_router.run("a", "loop", max_handoffs=3)
    assert stopped["completed"] is False
    assert stopped["trace"] == ["a", "b", "a"]
    print("All Lesson 22 checks passed!")


if __name__ == "__main__":
    run_checks()
