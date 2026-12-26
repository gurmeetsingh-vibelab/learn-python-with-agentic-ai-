# Module 12 — Async Concurrency & Streaming

Welcome to **Module 12**, the final module of Phase 3 (Modern Typed Python, APIs & Concurrency). Now that you know how to design typed tools and talk to LLM HTTP APIs, you will make your agents **fast, resilient, bounded, and live-streaming** using Python's built-in `asyncio` library—with zero external dependencies.

---

## Learning Goals

By the end of this module, you will be able to:

1. Distinguish I/O-bound vs. CPU-bound workloads and write `async def` / `await` coroutines executed via `asyncio.run()`.
2. Build leak-free async tool clients using `__aenter__` / `__aexit__`, `async with`, and `@asynccontextmanager`.
3. Fan out across independent research tools using `asyncio.create_task()`, `asyncio.gather(..., return_exceptions=True)`, and Python 3.11+ `asyncio.TaskGroup` with `except*` and `ExceptionGroup`.
4. Protect downstream APIs from overload and hangs using `asyncio.Semaphore`, `asyncio.timeout()`, and a sliding-window rate limiter.
5. Stream live progress and LLM tokens using async generators (`async def` + `yield`), `async for`, Server-Sent Events (SSE) parsing, and typed stream events.

---

## Prerequisites

- **Modules 01–11** completed (variables, collections, functions, error handling, `unittest`, dataclasses, type hints, `Protocol`, `Literal`, generators, HTTP status codes, and RPM/TPM rate-limit concepts).
- **Python Version:** Python **3.11+** required (`asyncio.TaskGroup`, `asyncio.timeout()`, and `except*` syntax). Verified on Python 3.12.16.
- **Zero Dependencies:** 100% Python standard library. Simulated sleeps are tiny (`0.01–0.05s`) so every example and test finishes in under 1 second.

---

## Lessons

| Lesson | Folder | Core Python Concepts | Agentic AI Tie-In |
| :---: | :--- | :--- | :--- |
| **54** | [`lessons/lesson_54_sync_vs_async_and_event_loops`](lessons/lesson_54_sync_vs_async_and_event_loops/notes_54.md) | I/O-bound vs. CPU-bound, `async def`, `await`, coroutine objects, `asyncio.run()`, `asyncio.sleep()` vs. `time.sleep()` | Why sequential tool calls feel sluggish & how async fixes it |
| **55** | [`lessons/lesson_55_async_context_managers_and_tools`](lessons/lesson_55_async_context_managers_and_tools/notes_55.md) | `__aenter__`/`__aexit__`, `async with`, `@asynccontextmanager`, guaranteed cleanup | Async search, database, and HTTP tool clients |
| **56** | [`lessons/lesson_56_gather_and_taskgroup`](lessons/lesson_56_gather_and_taskgroup/notes_56.md) | `asyncio.create_task()`, `asyncio.gather(..., return_exceptions=True)`, `asyncio.TaskGroup`, `ExceptionGroup`, `except*` | Parallel fan-out across 5 research tools with partial-failure resilience |
| **57** | [`lessons/lesson_57_semaphores_timeouts_and_limits`](lessons/lesson_57_semaphores_timeouts_and_limits/notes_57.md) | `asyncio.Semaphore`, `asyncio.timeout()`, `TimeoutError`, sliding-window rate limiter | Respecting API RPM/TPM quotas during deep research |
| **58** | [`lessons/lesson_58_async_generators_and_sse_streaming`](lessons/lesson_58_async_generators_and_sse_streaming/notes_58.md) | Async generators (`async def` + `yield`), `async for`, SSE parsing (`data:`, `[DONE]`), typed events | Streaming tokens & live tool progress to CLI/web UIs |

---

## Module Project

- **[`project_concurrent_research_agent/`](project_concurrent_research_agent/README.md)** — *Concurrent Deep-Research Agent with Streaming*
  - Combines `ResearchClientSession` (`async with`), `asyncio.TaskGroup`, `asyncio.Semaphore`, `SlidingWindowLimiter`, `asyncio.timeout()`, live `asyncio.Queue` event streaming, and SSE serialization helpers.
  - Includes an 8-test `unittest.IsolatedAsyncioTestCase` suite verifying happy path, concurrency cap, timeout/error isolation, streaming lifecycle order, sliding-window waits, strict `TaskGroup` sibling cancellation + session cleanup, SSE round-trip, and config validation.

---

## Run Commands

Run these from the repository root (`learn-python-with-agentic-ai-`):

### Lesson 54 — Sync vs. Async & Event Loops
```bash
python3 module_12_async_and_streaming/lessons/lesson_54_sync_vs_async_and_event_loops/example_54.py
python3 module_12_async_and_streaming/lessons/lesson_54_sync_vs_async_and_event_loops/exercise_54.py
python3 module_12_async_and_streaming/lessons/lesson_54_sync_vs_async_and_event_loops/solution_54.py
```

### Lesson 55 — Async Context Managers & Non-Blocking Tools
```bash
python3 module_12_async_and_streaming/lessons/lesson_55_async_context_managers_and_tools/example_55.py
python3 module_12_async_and_streaming/lessons/lesson_55_async_context_managers_and_tools/exercise_55.py
python3 module_12_async_and_streaming/lessons/lesson_55_async_context_managers_and_tools/solution_55.py
```

### Lesson 56 — `asyncio.gather` & `TaskGroup`
```bash
python3 module_12_async_and_streaming/lessons/lesson_56_gather_and_taskgroup/example_56.py
python3 module_12_async_and_streaming/lessons/lesson_56_gather_and_taskgroup/exercise_56.py
python3 module_12_async_and_streaming/lessons/lesson_56_gather_and_taskgroup/solution_56.py
```

### Lesson 57 — Semaphores, Timeouts & Rate Limits
```bash
python3 module_12_async_and_streaming/lessons/lesson_57_semaphores_timeouts_and_limits/example_57.py
python3 module_12_async_and_streaming/lessons/lesson_57_semaphores_timeouts_and_limits/exercise_57.py
python3 module_12_async_and_streaming/lessons/lesson_57_semaphores_timeouts_and_limits/solution_57.py
```

### Lesson 58 — Async Generators & SSE Streaming
```bash
python3 module_12_async_and_streaming/lessons/lesson_58_async_generators_and_sse_streaming/example_58.py
python3 module_12_async_and_streaming/lessons/lesson_58_async_generators_and_sse_streaming/exercise_58.py
python3 module_12_async_and_streaming/lessons/lesson_58_async_generators_and_sse_streaming/solution_58.py
```

### Module Project — Concurrent Deep-Research Agent with Streaming
```bash
python3 module_12_async_and_streaming/project_concurrent_research_agent/research_agent.py
python3 -m unittest discover -s module_12_async_and_streaming/project_concurrent_research_agent -p "test_*.py" -v
```
