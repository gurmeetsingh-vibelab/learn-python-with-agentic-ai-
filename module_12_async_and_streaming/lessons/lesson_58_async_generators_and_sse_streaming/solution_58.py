# Lesson 58 Solution: Async Generators & SSE Streaming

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
    line = raw_line.strip()
    if not line or line.startswith(":") or not line.startswith("data:"):
        return None
    payload = line[5:].strip()
    if payload == "[DONE]":
        return "DONE"
    parsed = json.loads(payload)
    if not isinstance(parsed, dict):
        raise ValueError(f"Expected JSON object in SSE line, got {type(parsed).__name__}")
    return parsed


# --- Task 2: Async generator yielding parsed SSE dicts until [DONE] ---
async def stream_sse_dicts(
    lines: list[str], delay_s: float = 0.0
) -> AsyncIterator[dict[str, object]]:
    """Yield each parsed dict from lines and stop immediately when 'DONE' is seen."""
    for raw_line in lines:
        if delay_s > 0:
            await asyncio.sleep(delay_s)
        parsed = parse_sse_line(raw_line)
        if parsed is None:
            continue
        if parsed == "DONE":
            return
        yield parsed


# --- Task 3: Async generator emitting typed agent progress events ---
async def emit_agent_progress(
    tool_name: str, tokens: list[str]
) -> AsyncIterator[StreamEvent]:
    """Yield tool_start, tool_end, each token, and final done StreamEvent."""
    yield StreamEvent(kind="tool_start", data={"tool": tool_name})
    await asyncio.sleep(0.005)
    yield StreamEvent(kind="tool_end", data={"tool": tool_name})
    for tok in tokens:
        await asyncio.sleep(0.005)
        yield StreamEvent(kind="token", data={"text": tok})
    yield StreamEvent(kind="done", data={"status": "complete"})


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
        print("[FAIL] Task 1: parse_sse_line did not match expected outputs.")

    raw = [
        ": keep-alive",
        'data: {"seq": 1}',
        'data: {"seq": 2}',
        "data: [DONE]",
        'data: {"seq": 3}',
    ]
    collected = [item async for item in stream_sse_dicts(raw, delay_s=0.005)]
    if collected == [{"seq": 1}, {"seq": 2}]:
        print("[PASS] Task 2: stream_sse_dicts stopped cleanly at [DONE].")
    else:
        print(f"[FAIL] Task 2: collected={collected!r}.")

    events = [ev async for ev in emit_agent_progress("web_search", ["Hello ", "world!"])]
    kinds = [ev.kind for ev in events]
    if kinds == ["tool_start", "tool_end", "token", "token", "done"]:
        print("[PASS] Task 3: emit_agent_progress yielded full typed event sequence.")
    else:
        print(f"[FAIL] Task 3: kinds={kinds!r}.")


if __name__ == "__main__":
    asyncio.run(_run_checks())
