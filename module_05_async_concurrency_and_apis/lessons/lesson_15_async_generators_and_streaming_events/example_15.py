"""Lesson 15 Example: Async Generators & Streaming -> Live Research Event Streams.

THE BIG PICTURE:
- Module 05 builds the Concurrent Research Agent (`project_concurrent_research_agent`),
  which queries multiple external sources in parallel, respects API rate limits, and
  streams live progress events to the user.
- This lesson is Step 3 of 3: Async generators (`async def ... yield`), `async for`,
  and Server-Sent Events (SSE) parsing for live streaming output.

THE PROBLEM WE ARE SOLVING:
- Multi-source research agents can take several seconds to plan, query APIs, and
  synthesize a brief. Waiting for the slowest source before printing anything makes
  the UI appear frozen behind a blank loading spinner.
- Streaming typed events and tokens as they happen keeps the UI responsive from
  millisecond 1.

HOW IT WORKS:
1. `async def ... yield` creates an async generator (`AsyncIterator[dict[str, str]]`).
2. Callers iterate with `async for ev in stream_research_run(...):` inside an `async def`.
3. `parse_sse_line` strips whitespace, checks `.startswith("data:")`, slices past
   `"data:"` with `len("data:")`, ignores `[DONE]`, and decodes JSON with `json.loads()`.
4. `"".join(tokens)` reassembles streamed token chunks into the final brief string.

Run this file:
    python module_05_async_concurrency_and_apis/lessons/lesson_15_async_generators_and_streaming_events/example_15.py
"""

import asyncio  # Built-in event loop and async sleep
import json     # Built-in JSON parser used to decode SSE `data:` payloads
import sys      # Used for sys.argv and sys.stdin.isatty() interactive-mode detection
from typing import AsyncIterator  # Return type hint for async generators consumed via `async for`


def iter_research_stages(stages: list[str]):
    """Simple synchronous generator yielding research pipeline stages one at a time."""
    for idx, stage in enumerate(stages, start=1):
        # `yield` pauses the function, hands the item to the caller, and resumes here next step.
        yield f"{idx}. {stage}"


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


async def stream_research_run(topic: str) -> AsyncIterator[dict[str, str]]:
    """Simulate a streaming research agent emitting plan, tool, and token events."""
    # Combining `async def` + `yield` creates an async generator (consumed with `async for`).
    yield {"event": "plan", "detail": f"Querying sources for: {topic}"}
    await asyncio.sleep(0.02)

    yield {"event": "tool_start", "tool": "arxiv_search"}
    await asyncio.sleep(0.03)
    yield {"event": "tool_result", "tool": "arxiv_search", "output": "Found 3 relevant papers"}

    # Stream final synthesis words one token chunk at a time
    for token in ["Use ", "semaphores ", "with ", "isolated ", "timeouts."]:
        await asyncio.sleep(0.01)
        yield {"event": "token", "text": token}

    yield {"event": "done", "status": "completed"}


async def main() -> None:
    """Run Part A (sync generator & SSE parsing) and Part B (live async event stream)."""
    # ------------------------------------------------------------------
    # PART A: Generator & SSE Line Parsing Basics (Research Pipeline)
    # ------------------------------------------------------------------
    print("=== PART A: GENERATOR & SSE PARSING BASICS ===")
    stages = ["Plan queries", "Fetch sources", "Stream brief"]
    # `list(...)` pulls every yielded value from the lazy generator into a concrete list
    print("Sync generator stages:", list(iter_research_stages(stages)))
    print("Parsed SSE:", parse_sse_line('data: {"type": "token", "text": "Use "}'))
    print("Done sentinel:", parse_sse_line("data: [DONE]"), "\n")

    # ------------------------------------------------------------------
    # PART B: Live Streaming Research Event Loop (Step 3 of Project)
    # ------------------------------------------------------------------
    print("=== PART B: STREAMING RESEARCH AGENT EVENTS ===")
    tokens: list[str] = []
    # `async for` awaits each next item from `stream_research_run(...)` until exhausted
    async for ev in stream_research_run("Concurrent API rate limiting"):
        if ev["event"] == "token":
            tokens.append(ev["text"])
        else:
            print(f"  [EVENT] {ev}")

    # `"".join(tokens)` glues all collected token chunks into one clean string
    print("Streamed final brief:", "".join(tokens))


async def interactive_sandbox() -> None:
    """Let the learner stream a custom research topic or test raw SSE lines."""
    print("\n--- INTERACTIVE SANDBOX (Lesson 15) ---")
    print("Enter a research topic to stream, or paste an SSE line starting with 'data:' ('q' to quit).")
    while True:
        try:
            raw = input("Topic or SSE line [Async queues]: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting sandbox.")
            break
        if raw.lower() == "q":
            print("Exiting sandbox.")
            break
        if raw.startswith("data:") or raw.startswith(":"):
            try:
                print("  Parsed SSE:", parse_sse_line(raw), "\n")
            except json.JSONDecodeError as exc:
                print(f"  Invalid JSON after 'data:': {exc}\n")
            continue
        topic = raw or "Async queues"
        tokens: list[str] = []
        async for ev in stream_research_run(topic):
            if ev["event"] == "token":
                tokens.append(ev["text"])
            else:
                print(f"  [EVENT] {ev}")
        print("  Brief:", "".join(tokens), "\n")


if __name__ == "__main__":
    asyncio.run(main())
    if (sys.stdin.isatty() and "--no-interactive" not in sys.argv) or "--interactive" in sys.argv:
        asyncio.run(interactive_sandbox())
