# Module 05: Asyncio, HTTP APIs & Concurrent Tool Execution

**Level:** Intermediate -> Advanced  
**Prerequisites:** Modules 01–04  
**Zero external packages required** (pure Python `asyncio` standard library)

## What You Will Learn

Real AI agents spend most of their runtime **waiting on I/O**—LLM API calls, database queries, and web/MCP tool requests. Running 5 tool calls one-by-one wastes seconds on every turn. This module teaches modern concurrent Python:

1. **`async`/`await`, Event Loops & Non-Blocking Tools** ([Lesson 13](lessons/lesson_13_async_await_and_nonblocking_tools/notes_13.md))
   - Understanding coroutines, `asyncio.run()`, and why `await asyncio.sleep()` differs from blocking `time.sleep()`.
2. **`TaskGroup`, Semaphores, Timeouts & Rate Limits** ([Lesson 14](lessons/lesson_14_taskgroup_semaphores_and_rate_limits/notes_14.md))
   - Running multiple tools concurrently with `asyncio.TaskGroup`, capping concurrency with `asyncio.Semaphore`, and protecting turns with `asyncio.timeout()`.
3. **Async Generators & Streaming Agent Events** ([Lesson 15](lessons/lesson_15_async_generators_and_streaming_events/notes_15.md))
   - Streaming live tokens, tool progress, and SSE payloads using `async def` + `yield` and `async for`.

## Module Project

- **[Concurrent Deep-Research Agent](project_concurrent_research_agent/README.md)**
  - Build an async research agent that fans out sub-queries in parallel under a strict concurrency semaphore and per-source timeout, streams live progress events, and synthesizes a deduplicated research brief.
