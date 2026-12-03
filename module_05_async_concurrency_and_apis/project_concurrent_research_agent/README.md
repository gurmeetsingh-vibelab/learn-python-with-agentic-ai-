# Module 05 Project: Concurrent Deep-Research Agent

## Goal
Build an async Deep-Research Agent that handles real-world concurrency cleanly:
1. **Parallel Sub-Query Fan-Out (`asyncio.TaskGroup`):** Queries multiple knowledge sources concurrently instead of sequentially.
2. **Rate-Limit Protection (`asyncio.Semaphore`):** Guarantees no more than `max_concurrency` sources execute at the same instant.
3. **Timeout Isolation (`asyncio.timeout`):** One slow/hung source times out cleanly without aborting healthy sources.
4. **Live Progress Streaming (`async def ... yield` + `async for`):** Streams status events (`plan`, `source_result`, `summary`, `done`) and deduplicates findings.
5. **Async Unit Tests (`unittest.IsolatedAsyncioTestCase`):** Verifies concurrency caps, speedup, timeout isolation, and event streaming.

## Run the Project
```bash
python module_05_async_concurrency_and_apis/project_concurrent_research_agent/research_agent.py
```

## Run the Tests
```bash
python -m unittest discover -s module_05_async_concurrency_and_apis/project_concurrent_research_agent -p "test_*.py" -v
```
