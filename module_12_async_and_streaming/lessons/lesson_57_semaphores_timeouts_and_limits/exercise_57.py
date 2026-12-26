# Lesson 57 Exercise: Semaphores, Timeouts & Rate Limits
# Complete each # TODO section using asyncio.Semaphore, asyncio.timeout, and time.monotonic.
# Run this file until every check at the bottom prints [PASS]!

from __future__ import annotations

import asyncio
from collections import deque
from collections.abc import Awaitable, Callable
import time


# --- Task 1: Bound concurrency with asyncio.Semaphore ---
async def run_with_concurrency_limit(
    items: list[str],
    worker: Callable[[str], Awaitable[str]],
    limit: int,
) -> list[str]:
    """Run worker(item) concurrently while ensuring at most `limit` run at the same time."""
    # TODO: Create sem = asyncio.Semaphore(limit) and guard each worker(item) with `async with sem:`
    return []


# --- Task 2: Enforce a per-call timeout with asyncio.timeout ---
async def call_with_timeout(
    coro: Awaitable[str],
    timeout_s: float,
    fallback: str,
) -> str:
    """Await coro inside asyncio.timeout(timeout_s); return fallback if TimeoutError occurs."""
    # TODO: Use `async with asyncio.timeout(timeout_s):` and catch TimeoutError
    return ""


# --- Task 3: Simple sliding-window rate limiter ---
class SimpleRateLimiter:
    """Allow at most max_calls calls per window_s seconds."""

    def __init__(self, max_calls: int, window_s: float) -> None:
        self.max_calls = max_calls
        self.window_s = window_s
        self._timestamps: deque[float] = deque()
        self._lock = asyncio.Lock()

    async def acquire(self) -> float:
        """Wait until a slot is available and return total seconds slept."""
        # TODO: Pop expired timestamps, append now if under max_calls, otherwise sleep until oldest expires
        return -1.0


# ================= CHECKS (do not edit below) =================
async def _run_checks() -> None:
    print("=== Lesson 57 Exercise Checks ===")

    active = 0
    peak = 0

    async def _tracked_worker(item: str) -> str:
        nonlocal active, peak
        active += 1
        peak = max(peak, active)
        await asyncio.sleep(0.015)
        active -= 1
        return f"done:{item}"

    items = ["a", "b", "c", "d", "e"]
    res = await run_with_concurrency_limit(items, _tracked_worker, limit=2)
    if res == []:
        print("[TODO] Task 1: run_with_concurrency_limit returned [].")
    elif res == [f"done:{x}" for x in items] and peak <= 2:
        print(f"[PASS] Task 1: concurrency capped at peak={peak} (limit=2).")
    else:
        print(f"[FAIL] Task 1: res={res!r}, peak={peak}.")

    async def _fast() -> str:
        await asyncio.sleep(0.01)
        return "fast-ok"

    async def _slow() -> str:
        await asyncio.sleep(0.1)
        return "too-late"

    fast_coro = _fast()
    slow_coro = _slow()
    fast_out = await call_with_timeout(fast_coro, 0.05, "fallback")
    slow_out = await call_with_timeout(slow_coro, 0.02, "fallback")
    for coro in (fast_coro, slow_coro):
        if coro.cr_frame is not None:
            coro.close()
    if fast_out == "" and slow_out == "":
        print("[TODO] Task 2: call_with_timeout returned empty strings.")
    elif fast_out == "fast-ok" and slow_out == "fallback":
        print("[PASS] Task 2: call_with_timeout returned fast result and timeout fallback.")
    else:
        print(f"[FAIL] Task 2: fast_out={fast_out!r}, slow_out={slow_out!r}.")

    limiter = SimpleRateLimiter(max_calls=2, window_s=0.04)
    w1 = await limiter.acquire()
    w2 = await limiter.acquire()
    w3 = await limiter.acquire()
    if w1 == -1.0:
        print("[TODO] Task 3: SimpleRateLimiter.acquire not implemented yet.")
    elif w1 == 0.0 and w2 == 0.0 and w3 > 0.0:
        print(f"[PASS] Task 3: 3rd call waited {w3 * 1000:.1f} ms for window reset.")
    else:
        print(f"[FAIL] Task 3: waited={(w1, w2, w3)!r}.")


if __name__ == "__main__":
    asyncio.run(_run_checks())
