# Lesson 55 Exercise: Async Context Managers & Non-Blocking Tools
# Complete each # TODO section using __aenter__, __aexit__, async with, and @asynccontextmanager.
# Run this file until every check at the bottom prints [PASS]!

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from types import TracebackType


# --- Task 1: Class-based async context manager ---
class AsyncAuditClient:
    """Async client that tracks open state and recorded events."""

    def __init__(self, name: str) -> None:
        self.name = name
        self.is_open = False
        self.events: list[str] = []

    async def __aenter__(self) -> AsyncAuditClient:
        # TODO: await asyncio.sleep(0.01), set self.is_open = True, return self
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> bool:
        # TODO: await asyncio.sleep(0.01), set self.is_open = False, return False
        return False

    async def record(self, event: str) -> None:
        if not self.is_open:
            raise RuntimeError("Audit client is not open.")
        await asyncio.sleep(0.01)
        self.events.append(event)


# --- Task 2: @asynccontextmanager helper ---
@asynccontextmanager
async def managed_tool_pool(log: list[str], pool_name: str) -> AsyncIterator[dict[str, object]]:
    """Append 'open:<pool_name>', yield {'name': pool_name, 'calls': 0}, and always append 'close:<pool_name>'."""
    # TODO: await asyncio.sleep(0.01), append open log, try/yield/finally close log
    yield {}


# --- Task 3: Use async with and guarantee cleanup on error ---
async def run_with_guaranteed_cleanup(log: list[str], should_fail: bool) -> str:
    """Open managed_tool_pool(log, 'db'), increment calls, raise RuntimeError if should_fail else return 'ok'."""
    # TODO: Implement using `async with managed_tool_pool(log, "db") as pool:`
    return ""


# ================= CHECKS (do not edit below) =================
async def _run_checks() -> None:
    print("=== Lesson 55 Exercise Checks ===")

    client = AsyncAuditClient("agent_audit")
    try:
        async with client as active:
            if not active.is_open:
                print("[TODO] Task 1: __aenter__ did not set is_open = True.")
            else:
                await active.record("tool_call:search")
        if client.is_open is False and client.events == ["tool_call:search"]:
            print("[PASS] Task 1: AsyncAuditClient opened, recorded, and closed cleanly.")
        elif client.events == ["tool_call:search"] and client.is_open is True:
            print("[FAIL] Task 1: __aexit__ did not set is_open = False.")
    except RuntimeError as exc:
        print(f"[TODO/FAIL] Task 1: {exc}")

    ok_log: list[str] = []
    res = await run_with_guaranteed_cleanup(ok_log, should_fail=False)
    if res == "" and ok_log == []:
        print("[TODO] Task 2/3: managed_tool_pool and run_with_guaranteed_cleanup not implemented yet.")
    elif res == "ok" and ok_log == ["open:db", "close:db"]:
        print("[PASS] Task 2: managed_tool_pool opened and closed on happy path.")
    else:
        print(f"[FAIL] Task 2: res={res!r}, ok_log={ok_log!r}.")

    fail_log: list[str] = []
    caught = False
    try:
        await run_with_guaranteed_cleanup(fail_log, should_fail=True)
    except RuntimeError:
        caught = True
    if caught and fail_log == ["open:db", "close:db"]:
        print("[PASS] Task 3: cleanup ran even when RuntimeError was raised.")
    elif fail_log == []:
        print("[TODO] Task 3: waiting for run_with_guaranteed_cleanup implementation.")
    else:
        print(f"[FAIL] Task 3: caught={caught}, fail_log={fail_log!r}.")


if __name__ == "__main__":
    asyncio.run(_run_checks())
