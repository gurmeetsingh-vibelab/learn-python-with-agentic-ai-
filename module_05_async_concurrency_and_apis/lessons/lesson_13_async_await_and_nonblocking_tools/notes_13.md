# Lesson 13: Core Python — `async`/`await`, Event Loops & Non-Blocking Tools

---

## Part 1: Core Python — `async`/`await` & the Event Loop

### Synchronous vs. Asynchronous Code
Normally, Python runs **synchronously** (one step waits for the previous one to finish). Imagine ordering coffee and standing frozen at the counter until the beans are ground and brewed before taking the next customer's order.

With **asynchronous I/O (`asyncio`)**, while one task is waiting on network/API data, Python switches to another waiting task using an **event loop**:

```python
import asyncio

async def say_hello() -> str:
    await asyncio.sleep(0.1)  # Yields control while waiting (non-blocking!)
    return "Hello from async Python!"

result = asyncio.run(say_hello())
print(result)
```

Key syntax pieces:
- `async def my_func():` defines a **coroutine function**. Calling `my_func()` does NOT run it immediately—it returns a coroutine object.
- `await my_func()` pauses the current coroutine until `my_func()` finishes, letting the event loop run other tasks in the meantime.
- `asyncio.run(...)` starts the event loop from normal synchronous Python (usually once in `main()`).
- **`asyncio.gather(coro1, coro2)`** runs multiple coroutines concurrently and returns their results as a list in the same order!

---

## Part 2: Why This Matters in Agentic AI

An agent often needs to gather evidence from several independent sources on the same turn—for example:
1. Check service logs (`0.4s` network wait)
2. Check deployment history (`0.4s` network wait)
3. Check open incident tickets (`0.4s` network wait)

- **Synchronous tool calls:** `0.4 + 0.4 + 0.4 = 1.2s`
- **Concurrent async tool calls (`asyncio.gather`):** `~0.4s` total!

As agents scale to 5–10 tool calls or subagents, non-blocking `async` tools are essential for low-latency UX.

---

## Part 3: Walkthrough of `example_13.py`

In [example_13.py](example_13.py):
1. **Part A (Simple Basics):** Runs two simple `async def` coroutines sequentially vs. concurrently with `asyncio.gather()`.
2. **Part B (Concurrent Agent Tool Calls):**
   - Defines three async tool functions (`fetch_logs_async`, `fetch_deploys_async`, `fetch_alerts_async`), each simulating network I/O with `asyncio.sleep(0.08)`.
   - Measures wall-clock time using `time.perf_counter()` to prove all three finish in ~`0.08s` instead of `0.24s`.

---

## Part 4: Guide for `exercise_13.py`

Open [exercise_13.py](exercise_13.py) and implement two async functions:
1. `async_lookup_service(service_name, delay=0.02)`:
   - `await asyncio.sleep(delay)`
   - Return `f"{service_name}:healthy"`.
2. `gather_service_statuses(services)`:
   - Call `async_lookup_service(svc)` for every `svc` in `services` concurrently using `await asyncio.gather(...)`.
   - Return the list of status strings.

Run `example_13.py` and `exercise_13.py`:
```bash
python module_05_async_concurrency_and_apis/lessons/lesson_13_async_await_and_nonblocking_tools/example_13.py
python module_05_async_concurrency_and_apis/lessons/lesson_13_async_await_and_nonblocking_tools/exercise_13.py
```

---

## Common Pitfalls

1. **Forgetting `await`:** Calling `async_lookup_service("auth")` without `await` creates an unexecuted coroutine object (and triggers a `RuntimeWarning: coroutine was never awaited`).
2. **Using `time.sleep()` inside an `async def`:** `time.sleep()` freezes the entire event loop so NO other coroutine can run! Always use `await asyncio.sleep(...)` in async code.

### Quick Check Questions
1. What does `await` actually allow the Python event loop to do while waiting?
2. Why does `time.sleep(1)` inside an `async def` break concurrency?
3. What is `asyncio.gather()` used for?
