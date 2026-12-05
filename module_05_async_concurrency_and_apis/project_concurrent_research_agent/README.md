# Module 05 Project: Concurrent Deep-Research Agent

---

## Problem Statement & What We Are Building

Modern AI research agents rarely query just one document—they fan out sub-queries across arXiv, engineering blogs, internal knowledge bases, and live APIs simultaneously. Doing that naively with sequential `await` is too slow, while unbounded `asyncio.gather()` triggers `429 Too Many Requests` rate limits and crashes or stalls when one mirror hangs.

In this project, you build and inspect a production-pattern **Concurrent Deep-Research Agent** (`research_agent.py`) that combines all three Module 05 pillars:
1. **Structured Fan-Out (`asyncio.TaskGroup`):** Launches one worker per `ResearchSource` with zero leaked background tasks.
2. **Rate-Limit Protection (`asyncio.Semaphore`):** Caps simultaneous active source queries at `max_concurrency`.
3. **Per-Source Fault & Timeout Isolation (`asyncio.timeout`):** Catches `TimeoutError` and unexpected errors *inside* each worker so one slow mirror never aborts healthy sibling sources.
4. **Live Streaming (`async def ... yield` + `asyncio.Queue`):** Streams `plan`, `source_result`, and `done` events in real time as each source finishes, then deduplicates findings into a final research brief.

---

## Architecture

```text
                        topic + list[ResearchSource]
                                     │
                                     ▼
                    stream_deep_research() [async generator]
                      │   yield {"event": "plan", ...}
                      │
                      ▼
               asyncio.TaskGroup()
         ┌────────────┼────────────┬────────────┐
         ▼            ▼            ▼            ▼
     worker(s1)   worker(s2)   worker(s3)   worker(s4)
         │            │            │            │
         └────────────┴─────┬──────┴────────────┘
                            ▼
                 asyncio.Semaphore(max_concurrency)
                            │
                            ▼
                 asyncio.timeout(timeout_s)
                  ├─ ok      -> {"status": "ok", ...}
                  ├─ timeout -> {"status": "timeout", ...}
                  └─ error   -> {"status": "error", ...}
                            │
                            ▼
                  asyncio.Queue -> queue.get()
                      │   yield {"event": "source_result", **result}
                      ▼
                  yield {"event": "done", "topic": topic}
                            │
                            ▼
              run_research_brief() -> deduplicated brief
```

---

## Concurrency, Timeout & Streaming Mechanics

- **Semaphore Placement (`async with sem:`):** One `asyncio.Semaphore(max_concurrency)` is created once in `stream_deep_research` and shared across all workers. Because `asyncio.timeout(timeout_s)` sits *inside* `async with sem:`, each source's timeout clock starts only after it acquires a concurrency slot—not while waiting in the queue.
- **Fault Isolation (`try / except` inside `query_source_isolated`):** Catching `TimeoutError` and `Exception` inside each worker converts failures into structured `{"status": "timeout" | "error"}` payloads instead of letting an exception escape into `TaskGroup` (which would cancel all healthy sibling tasks).
- **Real-Time Streaming via `asyncio.Queue`:** Rather than waiting for the slowest task before emitting anything, each `worker` puts its result onto `queue` as soon as it finishes, and `stream_deep_research` pulls `for _ in sources: result = await queue.get()` to `yield` each `source_result` event immediately.
- **Deterministic Deduplication (`run_research_brief`):** Consumes `stream_deep_research` with `async for`, tracks `seen_findings: set[str]` to filter duplicate content, and separates `findings` from `failed_sources`.

---

## Expected Outcome (Sample Output)

Running `research_agent.py` streams events as sources complete (note that completion order depends on each source's delay, with `slow_mirror` timing out at `0.07s`):

```text
=== STREAMING CONCURRENT DEEP RESEARCH ===
  {'event': 'plan', 'topic': 'Enterprise Agent Architecture', 'source_count': 4, 'max_concurrency': 2}
  {'event': 'source_result', 'source': 'arxiv', 'status': 'ok', 'content': '[arxiv] (Enterprise Agent Architecture) MCP decouples tool servers from agent state graphs.'}
  {'event': 'source_result', 'source': 'eng_blog', 'status': 'ok', 'content': '[eng_blog] (Enterprise Agent Architecture) Use trajectory evals + LLM-as-judge for CI.'}
  {'event': 'source_result', 'source': 'internal_kb', 'status': 'ok', 'content': '[internal_kb] (Enterprise Agent Architecture) Use SQLite checkpoints for HITL resume.'}
  {'event': 'source_result', 'source': 'slow_mirror', 'status': 'timeout', 'content': 'Timed out after 0.07s'}
  {'event': 'done', 'topic': 'Enterprise Agent Architecture'}

=== FINAL SYNTHESIZED BRIEF ===
Findings: 3
Failed/Timed-out: ['slow_mirror:timeout']
```

---

## How to Run & Verify

1. **Run the Concurrent Deep-Research Agent demo:**
   ```bash
   python module_05_async_concurrency_and_apis/project_concurrent_research_agent/research_agent.py
   ```
2. **Run the async unit test suite (`unittest.IsolatedAsyncioTestCase`):**
   ```bash
   python -m unittest discover -s module_05_async_concurrency_and_apis/project_concurrent_research_agent -p "test_*.py" -v
   ```
   All 3 tests (`test_respects_semaphore_concurrency_cap`, `test_timeout_isolated_from_healthy_sources`, `test_deduplicates_identical_findings_and_streams_plan_and_done`) should pass.

---

## Extension Challenges

1. **Per-Source Retry with Exponential Backoff:** Add a `retries: int = 1` parameter to `query_source_isolated` so transient `TimeoutError`s retry once with `await asyncio.sleep(0.02 * attempt)` before returning `"timeout"`.
2. **Global Research Budget:** Wrap the `TaskGroup` in an outer `asyncio.timeout(total_budget_s)` that emits a partial `"budget_exceeded"` event instead of waiting indefinitely if many sources stall.
3. **Real HTTP Fetcher:** Implement a custom `SourceFetcher` using `httpx.AsyncClient` or `aiohttp` and pass it via `fetcher=...` to `run_research_brief` without changing any orchestration code.
