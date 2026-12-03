"""Lesson 15 Exercise: Parse SSE Chunks & Stream Tokens Asynchronously.

Goal:
Practice writing an SSE parser and an `async def ... yield` generator consumed via `async for`.

How to solve:
1. Complete `parse_sse_data` and `stream_tokens`.
2. Run this file to verify:
       python module_05_async_concurrency_and_apis/lessons/lesson_15_async_generators_and_streaming_events/exercise_15.py
"""

import asyncio
import json
from typing import AsyncIterator


def parse_sse_data(line: str) -> dict[str, object] | None:
    """Parse an SSE 'data: {...}' line into a dict, returning None for comments, blanks, or '[DONE]'.

    Step-by-step hints:
    1. `clean = line.strip()`
    2. If not `clean.startswith("data:")`: return `None`.
    3. `payload = clean[len("data:"):].strip()`
    4. If `not payload` or `payload == "[DONE]"`: return `None`.
    5. Return `json.loads(payload)`.
    """
    # TODO: Implement parse_sse_data
    raise NotImplementedError("Implement parse_sse_data()")


async def stream_tokens(text: str) -> AsyncIterator[str]:
    """Yield each whitespace-separated word from `text` asynchronously."""
    # TODO: Loop over `text.split()`, `await asyncio.sleep(0.005)`, and `yield word`
    if False:  # Keeps Python's async generator type hint happy before you implement it
        yield ""
    raise NotImplementedError("Implement stream_tokens()")


async def run_checks() -> None:
    """Self-test checks: do not modify these assertions."""
    assert parse_sse_data("") is None
    assert parse_sse_data(": keep-alive") is None
    assert parse_sse_data("data: [DONE]") is None
    assert parse_sse_data('data: {"token": "hi", "idx": 0}') == {"token": "hi", "idx": 0}

    collected = [tok async for tok in stream_tokens("Agent streaming works")]
    assert collected == ["Agent", "streaming", "works"]
    print("All Lesson 15 checks passed!")


if __name__ == "__main__":
    asyncio.run(run_checks())
