# Lesson 13: `async`/`await`, Event Loops & Non-Blocking Tools

---

## Part 1: Core Python — Coroutines, the Event Loop & `asyncio.gather`

### 1.1 Blocking (Synchronous) vs. Non-Blocking (Asynchronous) Execution
Imagine a chef making soup and toast:
- **Synchronous:** Put soup on stove -> stand staring at pot for 10 minutes -> only *then* put bread in the toaster (total: 12 minutes).
- **Asynchronous (Cooperative Concurrency):** Put soup on stove -> while waiting for it to simmer, put bread in the toaster -> serve both together (total: 10 minutes)!

Python's `asyncio` works the exact same way for **I/O-bound work** (HTTP API calls, database queries, LLM requests, disk reads). While one task is waiting on network bytes, Python's **event loop** switches to another ready task on the same thread!

*(Note: `asyncio` speeds up **waiting** on I/O; for heavy CPU math like training a neural network, Python uses `multiprocessing` or C extensions.)*

### 1.2 Coroutine Functions (`async def`), `await`, and `asyncio.run`
```python
import asyncio

async def fetch_data(label: str, delay: float) -> str:
    print(f"Start {label}")
    await asyncio.sleep(delay)   # Voluntarily yields control while waiting!
    print(f"Done  {label}")
    return f"{label}:ok"

# Calling fetch_data("A", 0.1) does NOT run it—it creates a coroutine object!
# Start the event loop from normal Python using asyncio.run():
result = asyncio.run(fetch_data("A", 0.1))
```

### 1.3 Running Multiple Coroutines Concurrently (`asyncio.gather`)
Notice what happens if you `await` two calls sequentially vs. with `asyncio.gather()`:
```python
# SEQUENTIAL (slow: 0.1s + 0.1s = 0.2s):
r1 = await fetch_data("A", 0.1)
r2 = await fetch_data("B", 0.1)

# CONCURRENT (fast: ~0.1s total!):
r1, r2 = await asyncio.gather(
    fetch_data("A", 0.1),
    fetch_data("B", 0.1),
)
```
`asyncio.gather(*coros)` schedules all coroutines onto the event loop immediately and returns a list of results in the **same order** you passed them—even if `"B"` finishes before `"A"`.

### 1.4 Async Context Managers (`async with`)
Just like `with open(...)` cleans up files synchronously, `async with client:` handles asynchronous setup/cleanup (used by `httpx.AsyncClient()`, async DB pools, and `MCP` sessions!).

---

## Part 2: Why This Matters in Agentic AI

An enterprise agent often gathers 3–6 independent signals before reasoning:
- Search internal runbooks (`0.3s`)
- Query Prometheus metrics (`0.3s`)
- Fetch recent GitHub deployments (`0.3s`)
- Check customer tier in CRM (`0.3s`)

Running those sequentially adds `1.2s+` on every turn; fanning them out with `asyncio.gather` cuts tool wait time down to `~0.3s`! Modern frameworks (`LangGraph`, `FastAPI`, `PydanticAI`, `MCP Python SDK`) are all `async`-native for this reason.

---

## Part 3: Walkthrough of `example_13.py`

In [example_13.py](example_13.py):
1. **Part A (`Simple Async / Await Basics`):**
   - Awaits a single `greet_after_delay("Asha", 0.02)` coroutine.
   - Runs two greetings concurrently with `asyncio.gather(...)`.
2. **Part B (`Concurrent Agent Diagnostic Tools`):**
   - Defines `fetch_logs_async`, `fetch_deploys_async`, and `fetch_alerts_async`, each sleeping `0.08s`.
   - Uses `time.perf_counter()` (high-resolution monotonic clock ideal for benchmarking durations) before and after `await asyncio.gather(...)`, demonstrating all 3 complete in ~`0.08–0.10s` instead of `0.24s`!

---

## Part 4: Guide for `exercise_13.py`

In [exercise_13.py](exercise_13.py), implement two async functions:

1. **`async_lookup_service(service_name, delay=0.03)`**
   - `await asyncio.sleep(delay)`
   - Return `f"{service_name}:healthy"`.

2. **`gather_service_statuses(services)`**
   - Build a generator expression or list of coroutines: `[async_lookup_service(s) for s in services]`.
   - Pass unpacked coroutines with `*`: `results = await asyncio.gather(*(async_lookup_service(s) for s in services))` and `return list(results)`.
   - Notice the `run_checks()` timing assertion: 4 x `0.03s` calls must finish in `< 0.10s`, proving they truly ran concurrently!

Run both files:
```bash
python module_05_async_concurrency_and_apis/lessons/lesson_13_async_await_and_nonblocking_tools/example_13.py
python module_05_async_concurrency_and_apis/lessons/lesson_13_async_await_and_nonblocking_tools/exercise_13.py
```

---

## Common Pitfalls

1. **Calling `time.sleep(1)` inside an `async def`:** `time.sleep()` freezes the entire thread/event loop—zero other tasks can run! Always use `await asyncio.sleep(...)`.
2. **Forgetting `await`:** Writing `res = async_lookup_service("auth")` sets `res` to an unexecuted `<coroutine object>` instead of `"auth:healthy"`.
3. **Calling `asyncio.run()` inside an already-running async function:** Only call `asyncio.run()` once at the synchronous top level (`if __name__ == "__main__":`); inside `async def`, always use `await`.

### Quick Check Questions
1. Why is `await asyncio.sleep(0.1)` fundamentally different from `time.sleep(0.1)`? *(Answer: `await asyncio.sleep` yields control back to the event loop so other tasks run; `time.sleep` blocks the whole thread.)*
2. What does `asyncio.gather(coro_a, coro_b)` guarantee about the order of returned results? *(Answer: Results are returned in the exact input order `[result_a, result_b]`, regardless of which finished first.)*
3. When does `asyncio` NOT speed up code? *(Answer: Pure CPU-heavy computation with no I/O waiting.)*
