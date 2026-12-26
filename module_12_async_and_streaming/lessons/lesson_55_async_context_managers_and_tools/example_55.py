"""Lesson 55 Example: Async Context Managers & Non-Blocking Tool Clients.

Demonstrates __aenter__/__aexit__, async with, and @asynccontextmanager for
safe connection setup and guaranteed cleanup of async agent tools.
"""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from types import TracebackType


class AsyncToolSession:
    """Class-based async context manager simulating an HTTP or DB tool client."""

    def __init__(self, service_name: str, latency_s: float = 0.01) -> None:
        self.service_name = service_name
        self.latency_s = latency_s
        self.is_open = False
        self.calls = 0

    async def __aenter__(self) -> AsyncToolSession:
        await asyncio.sleep(self.latency_s)
        self.is_open = True
        print(f"[OPEN]  session={self.service_name}")
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> bool:
        await asyncio.sleep(self.latency_s)
        self.is_open = False
        status = "clean" if exc_type is None else f"error:{exc_type.__name__}"
        print(f"[CLOSE] session={self.service_name} calls={self.calls} status={status}")
        # Returning False ensures exceptions propagate instead of being swallowed.
        return False

    async def query(self, payload: str) -> str:
        if not self.is_open:
            raise RuntimeError(f"Session '{self.service_name}' is not open.")
        await asyncio.sleep(self.latency_s)
        self.calls += 1
        return f"{self.service_name}:{payload}"


@asynccontextmanager
async def open_search_tool(index_name: str, latency_s: float = 0.01) -> AsyncIterator[dict[str, object]]:
    """Generator-style async context manager using @asynccontextmanager."""
    await asyncio.sleep(latency_s)
    client: dict[str, object] = {"index": index_name, "open": True, "hits": 0}
    print(f"[OPEN]  search_index={index_name}")
    try:
        yield client
    finally:
        await asyncio.sleep(latency_s)
        client["open"] = False
        print(f"[CLOSE] search_index={index_name} hits={client['hits']}")


async def main() -> None:
    print("--- 1. Happy path with nested async with ---")
    async with AsyncToolSession("vector_db") as db, open_search_tool("runbooks") as idx:
        db_res = await db.query("top_k=3")
        idx["hits"] = 3
        print(f"DB response: {db_res}")
        print(f"Search hits: {idx['hits']}")

    print(f"After exit -> db.is_open={db.is_open}, idx['open']={idx['open']}")

    print("\n--- 2. Guaranteed cleanup when tool raises ---")
    try:
        async with AsyncToolSession("http_api") as http:
            print(await http.query("/health"))
            raise ConnectionError("upstream reset")
    except ConnectionError as exc:
        print(f"Caught outside block: {exc} (http.is_open={http.is_open})")


if __name__ == "__main__":
    asyncio.run(main())
