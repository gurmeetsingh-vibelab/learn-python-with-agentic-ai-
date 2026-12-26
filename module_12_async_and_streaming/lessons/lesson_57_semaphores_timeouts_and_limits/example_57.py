"""Lesson 57 Example: Semaphores, Timeouts & Rate-Limit Windows.

Shows how to protect downstream LLM and search APIs with asyncio.Semaphore,
asyncio.timeout(), and a simple sliding-window rate limiter.
"""

from __future__ import annotations

import asyncio
from collections import deque
import time


class RateLimitWindow:
    """Sliding-window rate limiter tracking recent request timestamps."""

    def __init__(self, max_requests: int, window_s: float) -> None:
        if max_requests < 1:
            raise ValueError("max_requests must be >= 1")
        if window_s <= 0:
            raise ValueError("window_s must be > 0")
        self.max_requests = max_requests
        self.window_s = window_s
        self._timestamps: deque[float] = deque()
        self._lock = asyncio.Lock()

    async def acquire(self) -> float:
        """Wait until a request slot fits inside the rolling window; return waited seconds."""
        waited = 0.0
        while True:
            async with self._lock:
                now = time.monotonic()
                while self._timestamps and now - self._timestamps[0] >= self.window_s:
                    self._timestamps.popleft()
                if len(self._timestamps) < self.max_requests:
                    self._timestamps.append(now)
                    return waited
                sleep_for = self.window_s - (now - self._timestamps[0])
            await asyncio.sleep(sleep_for)
            waited += sleep_for


async def guarded_api_call(
    request_id: int,
    latency_s: float,
    sem: asyncio.Semaphore,
    limiter: RateLimitWindow,
    timeout_s: float,
    stats: dict[str, int],
) -> str:
    """Run one API call protected by a semaphore, rate-limit window, and timeout."""
    async with sem:
        waited_s = await limiter.acquire()
        stats["active"] += 1
        stats["peak_active"] = max(stats["peak_active"], stats["active"])
        try:
            async with asyncio.timeout(timeout_s):
                await asyncio.sleep(latency_s)
            return f"req-{request_id}:ok (waited={waited_s * 1000:.0f}ms)"
        except TimeoutError:
            stats["timeouts"] += 1
            return f"req-{request_id}:timeout"
        finally:
            stats["active"] -= 1


async def main() -> None:
    sem = asyncio.Semaphore(2)
    limiter = RateLimitWindow(max_requests=3, window_s=0.05)
    stats = {"active": 0, "peak_active": 0, "timeouts": 0}

    latencies = [0.01, 0.01, 0.01, 0.08, 0.01, 0.01]  # req-4 exceeds 0.03s timeout
    started = time.perf_counter()
    results = await asyncio.gather(
        *(
            guarded_api_call(i, lat, sem, limiter, timeout_s=0.03, stats=stats)
            for i, lat in enumerate(latencies, start=1)
        )
    )
    elapsed_ms = (time.perf_counter() - started) * 1000

    print(f"Completed {len(results)} calls in {elapsed_ms:.1f} ms")
    print(f"Peak concurrent in-flight: {stats['peak_active']} (limit=2)")
    print(f"Timed-out requests:        {stats['timeouts']}")
    for line in results:
        print(f"  - {line}")


if __name__ == "__main__":
    asyncio.run(main())
