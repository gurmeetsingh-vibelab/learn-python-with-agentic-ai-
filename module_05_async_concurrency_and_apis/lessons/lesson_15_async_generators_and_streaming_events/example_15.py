"""Lesson 15 Example: Async Generators & Streaming -> Live Agent Event Streams.

Run this file:
    python module_05_async_concurrency_and_apis/lessons/lesson_15_async_generators_and_streaming_events/example_15.py
"""

import asyncio
import json
from typing import AsyncIterator


def sync_step_numbers(limit: int):
    """Simple synchronous generator yielding 1..limit one at a time."""
    for i in range(1, limit + 1):
        yield i


def parse_sse_line(line: str) -> dict[str, str] | None:
    """Parse one Server-Sent Events line like 'data: {\"type\": \"token\", \"text\": \"Hi\"}'."""
    stripped = line.strip()
    if not stripped.startswith("data:"):
        return None
    payload = stripped[len("data:") :].strip()
    if not payload or payload == "[DONE]":
        return None
    return dict(json.loads(payload))


async def stream_agent_run(goal: str) -> AsyncIterator[dict[str, str]]:
    """Simulate a streaming agent emitting status, tool, and token events."""
    yield {"event": "thinking", "detail": f"Planning steps for: {goal}"}
    await asyncio.sleep(0.02)

    yield {"event": "tool_start", "tool": "search_runbook"}
    await asyncio.sleep(0.03)
    yield {"event": "tool_result", "tool": "search_runbook", "output": "Check DB pool limit"}

    for token in ["Increase ", "DB ", "pool ", "to ", "50."]:
        await asyncio.sleep(0.01)
        yield {"event": "token", "text": token}

    yield {"event": "done", "status": "completed"}


async def main() -> None:
    # ------------------------------------------------------------------
    # PART A: Simple Generator & SSE Line Parsing Basics
    # ------------------------------------------------------------------
    print("=== PART A: SIMPLE GENERATOR & SSE PARSING BASICS ===")
    print("Sync generator values:", list(sync_step_numbers(3)))
    print("Parsed SSE:", parse_sse_line('data: {"type": "token", "text": "Hello"}'))
    print("Done sentinel:", parse_sse_line("data: [DONE]"), "\n")

    # ------------------------------------------------------------------
    # PART B: Live Streaming Agent Event Loop
    # ------------------------------------------------------------------
    print("=== PART B: STREAMING AGENT EVENTS ===")
    tokens: list[str] = []
    async for ev in stream_agent_run("Fix connection timeout"):
        if ev["event"] == "token":
            tokens.append(ev["text"])
        else:
            print(f"  [EVENT] {ev}")

    print("Streamed final text:", "".join(tokens))


if __name__ == "__main__":
    asyncio.run(main())
