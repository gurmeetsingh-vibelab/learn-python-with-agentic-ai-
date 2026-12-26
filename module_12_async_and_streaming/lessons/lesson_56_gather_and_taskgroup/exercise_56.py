# Lesson 56 Exercise: asyncio.gather & TaskGroup
# Complete each # TODO function using gather(..., return_exceptions=True), TaskGroup, and except*.
# Run this file until every check at the bottom prints [PASS]!

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable


# --- Task 1: Resilient fan-out using gather(..., return_exceptions=True) ---
async def fan_out_resilient(
    coros: list[Awaitable[dict[str, object]]],
) -> tuple[list[dict[str, object]], list[str]]:
    """Run coros concurrently; return (successes, formatted_errors) without crashing on partial failures."""
    # TODO: Use await asyncio.gather(*coros, return_exceptions=True)
    # Split BaseException items as f"{type(item).__name__}: {item}" and keep dicts in successes.
    return [], []


# --- Task 2: Strict structured fan-out using TaskGroup ---
async def fan_out_strict_taskgroup(
    items: list[str],
    worker: Callable[[str], Awaitable[str]],
) -> list[str]:
    """Run worker(item) for each item inside asyncio.TaskGroup and return results in input order."""
    # TODO: Use `async with asyncio.TaskGroup() as tg:` and collect tg.create_task(worker(item))
    return []


# --- Task 3: Handle ExceptionGroup with except* ---
async def count_taskgroup_errors(
    items: list[str],
    worker: Callable[[str], Awaitable[str]],
) -> dict[str, int]:
    """Run fan_out_strict_taskgroup and return counts {'ValueError': N, 'RuntimeError': M}."""
    counts = {"ValueError": 0, "RuntimeError": 0}
    # TODO: Wrap `await fan_out_strict_taskgroup(items, worker)` in try / except* ValueError / except* RuntimeError
    return counts


# ================= CHECKS (do not edit below) =================
async def _ok_tool(name: str) -> dict[str, object]:
    await asyncio.sleep(0.01)
    return {"tool": name, "ok": True}


async def _fail_tool(msg: str) -> dict[str, object]:
    await asyncio.sleep(0.01)
    raise ConnectionError(msg)


async def _worker_upper(item: str) -> str:
    await asyncio.sleep(0.01)
    return item.upper()


async def _worker_mixed(item: str) -> str:
    await asyncio.sleep(0.01)
    if item.startswith("val:"):
        raise ValueError(item)
    if item.startswith("run:"):
        raise RuntimeError(item)
    return item


async def _run_checks() -> None:
    print("=== Lesson 56 Exercise Checks ===")

    coros = [_ok_tool("web"), _fail_tool("503"), _ok_tool("wiki")]
    ok, errs = await fan_out_resilient(coros)
    for coro in coros:
        if coro.cr_frame is not None:
            coro.close()
    if ok == [] and errs == []:
        print("[TODO] Task 1: fan_out_resilient returned empty lists.")
    elif ok == [{"tool": "web", "ok": True}, {"tool": "wiki", "ok": True}] and errs == ["ConnectionError: 503"]:
        print("[PASS] Task 1: fan_out_resilient kept 2 successes and isolated 1 error.")
    else:
        print(f"[FAIL] Task 1: ok={ok!r}, errs={errs!r}.")

    tg_res = await fan_out_strict_taskgroup(["alpha", "beta", "gamma"], _worker_upper)
    if tg_res == []:
        print("[TODO] Task 2: fan_out_strict_taskgroup returned [].")
    elif tg_res == ["ALPHA", "BETA", "GAMMA"]:
        print("[PASS] Task 2: fan_out_strict_taskgroup preserved order.")
    else:
        print(f"[FAIL] Task 2: tg_res={tg_res!r}.")

    counts = await count_taskgroup_errors(["val:1", "run:2", "val:3", "ok"], _worker_mixed)
    if counts == {"ValueError": 0, "RuntimeError": 0}:
        print("[TODO] Task 3: count_taskgroup_errors returned all zeros.")
    elif counts == {"ValueError": 2, "RuntimeError": 1}:
        print("[PASS] Task 3: count_taskgroup_errors separated ExceptionGroup via except*.")
    else:
        print(f"[FAIL] Task 3: counts={counts!r}.")


if __name__ == "__main__":
    asyncio.run(_run_checks())
