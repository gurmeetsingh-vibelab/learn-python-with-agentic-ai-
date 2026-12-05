"""Lesson 15 Exercise: Parse SSE Chunks & Stream Tokens Asynchronously.

THE BIG PICTURE:
- Module 05 builds the Concurrent Research Agent (`project_concurrent_research_agent`),
  which queries multiple external sources in parallel, respects API rate limits, and
  streams live progress events to the user.
- This exercise is Step 3 of 3: parsing Server-Sent Events (SSE) payloads and streaming
  tokens asynchronously with `async def ... yield`.

THE PROBLEM WE ARE SOLVING:
- Real LLM streaming APIs (OpenAI, Gemini, Anthropic, FastAPI SSE) send raw text lines
  over HTTP where heartbeats, blank lines, and `[DONE]` markers must be filtered safely
  before yielding live tokens to the user.

HOW IT WORKS:
- `parse_sse_data` uses `.strip()`, `.startswith("data:")`, `[len("data:"):].strip()`,
  and `json.loads(payload)`.
- `stream_tokens` uses `if False: yield ""` ONLY as an unreachable compile-time stub so
  Python recognizes it as an async generator before you replace it with `yield word`.
- `run_checks()` verifies `stream_tokens` via `[tok async for tok in stream_tokens(...)]`.

How to solve:
1. Replace `raise NotImplementedError(...)` inside each function with your implementation.
   In `stream_tokens`, also delete the `if False: yield ""` stub once you add your own `yield`.
2. Run this file to verify your code against the built-in self-checks:
       python module_05_async_concurrency_and_apis/lessons/lesson_15_async_generators_and_streaming_events/exercise_15.py
"""

import asyncio
import json
import sys
from typing import AsyncIterator


def parse_sse_data(line: str) -> dict[str, object] | None:
    """Parse an SSE 'data: {...}' line into a dict, returning None for comments, blanks, or '[DONE]'.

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
    """
    # TODO: Loop over `text.split()`, `await asyncio.sleep(0.005)`, and `yield word`
    if False:  # Keeps Python's async generator type hint happy before you implement it
        yield ""
    raise NotImplementedError("Implement stream_tokens()")


async def run_checks() -> bool:
    """Self-test checks: print [PASS]/[FAIL]/[TODO] and return True if all pass."""
    try:
        assert parse_sse_data("") is None, "Blank line should return None"
        assert parse_sse_data(": keep-alive") is None, "Comment line should return None"
        assert parse_sse_data("data: [DONE]") is None, "[DONE] sentinel should return None"
        print("[PASS] Check 1: parse_sse_data ignored blank, comment, and [DONE] lines")

        parsed = parse_sse_data('data: {"token": "hi", "idx": 0}')
        assert parsed == {"token": "hi", "idx": 0}, f"Unexpected parsed SSE: {parsed!r}"
        print("[PASS] Check 2: parse_sse_data decoded valid JSON payload")

        collected = [tok async for tok in stream_tokens("Agent streaming works")]
        assert collected == ["Agent", "streaming", "works"], f"Unexpected tokens: {collected!r}"
        print("[PASS] Check 3: stream_tokens yielded ['Agent', 'streaming', 'works']")
        return True
    except NotImplementedError as exc:
        print(f"[TODO] {exc}")
        print("Hint: Complete the TODOs in parse_sse_data() and stream_tokens(), then re-run.")
        return False
    except AssertionError as exc:
        print(f"[FAIL] {exc}")
        return False


async def live_demo() -> None:
    """Short Live Scenario Demo using the learner's completed functions."""
    print("\n--- LIVE SCENARIO DEMO: SSE Parsing & Live Token Stream ---")
    raw_lines = [": keep-alive", 'data: {"token": "Research"}', 'data: {"token": "ready"}', "data: [DONE]"]
    parsed = [item for line in raw_lines if (item := parse_sse_data(line)) is not None]
    print("  Parsed SSE events:", parsed)
    print("  Streaming tokens:", end=" ")
    async for word in stream_tokens("Concurrent research brief complete"):
        print(word, end=" ", flush=True)
    print()


async def interactive_playground() -> None:
    """Interactive playground to test SSE lines or stream custom text."""
    print("\n--- INTERACTIVE PLAYGROUND (Lesson 15) ---")
    print("Enter text to stream word-by-word, or an SSE line starting with 'data:' ('q' to quit).")
    while True:
        try:
            raw = input("Text or SSE line [Streaming works live]: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting playground.")
            break
        if raw.lower() == "q":
            print("Exiting playground.")
            break
        if raw.startswith("data:") or raw.startswith(":"):
            try:
                print("  Parsed SSE:", parse_sse_data(raw), "\n")
            except json.JSONDecodeError as exc:
                print(f"  Invalid JSON after 'data:': {exc}\n")
            continue
        text = raw or "Streaming works live"
        tokens = [tok async for tok in stream_tokens(text)]
        print("  Streamed tokens:", tokens, "\n")


async def main() -> None:
    if not await run_checks():
        sys.exit(1)
    await live_demo()
    if (sys.stdin.isatty() and "--no-interactive" not in sys.argv) or "--interactive" in sys.argv:
        await interactive_playground()


if __name__ == "__main__":
    asyncio.run(main())
