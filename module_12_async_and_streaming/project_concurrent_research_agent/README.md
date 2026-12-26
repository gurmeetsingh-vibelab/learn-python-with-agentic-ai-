# Project: Concurrent Deep-Research Agent with Streaming

A zero-dependency Python 3.11+ agent that ties together every concept from **Module 12**: async/await, async context managers, `asyncio.TaskGroup`, `asyncio.Semaphore`, `asyncio.timeout()`, sliding-window rate limiting, async generators, and Server-Sent Events (SSE) helpers.

## Architecture

```mermaid
flowchart TD
    Caller["Caller (async for event)"] --> Stream["stream_research(topic, sources)"]
    Stream --> Session["async with ResearchClientSession"]
    Session --> TG["asyncio.TaskGroup"]
    TG --> W1["Worker: web_search"]
    TG --> W2["Worker: docs_index"]
    TG --> W3["Worker: slow_archive"]
    W1 & W2 & W3 --> Guards["Semaphore + SlidingWindowLimiter + asyncio.timeout"]
    Guards --> Queue["asyncio.Queue (live events)"]
    Queue --> Caller
    TG --> Synth["Stream synthesis tokens + done event"]
    Synth --> Caller
```

## Key Features

- **Bounded Concurrency:** `asyncio.Semaphore(max_concurrency)` prevents overwhelming downstream APIs.
- **Rate-Limit Window:** `SlidingWindowLimiter` enforces `rate_limit_max_requests` per `rate_limit_window_s` using `time.monotonic()` and `asyncio.Lock`.
- **Per-Tool Timeouts:** `async with asyncio.timeout(per_tool_timeout_s):` isolates slow sources without stalling siblings.
- **Two Structured Modes:**
  - `stream_research()` / `run_research()` isolate per-tool timeouts and exceptions so partial results still synthesize cleanly.
  - `run_strict_research()` uses fail-fast `asyncio.TaskGroup` cancellation and raises `ExceptionGroup` (handleable with `except*`).
- **Guaranteed Cleanup:** `ResearchClientSession` implements `__aenter__` and `__aexit__` so resources close on both normal completion and errors.
- **Live Streaming & SSE Helpers:** Emits typed `ResearchEvent` objects (`tool_start`, `tool_end`, `tool_timeout`, `tool_error`, `token`, `done`) with `format_sse()` / `parse_sse_line()` helpers.
- **Offline Testability:** `ResearchTool` `Protocol` allows injecting deterministic fakes in `unittest.IsolatedAsyncioTestCase`.

## Configuration Options (`ConcurrentResearchAgent`)

| Parameter | Default | Purpose |
| :--- | :---: | :--- |
| `max_concurrency` | `3` | Maximum in-flight tool calls allowed by `asyncio.Semaphore` |
| `per_tool_timeout_s` | `0.05` | Timeout enforced per tool call via `asyncio.timeout()` |
| `rate_limit_max_requests` | `6` | Maximum requests allowed inside the rolling time window |
| `rate_limit_window_s` | `0.05` | Rolling window duration in seconds |
| `token_delay_s` | `0.005` | Tiny delay between streamed synthesis tokens |
| `tool` | `SimulatedResearchTool()` | Injectable async tool implementation matching `ResearchTool` |

## Run & Test Commands

Run from the repository root (`learn-python-with-agentic-ai-`):

```bash
python3 module_12_async_and_streaming/project_concurrent_research_agent/research_agent.py
python3 -m unittest discover -s module_12_async_and_streaming/project_concurrent_research_agent -p "test_*.py" -v
```
