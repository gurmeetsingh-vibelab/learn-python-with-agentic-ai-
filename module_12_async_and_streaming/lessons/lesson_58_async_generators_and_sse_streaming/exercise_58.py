# Lesson 58 Exercise: Async Generators & SSE Streaming
# Complete each # TODO section using async def + yield, async for, and SSE parsing.
# Run this file until every check at the bottom prints [PASS]!

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from dataclasses import dataclass
import json
from typing import Literal

EventKind = Literal["token", "tool_start", "tool_end", "done"]


@dataclass(frozen=True)
class StreamEvent:
    kind: EventKind
    data: dict[str, object]


# --- Task 1: Parse a single SSE line ---
def parse_sse_line(raw_line: str) -> dict[str, object] | Literal["DONE"] | None:
    """Ignore blank/comment/non-data lines; return 'DONE' for [DONE]; else JSON dict."""
    # TODO: Handle empty lines, ':' comments, non-'data:' lines, 'data: [DONE]', and json.loads(...)
    return None


# --- Task 2: Async generator yielding parsed SSE dicts until [DONE] ---
async def stream_sse_dicts(
    lines: list[str], delay_s: float = 0.0
) -> AsyncIterator[dict[str, object]]:
    """Yield each parsed dict from lines and stop immediately when 'DONE' is seen."""
    # TODO: Loop through lines, optionally await asyncio.sleep(delay_s), call parse_sse_line
    if False:
        yield {}


# --- Task 3: Async generator emitting typed agent progress events ---
async def emit_agent_progress(
    tool_name: str, tokens: list[str]
) -> AsyncIterator[StreamEvent]:
    """Yield tool_start, tool_end, each token, and final done StreamEvent."""
    # TODO: Yield StreamEvent objects in order with small asyncio.sleep(0.005) steps
    if False:
        yield StreamEvent(kind="done", data={})


# ================= CHECKS (do not edit below) =================
async def _run_checks() -> None:
    print("=== Lesson 58 Exercise Checks ===")

    if (
        parse_sse_line("") is None
        and parse_sse_line(": ping") is None
        and parse_sse_line("data: [DONE]") == "DONE"
        and parse_sse_line('data: {"text": "hi"}') == {"text": "hi"}
    ):
        print("[PASS] Task 1: parse_sse_line handled comments, data JSON, and [DONE].")
    else:
        print("[TODO/FAIL] Task 1: parse_sse_line did not match expected outputs.")

    raw = [
        ": keep-alive",
        'data: {"seq": 1}',
        'data: {"seq": 2}',
        "data: [DONE]",
        'data: {"seq": 3}',
    ]
    collected = [item async for item in stream_sse_dicts(raw, delay_s=0.005)]
    if collected == []:
        print("[TODO] Task 2: stream_sse_dicts yielded no events.")
    elif collected == [{"seq": 1}, {"seq": 2}]:
        print("[PASS] Task 2: stream_sse_dicts stopped cleanly at [DONE].")
    else:
        print(f"[FAIL] Task 2: collected={collected!r}.")

    events = [ev async for ev in emit_agent_progress("web_search", ["Hello ", "world!"])]
    kinds = [ev.kind for ev in events]
    if events == []:
        print("[TODO] Task 3: emit_agent_progress yielded no events.")
    elif kinds == ["tool_start", "tool_end", "token", "token", "done"]:
        print("[PASS] Task 3: emit_agent_progress yielded full typed event sequence.")
    else:
        print(f"[FAIL] Task 3: kinds={kinds!r}.")


if __name__ == "__main__":
    asyncio.run(_run_checks())
