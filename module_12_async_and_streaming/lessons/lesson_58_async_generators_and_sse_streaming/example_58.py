"""Lesson 58 Example: Async Generators & SSE Streaming.

Demonstrates async def + yield, consuming streams with async for, parsing
Server-Sent Events (SSE), and emitting typed agent progress events.
"""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from dataclasses import dataclass
import json
from typing import Literal

EventKind = Literal["token", "tool_start", "tool_end", "done"]


@dataclass(frozen=True)
class StreamEvent:
    """Immutable typed event emitted by a streaming agent."""

    kind: EventKind
    data: dict[str, object]


def parse_sse_line(raw_line: str) -> dict[str, object] | Literal["DONE"] | None:
    """Parse one Server-Sent Events line into a dict, 'DONE', or None."""
    line = raw_line.strip()
    if not line or line.startswith(":"):
        return None
    if not line.startswith("data:"):
        return None
    payload = line[5:].strip()
    if payload == "[DONE]":
        return "DONE"
    parsed = json.loads(payload)
    if not isinstance(parsed, dict):
        raise ValueError(f"Expected JSON object in SSE data line, got {type(parsed).__name__}")
    return parsed


async def fake_sse_transport(lines: list[str], delay_s: float = 0.01) -> AsyncIterator[str]:
    """Simulate receiving raw SSE lines one chunk at a time over the network."""
    for line in lines:
        await asyncio.sleep(delay_s)
        yield line


async def stream_agent_events(lines: list[str]) -> AsyncIterator[StreamEvent]:
    """Decode raw SSE lines into typed StreamEvent objects."""
    async for raw_line in fake_sse_transport(lines, delay_s=0.01):
        parsed = parse_sse_line(raw_line)
        if parsed is None:
            continue
        if parsed == "DONE":
            yield StreamEvent(kind="done", data={"status": "complete"})
            return
        event_type = str(parsed.get("type", "token"))
        if event_type in ("token", "tool_start", "tool_end", "done"):
            yield StreamEvent(kind=event_type, data=parsed)  # type: ignore[arg-type]


async def main() -> None:
    sample_sse_lines = [
        ": keep-alive ping",
        "",
        'data: {"type": "tool_start", "tool": "search_docs"}',
        'data: {"type": "tool_end", "tool": "search_docs", "hits": 2}',
        'data: {"type": "token", "text": "Async "}',
        'data: {"type": "token", "text": "streams "}',
        'data: {"type": "token", "text": "stay responsive."}',
        "data: [DONE]",
        'data: {"type": "token", "text": "IGNORED AFTER DONE"}',
    ]

    transcript: list[str] = []
    async for event in stream_agent_events(sample_sse_lines):
        if event.kind == "tool_start":
            print(f"[TOOL START] {event.data['tool']}")
        elif event.kind == "tool_end":
            print(f"[TOOL END]   {event.data['tool']} (hits={event.data['hits']})")
        elif event.kind == "token":
            chunk = str(event.data["text"])
            transcript.append(chunk)
            print(f"[TOKEN]      {chunk!r}")
        elif event.kind == "done":
            print(f"[DONE]       status={event.data['status']}")

    print(f"\nFinal assembled text: {''.join(transcript)!r}")


if __name__ == "__main__":
    asyncio.run(main())
