"""Lesson 15 Exercise: Parse SSE Chunks & Stream Tokens Asynchronously.

WHAT WE ARE BUILDING:
1. `parse_sse_data(line)`: A Server-Sent Events parser returning a decoded `dict` for
   valid `data: {...}` lines and `None` for blank lines, `: keep-alive`, or `data: [DONE]`.
2. `stream_tokens(text)`: An async generator (`async def` + `yield`) that yields each
   whitespace-separated word from `text` with a small non-blocking delay.

WHY IT MATTERS:
- Real LLM streaming APIs (OpenAI, Gemini, Anthropic, FastAPI SSE) send raw text lines
  over HTTP where heartbeats, blank lines, and `[DONE]` markers must be filtered safely.

HOW IT WORKS:
- `parse_sse_data` uses `.strip()`, `.startswith("data:")`, `[len("data:"):].strip()`,
  and `json.loads(payload)`.
- `stream_tokens` uses `if False: yield ""` ONLY as an unreachable compile-time stub so
  Python recognizes it as an async generator before you replace it with `yield word`.
- `run_checks()` verifies `stream_tokens` via the async comprehension
  `[tok async for tok in stream_tokens("Agent streaming works")]`.

How to solve:
1. Replace `raise NotImplementedError(...)` inside each function with your implementation
   (`NotImplementedError` is Python's standard placeholder error for unfinished tasks).
   In `stream_tokens`, also delete the `if False: yield ""` stub once you add your own `yield`.
2. Run this file to verify your code against the built-in `assert` self-checks:
       python module_05_async_concurrency_and_apis/lessons/lesson_15_async_generators_and_streaming_events/exercise_15.py
"""

import asyncio
import json
from typing import AsyncIterator


def parse_sse_data(line: str) -> dict[str, object] | None:
    """Parse an SSE 'data: {...}' line into a dict, returning None for comments, blanks, or '[DONE]'.

    Return type `dict[str, object] | None` allows JSON values of any type (e.g. `"hi"` or `0`).

    Worked Examples:
    - `parse_sse_data("")` -> `None` (blank line ignored)
    - `parse_sse_data(": keep-alive")` -> `None` (SSE comment ignored)
    - `parse_sse_data("data: [DONE]")` -> `None` (end-of-stream sentinel ignored)
    - `parse_sse_data('data: {"token": "hi", "idx": 0}')` -> `{"token": "hi", "idx": 0}`

    Step-by-step hints:
    1. `clean = line.strip()`
    2. If `not clean.startswith("data:")`: `return None`.
    3. Extract `payload = clean[len("data:"):].strip()` (slices past `"data:"`).
    4. If `not payload or payload == "[DONE]"`: `return None`.
    5. Return `json.loads(payload)`.
    """
    # TODO: Implement parse_sse_data
    raise NotImplementedError("Implement parse_sse_data()")


async def stream_tokens(text: str) -> AsyncIterator[str]:
    """Yield each whitespace-separated word from `text` asynchronously.

    Worked Example:
    - Input: `"Agent streaming works"`
    - Consumed via `[tok async for tok in stream_tokens("Agent streaming works")]`
    - Expected output: `["Agent", "streaming", "works"]`

    Step-by-step hints:
    1. Loop `for word in text.split():` (splits on spaces/newlines).
    2. Inside the loop, `await asyncio.sleep(0.005)` and then `yield word`.
    3. Remove the unreachable `if False: yield ""` stub and `raise NotImplementedError(...)`.
       (Why was `if False: yield ""` here? Python treats an `async def` as an async
       generator ONLY if `yield` appears in its body—so that stub keeps the
       `-> AsyncIterator[str]` signature valid before you implement the loop!)
    """
    # TODO: Loop over `text.split()`, `await asyncio.sleep(0.005)`, and `yield word`
    if False:  # Keeps Python's async generator type hint happy before you implement it
        yield ""
    raise NotImplementedError("Implement stream_tokens()")


async def run_checks() -> None:
    """Self-test checks: do not modify these assertions."""
    # Check 1: Non-data lines and end-of-stream marker must return None
    assert parse_sse_data("") is None
    assert parse_sse_data(": keep-alive") is None
    assert parse_sse_data("data: [DONE]") is None
    # Check 2: Valid JSON payload after `data:` is decoded into a Python dict
    assert parse_sse_data('data: {"token": "hi", "idx": 0}') == {"token": "hi", "idx": 0}

    # Check 3: Async list comprehension `[tok async for tok in ...]` collects all yielded tokens
    collected = [tok async for tok in stream_tokens("Agent streaming works")]
    assert collected == ["Agent", "streaming", "works"]
    print("All Lesson 15 checks passed!")


if __name__ == "__main__":
    asyncio.run(run_checks())
