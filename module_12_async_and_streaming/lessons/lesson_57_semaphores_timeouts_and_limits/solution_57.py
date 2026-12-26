# Lesson 57 Solution: Semaphores, Timeouts & Rate Limits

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
    sem = asyncio.Semaphore(limit)

    async def _guarded(item: str) -> str:
        async with sem:
            return await worker(item)

    return list(await asyncio.gather(*(_guarded(item) for item in items)))


# --- Task 2: Enforce a per-call timeout with asyncio.timeout ---
async def call_with_timeout(
    coro: Awaitable[str],
    timeout_s: float,
    fallback: str,
) -> str:
    """Await coro inside asyncio.timeout(timeout_s); return fallback if TimeoutError occurs."""
    try:
        async with asyncio.timeout(timeout_s):
            return await coro
    except TimeoutError:
        return fallback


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
        waited = 0.0
        while True:
            async with self._lock:
                now = time.monotonic()
                while self._timestamps and now - self._timestamps[0] >= self.window_s:
                    self._timestamps.popleft()
                if len(self._timestamps) < self.max_calls:
                    self._timestamps.append(now)
                    return waited
                sleep_for = self.window_s - (now - self._timestamps[0])
            await asyncio.sleep(sleep_for)
            waited += sleep_for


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
    if res == [f"done:{x}" for x in items] and peak <= 2:
        print(f"[PASS] Task 1: concurrency capped at peak={peak} (limit=2).")
    else:
        print(f"[FAIL] Task 1: res={res!r}, peak={peak}.")

    async def _fast() -> str:
        await asyncio.sleep(0.01)
        return "fast-ok"

    async def _slow() -> str:
        await asyncio.sleep(0.1)
        return "too-late"

    fast_out = await call_with_timeout(_fast(), 0.05, "fallback")
    slow_out = await call_with_timeout(_slow(), 0.02, "fallback")
    if fast_out == "fast-ok" and slow_out == "fallback":
        print("[PASS] Task 2: call_with_timeout returned fast result and timeout fallback.")
    else:
        print(f"[FAIL] Task 2: fast_out={fast_out!r}, slow_out={slow_out!r}.")

    limiter = SimpleRateLimiter(max_calls=2, window_s=0.04)
    w1 = await limiter.acquire()
    w2 = await limiter.acquire()
    w3 = await limiter.acquire()
    if w1 == 0.0 and w2 == 0.0 and w3 > 0.0:
        print(f"[PASS] Task 3: 3rd call waited {w3 * 1000:.1f} ms for window reset.")
    else:
        print(f"[FAIL] Task 3: waited={(w1, w2, w3)!r}.")


if __name__ == "__main__":
    asyncio.run(_run_checks())
