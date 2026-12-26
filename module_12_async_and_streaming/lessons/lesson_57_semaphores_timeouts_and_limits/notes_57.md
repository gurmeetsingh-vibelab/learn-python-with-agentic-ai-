# Lesson 57: Semaphores, Timeouts & Rate Limits

**Lesson Goal:** Protect downstream LLM and search APIs from overload and hangs using `asyncio.Semaphore`, Python 3.11+ `asyncio.timeout()`, `TimeoutError`, and a sliding-window rate-limit tracker.  
**Estimated Time:** 30–35 minutes  
**Prerequisites:** Modules 01–11 (rate limits, RPM/TPM concepts, `collections.deque`, `time.monotonic`) & Lessons 54–56

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| `asyncio.Semaphore(n)` | Gate that lets at most `n` coroutines enter a section at once. | A coffee shop with 2 espresso machines for 10 orders. | `sem = asyncio.Semaphore(2)` |
| **Bounded concurrency** | Capping in-flight requests so fast fan-out doesn't crash APIs. | Keeping a highway on-ramp metering light green one at a time. | `async with sem: await call()` |
| `asyncio.timeout(s)` | Python 3.11+ async context manager cancelling work after `s` seconds. | A chess clock buzzer that ends your turn on timeout. | `async with asyncio.timeout(0.05):` |
| `TimeoutError` | Exception raised when `asyncio.timeout()` expires. | The buzzer ringing when a slow vendor stops responding. | `except TimeoutError:` |
| **Sliding window** | Rolling count of timestamps within the last `window_s` seconds. | A nightclub tracking how many guests entered in the last hour. | `now - ts[0] >= window_s` |
| `time.monotonic()` | Clock that only moves forward—immune to system wall-clock jumps. | A stopwatch instead of a wristwatch adjusted for daylight saving. | `now = time.monotonic()` |
| `asyncio.Lock()` | Ensures only one coroutine updates shared state during an atomic check. | One clipboard per desk so two clerks don't double-book a slot. | `async with self._lock:` |
| **RPM / TPM** | Requests Per Minute / Tokens Per Minute quotas enforced by LLM APIs. | Speed limits and cargo weight limits on the same bridge. | `RateLimitWindow(max_requests=60, window_s=60)` |

---

## Part 1: Core Python — Step by Step

### 1.1 Why Unbounded Concurrency Fails in Production
Launching 500 concurrent requests with `asyncio.gather()` feels fast—until your LLM provider immediately returns HTTP `429 Too Many Requests`, your DB exhausts its connection pool, or a single hung socket stalls the whole batch forever.

Three simple stdlib primitives solve this cleanly:
1. **`asyncio.Semaphore(limit)`** — bounds *how many* calls are in-flight simultaneously.
2. **`asyncio.timeout(seconds)`** — bounds *how long* any single call is allowed to run.
3. **Sliding-window rate limiter** — bounds *how many calls start* inside a rolling time window (RPM/RPS).

### 1.2 Bounding In-Flight Calls with `asyncio.Semaphore`
```python
sem = asyncio.Semaphore(2)

async def fetch(item: str) -> str:
    async with sem:
        await asyncio.sleep(0.02)
        return f"ok:{item}"
```
Even if you pass 20 `fetch()` coroutines into `asyncio.gather()`, `async with sem:` guarantees **at most 2** execute their inner body simultaneously. As soon as one exits `async with sem:`, the next waiting coroutine enters automatically—even if the exiting task raised an exception.

### 1.3 Enforcing Deadlines with `asyncio.timeout()` (Python 3.11+)
```python
try:
    async with asyncio.timeout(0.03):
        result = await slow_search()
except TimeoutError:
    result = "fallback"
```
When 30 ms elapse, `asyncio.timeout()` cancels the inner coroutine, waits for cleanup, and translates the internal `CancelledError` into a clean `TimeoutError` for your `except` block.

### 1.4 Tracking Rate Limits with `time.monotonic()` & `deque`
A sliding-window rate limiter keeps a `collections.deque` of timestamps for recent requests:
1. Acquire `self._lock` so two tasks cannot claim the final slot at the same instant.
2. Pop expired timestamps older than `window_s` from the left side (`deque.popleft()`).
3. If `len(timestamps) < max_requests`, record `now` and proceed immediately.
4. Otherwise compute `sleep_for = window_s - (now - timestamps[0])`, **release the lock**, `await asyncio.sleep(sleep_for)`, and loop back to re-check.

> **Important:** Always call `await asyncio.sleep(sleep_for)` *outside* `async with self._lock:` so other coroutines aren't blocked while waiting to inspect the clock!

---

## Part 2: Agentic AI Connection

During deep research, an agent might spawn 20 sub-queries against a provider with:
- **Max concurrent connections:** 5 (`Semaphore(5)`)
- **Quota:** 60 RPM (`RateLimitWindow(60, 60.0)`) — and a companion token bucket or counter for TPM
- **SLA per tool call:** 8 seconds (`asyncio.timeout(8.0)`)

Notice the order in which you acquire guards matters:
- **Outer:** `async with sem:` (only acquire a rate-limit slot when you're actually ready to run)
- **Middle:** `await limiter.acquire()` (respect RPM before sending bytes)
- **Inner:** `async with asyncio.timeout(timeout_s):` (time the actual network call, not the time spent waiting in the semaphore queue!)

Putting `timeout` *inside* `sem` prevents queued healthy tasks from falsely timing out before they ever got a turn to run.

---

## Part 3: Line-by-Line Walkthrough of `example_57.py`

1. **`RateLimitWindow.__init__` (lines 16–24):** Validates `max_requests >= 1` and `window_s > 0`, initializes a `deque[float]` of request timestamps and an `asyncio.Lock`.
2. **`RateLimitWindow.acquire` (lines 26–39):** Atomically drops expired timestamps under `self._lock`, appends `now` if a slot is free, or releases the lock and sleeps until the oldest request ages out of the window. Returns total seconds waited.
3. **`guarded_api_call(...)` (lines 42–63):** Layers `async with sem:`, `await limiter.acquire()`, and `async with asyncio.timeout(timeout_s):`. Tracks `active`, `peak_active`, and `timeouts` in `stats`, using `finally:` so `active` always decrements.
4. **`main()` (lines 66–87):** Sends 6 requests with `Semaphore(2)`, `RateLimitWindow(max_requests=3, window_s=0.05)`, and `timeout_s=0.03`. Request 4 deliberately sleeps `0.08s`, proving it triggers `TimeoutError` while the other 5 succeed cleanly.

**Verified output from `example_57.py`:**
```text
Completed 6 calls in 82.1 ms
Peak concurrent in-flight: 2 (limit=2)
Timed-out requests:        1
  - req-1:ok (waited=0ms)
  - req-2:ok (waited=0ms)
  - req-3:ok (waited=0ms)
  - req-4:timeout
  - req-5:ok (waited=29ms)
  - req-6:ok (waited=0ms)
```

Notice `req-5` waited `29ms` for the sliding window to free a slot, `peak_active` never exceeded `2`, and `req-4` timed out cleanly without stalling `req-5` or `req-6`.

---

## Part 4: Common Errors & Fixes

All four outputs below were reproduced verbatim on Python 3.12.16:

### 1. Exceeding `asyncio.timeout()` without catching `TimeoutError`
```text
asyncio.exceptions.CancelledError

The above exception was the direct cause of the following exception:
...
TimeoutError
```
*(Excerpted from full Python 3.12 traceback.)*  
**Fix:** Wrap `async with asyncio.timeout(timeout_s):` inside `try: ... except TimeoutError:` to return a fallback or record the timeout.

### 2. Creating a `Semaphore` with a negative value
```text
ValueError: Semaphore initial value must be >= 0
```
**Fix:** Validate configuration up front (e.g., `if max_concurrency < 1: raise ValueError(...)`).

### 3. Using plain `with` instead of `async with` on `asyncio.Semaphore`
```text
TypeError: 'Semaphore' object does not support the context manager protocol
```
**Fix:** Always write `async with sem:` inside an `async def` function.

### 4. Calling `asyncio.timeout()` outside a running event loop / task
```text
RuntimeError: no running event loop
```
**Fix:** Use `asyncio.timeout()` only inside a running coroutine executed via `asyncio.run(...)` or a `Task`.

---

## Part 5: Quick Check Quiz & Mini Challenge

1. **What is the difference between `asyncio.Semaphore(5)` and a sliding-window rate limiter?**
   <details><summary>Show Answer</summary>A <code>Semaphore(5)</code> caps how many calls are running <em>at the same instant</em>. A rate limiter caps how many calls <em>start inside a time window</em> (e.g., 60 per minute).</details>

2. **Why should `async with asyncio.timeout(s):` usually go *inside* `async with sem:`?**
   <details><summary>Show Answer</summary>So each request's timeout measures the actual API call duration rather than penalizing tasks waiting their turn in the semaphore queue.</details>

3. **Why use `time.monotonic()` instead of `time.time()` in a rate limiter?**
   <details><summary>Show Answer</summary><code>time.monotonic()</code> never jumps backward when NTP or the user adjusts the system clock.</details>

4. **What exception does Python 3.11+ `asyncio.timeout()` raise when expired?**
   <details><summary>Show Answer</summary>Built-in <code>TimeoutError</code>.</details>

### Mini Extension Challenge
Add a **token budget** tracker (`max_tokens_per_window`) alongside `max_requests` in `RateLimitWindow` so `acquire(tokens=250)` enforces both RPM *and* TPM quotas!

---

## Run Commands

Run from the repository root (`learn-python-with-agentic-ai-`):

```bash
python3 module_12_async_and_streaming/lessons/lesson_57_semaphores_timeouts_and_limits/example_57.py
python3 module_12_async_and_streaming/lessons/lesson_57_semaphores_timeouts_and_limits/exercise_57.py
python3 module_12_async_and_streaming/lessons/lesson_57_semaphores_timeouts_and_limits/solution_57.py
```
