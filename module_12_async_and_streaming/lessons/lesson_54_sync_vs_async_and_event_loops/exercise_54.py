# Lesson 54 Exercise: Sync vs. Async & Event Loops
# Complete each # TODO function using async def, await, asyncio.sleep, and asyncio.run.
# Run this file until every check at the bottom prints [PASS]!

from __future__ import annotations

import asyncio
import inspect
import time


# --- Task 1: Non-blocking simulated tool call ---
async def fetch_tool_result(
    tool_name: str, query: str, delay_s: float = 0.01
) -> dict[str, object]:
    """Wait asynchronously for delay_s and return {'tool': ..., 'query': ..., 'ok': True}."""
    # TODO: await asyncio.sleep(delay_s) and return the result dict
    return {}


# --- Task 2: Sequential awaiting ---
async def run_two_tools_sequentially(
    query: str, delay_s: float = 0.03
) -> list[dict[str, object]]:
    """Await 'docs' first, then await 'status', and return [docs_res, status_res]."""
    # TODO: Await fetch_tool_result twice, one after the other
    return []


# --- Task 3: Concurrent execution ---
async def run_two_tools_concurrently(
    query: str, delay_s: float = 0.03
) -> list[dict[str, object]]:
    """Schedule 'docs' and 'status' to run concurrently and return [docs_res, status_res]."""
    # TODO: Use asyncio.create_task() for both calls and await them (or asyncio.gather)
    return []


# --- Task 4: Detect an unawaited coroutine object ---
def is_unawaited_coroutine(obj: object) -> bool:
    """Return True if obj is a coroutine object produced by calling an async def."""
    # TODO: Return inspect.iscoroutine(obj)
    return False


# ================= CHECKS (do not edit below) =================
async def _run_checks() -> None:
    print("=== Lesson 54 Exercise Checks ===")

    res = await fetch_tool_result("search", "asyncio", delay_s=0.01)
    if res == {"tool": "search", "query": "asyncio", "ok": True}:
        print("[PASS] Task 1: fetch_tool_result awaited and returned expected dict.")
    elif res == {}:
        print("[TODO] Task 1: fetch_tool_result returned {}.")
    else:
        print(f"[FAIL] Task 1: unexpected result {res!r}.")

    t0 = time.perf_counter()
    seq = await run_two_tools_sequentially("rate limits", delay_s=0.03)
    seq_ms = (time.perf_counter() - t0) * 1000
    expected = [
        {"tool": "docs", "query": "rate limits", "ok": True},
        {"tool": "status", "query": "rate limits", "ok": True},
    ]
    if seq == []:
        print("[TODO] Task 2: run_two_tools_sequentially returned [].")
    elif seq == expected and seq_ms >= 50:
        print(f"[PASS] Task 2: sequential run took {seq_ms:.1f} ms (>= 50 ms).")
    else:
        print(f"[FAIL] Task 2: seq={seq!r}, seq_ms={seq_ms:.1f}.")

    t1 = time.perf_counter()
    conc = await run_two_tools_concurrently("rate limits", delay_s=0.03)
    conc_ms = (time.perf_counter() - t1) * 1000
    if conc == []:
        print("[TODO] Task 3: run_two_tools_concurrently returned [].")
    elif conc == expected and conc_ms < 55:
        print(f"[PASS] Task 3: concurrent run took {conc_ms:.1f} ms (< 55 ms).")
    else:
        print(f"[FAIL] Task 3: conc={conc!r}, conc_ms={conc_ms:.1f}.")

    coro = fetch_tool_result("probe", "test", delay_s=0.0)
    is_coro = is_unawaited_coroutine(coro)
    not_coro = is_unawaited_coroutine("plain string")
    coro.close()
    if is_coro is True and not_coro is False:
        print("[PASS] Task 4: is_unawaited_coroutine detected coroutine object accurately.")
    else:
        print(f"[TODO/FAIL] Task 4: is_coro={is_coro!r}, not_coro={not_coro!r}.")


if __name__ == "__main__":
    asyncio.run(_run_checks())
