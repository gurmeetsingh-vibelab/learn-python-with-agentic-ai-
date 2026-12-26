# Lesson 56 Solution: asyncio.gather & TaskGroup

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable


# --- Task 1: Resilient fan-out using gather(..., return_exceptions=True) ---
async def fan_out_resilient(
    coros: list[Awaitable[dict[str, object]]],
) -> tuple[list[dict[str, object]], list[str]]:
    """Run coros concurrently; return (successes, formatted_errors) without crashing on partial failures."""
    raw = await asyncio.gather(*coros, return_exceptions=True)
    successes: list[dict[str, object]] = []
    errors: list[str] = []
    for item in raw:
        if isinstance(item, BaseException):
            errors.append(f"{type(item).__name__}: {item}")
        else:
            successes.append(item)
    return successes, errors


# --- Task 2: Strict structured fan-out using TaskGroup ---
async def fan_out_strict_taskgroup(
    items: list[str],
    worker: Callable[[str], Awaitable[str]],
) -> list[str]:
    """Run worker(item) for each item inside asyncio.TaskGroup and return results in input order."""
    async with asyncio.TaskGroup() as tg:
        tasks = [tg.create_task(worker(item)) for item in items]
    return [task.result() for task in tasks]


# --- Task 3: Handle ExceptionGroup with except* ---
async def count_taskgroup_errors(
    items: list[str],
    worker: Callable[[str], Awaitable[str]],
) -> dict[str, int]:
    """Run fan_out_strict_taskgroup and return counts {'ValueError': N, 'RuntimeError': M}."""
    counts = {"ValueError": 0, "RuntimeError": 0}
    try:
        await fan_out_strict_taskgroup(items, worker)
    except* ValueError as eg:
        counts["ValueError"] = len(eg.exceptions)
    except* RuntimeError as eg:
        counts["RuntimeError"] = len(eg.exceptions)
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

    ok, errs = await fan_out_resilient(
        [_ok_tool("web"), _fail_tool("503"), _ok_tool("wiki")]
    )
    if ok == [{"tool": "web", "ok": True}, {"tool": "wiki", "ok": True}] and errs == ["ConnectionError: 503"]:
        print("[PASS] Task 1: fan_out_resilient kept 2 successes and isolated 1 error.")
    else:
        print(f"[FAIL] Task 1: ok={ok!r}, errs={errs!r}.")

    tg_res = await fan_out_strict_taskgroup(["alpha", "beta", "gamma"], _worker_upper)
    if tg_res == ["ALPHA", "BETA", "GAMMA"]:
        print("[PASS] Task 2: fan_out_strict_taskgroup preserved order.")
    else:
        print(f"[FAIL] Task 2: tg_res={tg_res!r}.")

    counts = await count_taskgroup_errors(["val:1", "run:2", "val:3", "ok"], _worker_mixed)
    if counts == {"ValueError": 2, "RuntimeError": 1}:
        print("[PASS] Task 3: count_taskgroup_errors separated ExceptionGroup via except*.")
    else:
        print(f"[FAIL] Task 3: counts={counts!r}.")


if __name__ == "__main__":
    asyncio.run(_run_checks())
