"""Lesson 22 Exercise: Implement a Bounded Multi-Agent Supervisor Router.

Goal:
Practice coordinating specialist worker functions via handoff packets while
enforcing a hard `max_handoffs` budget so cyclic handoffs cannot spin forever.

How to solve:
1. Complete `SupervisorRouter` (`register` and `run`).
2. Run this file to verify:
       python module_08_enterprise_multi_agent_evals/lessons/lesson_22_multi_agent_orchestration_and_handoffs/exercise_22.py
"""

from typing import Callable


WorkerFn = Callable[[str, dict[str, object]], dict[str, object]]


class SupervisorRouter:
    def __init__(self) -> None:
        self._workers: dict[str, WorkerFn] = {}

    def register(self, name: str, worker: WorkerFn) -> None:
        """Register a specialist worker function under `name`."""
        # TODO: Save `worker` in `self._workers[name]`
        raise NotImplementedError("Implement register()")

    def run(self, start_agent: str, task: str, max_handoffs: int = 4) -> dict[str, object]:
        """Run worker handoffs starting at `start_agent` until `next_agent` is None or `max_handoffs` reached.

        Each `worker(task, state)` returns `{"note": "...", "next_agent": "<name>" or None}`.

        Step-by-step hints:
        1. Maintain `notes: list[str] = []`, `trace: list[str] = []`, `state = {"notes": notes}`.
        2. Start `current: str | None = start_agent` and `handoffs = 0`.
        3. `while current is not None:`
           - If `handoffs >= max_handoffs`: return `{"completed": False, "reason": "max_handoffs", "trace": trace, "notes": notes}`
           - Increment `handoffs += 1`, append `current` to `trace`.
           - Call `res = self._workers[current](task, state)`.
           - Append `str(res["note"])` to `notes` and set `current = res.get("next_agent")`.
        4. Return `{"completed": True, "trace": trace, "notes": notes}`.
        """
        # TODO: Implement run
        raise NotImplementedError("Implement run()")


def run_checks() -> None:
    """Self-test checks: do not modify these assertions."""
    router = SupervisorRouter()
    router.register("research", lambda task, st: {"note": f"researched {task}", "next_agent": "verify"})
    router.register("verify", lambda task, st: {"note": "verified ok", "next_agent": None})

    out = router.run("research", "ERR_503", max_handoffs=4)
    assert out["completed"] is True
    assert out["trace"] == ["research", "verify"]
    assert out["notes"] == ["researched ERR_503", "verified ok"]

    # Ping-pong loop must stop safely at max_handoffs
    loop_router = SupervisorRouter()
    loop_router.register("a", lambda t, s: {"note": "ping", "next_agent": "b"})
    loop_router.register("b", lambda t, s: {"note": "pong", "next_agent": "a"})
    stopped = loop_router.run("a", "loop", max_handoffs=3)
    assert stopped["completed"] is False
    assert stopped["trace"] == ["a", "b", "a"]
    print("All Lesson 22 checks passed!")


if __name__ == "__main__":
    run_checks()
