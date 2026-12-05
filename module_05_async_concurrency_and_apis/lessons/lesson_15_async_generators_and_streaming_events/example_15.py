"""Lesson 15 Example: Async Generators & Streaming -> Live Agent Event Streams.

WHAT WE ARE BUILDING:
- Part A: A synchronous generator (`sync_step_numbers`) using `yield` and a Server-Sent
  Events parser (`parse_sse_line`) that handles `data: {...}`, `data: [DONE]`, and comments.
- Part B: An async generator (`stream_agent_run`) emitting typed agent events (`thinking`,
  `tool_start`, `tool_result`, `token`, `done`) consumed live with `async for`.

WHY IT MATTERS:
- Multi-step agents can take several seconds to plan, run tools, and write a response.
- Streaming typed events and tokens as they happen keeps the UI responsive from
  millisecond 1 instead of blocking behind a blank loading spinner.

HOW IT WORKS:
1. `async def ... yield` creates an async generator (`AsyncIterator[dict[str, str]]`).
2. Callers iterate with `async for ev in stream_agent_run(...):` inside an `async def`.
3. `parse_sse_line` strips whitespace, checks `.startswith("data:")`, slices past
   `"data:"` with `len("data:")`, ignores `[DONE]`, and decodes JSON with `json.loads()`.
4. `"".join(tokens)` reassembles streamed token chunks into the final text string.

Run this file:
    python module_05_async_concurrency_and_apis/lessons/lesson_15_async_generators_and_streaming_events/example_15.py
"""

import asyncio
import json  # Built-in JSON parser used to decode SSE `data:` payloads
from typing import AsyncIterator  # Return type hint for async generators consumed via `async for`


def sync_step_numbers(limit: int):
    """Simple synchronous generator yielding 1..limit one item at a time."""
    for i in range(1, limit + 1):
        # `yield` pauses the function, hands `i` to the caller, and resumes right here next step.
        yield i


def parse_sse_line(line: str) -> dict[str, str] | None:
    """Parse one Server-Sent Events line like 'data: {\"type\": \"token\", \"text\": \"Hi\"}'.

    Return type `dict[str, str] | None` means either a string-keyed dict OR `None`
    (for blank lines, `: keep-alive` comments, or the `data: [DONE]` end-of-stream marker).
    """
    stripped = line.strip()  # Remove surrounding spaces and trailing `\n`
    if not stripped.startswith("data:"):
        # Ignores blank lines (`""`) and SSE comment lines (`": keep-alive"`)
        return None
    # Slice everything after `"data:"` (`len("data:") == 5`) and trim leading/trailing spaces
    payload = stripped[len("data:") :].strip()
    if not payload or payload == "[DONE]":
        # Empty `data:` or `[DONE]` sentinel signals stream completion, not JSON
        return None
    return dict(json.loads(payload))


async def stream_agent_run(goal: str) -> AsyncIterator[dict[str, str]]:
    """Simulate a streaming agent emitting status, tool, and token events asynchronously."""
    # Combining `async def` + `yield` creates an async generator (consumed with `async for`).
    yield {"event": "thinking", "detail": f"Planning steps for: {goal}"}
    await asyncio.sleep(0.02)

    yield {"event": "tool_start", "tool": "search_runbook"}
    await asyncio.sleep(0.03)
    yield {"event": "tool_result", "tool": "search_runbook", "output": "Check DB pool limit"}

    # Stream final answer words one token chunk at a time
    for token in ["Increase ", "DB ", "pool ", "to ", "50."]:
        await asyncio.sleep(0.01)
        yield {"event": "token", "text": token}

    yield {"event": "done", "status": "completed"}


async def main() -> None:
    """Run Part A (sync generator & SSE parsing) and Part B (live async event stream)."""
    # ------------------------------------------------------------------
    # PART A: Simple Generator & SSE Line Parsing Basics
    # ------------------------------------------------------------------
    print("=== PART A: SIMPLE GENERATOR & SSE PARSING BASICS ===")
    # `list(...)` pulls every yielded value from the lazy generator into a concrete list
    print("Sync generator values:", list(sync_step_numbers(3)))
    print("Parsed SSE:", parse_sse_line('data: {"type": "token", "text": "Hello"}'))
    print("Done sentinel:", parse_sse_line("data: [DONE]"), "\n")

    # ------------------------------------------------------------------
    # PART B: Live Streaming Agent Event Loop
    # ------------------------------------------------------------------
    print("=== PART B: STREAMING AGENT EVENTS ===")
    tokens: list[str] = []
    # `async for` awaits each next item from `stream_agent_run(...)` until exhausted
    async for ev in stream_agent_run("Fix connection timeout"):
        if ev["event"] == "token":
            tokens.append(ev["text"])
        else:
            print(f"  [EVENT] {ev}")

    # `"".join(tokens)` glues all collected token chunks into one clean string
    print("Streamed final text:", "".join(tokens))


if __name__ == "__main__":
    asyncio.run(main())
