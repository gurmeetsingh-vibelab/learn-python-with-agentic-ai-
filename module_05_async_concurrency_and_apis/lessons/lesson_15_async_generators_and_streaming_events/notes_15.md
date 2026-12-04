# Lesson 15: Async Generators & Streaming Agent Events

---

## Glossary: Key Terms Used in This Lesson (With Explanations & Examples)

| Term | Plain-English Explanation | Concrete Example |
| :--- | :--- | :--- |
| **`yield`** | Pauses a generator function, hands back one value to the caller, and remembers all local variables so it can resume from that exact line next time. | `yield {"event": "token", "text": token}` |
| **Lazy Iteration (`next()` / `list()`)** | Computing items one by one only as requested instead of allocating the entire sequence in memory upfront. | `list(sync_step_numbers(3))` → `[1, 2, 3]` |
| **Async Generator (`async def` + `yield`)** | A function containing both `async def` and `yield` that can `await` I/O between yielded items. | `async def stream_tokens(text: str): ... yield word` |
| **`async for`** | Asynchronous loop construct (valid only inside `async def`) that awaits each item yielded by an async generator until the stream ends. | `async for ev in stream_agent_run(goal):` |
| **`AsyncIterator[T]`** | Type hint from `typing` representing a stream you iterate with `async for` that produces values of type `T`. | `async def stream_tokens(...) -> AsyncIterator[str]:` |
| **Async Comprehension** | Compact list-building syntax `[expr async for var in stream]` that collects every item from an async generator into a `list`. | `[tok async for tok in stream_tokens("a b")]` |
| **SSE (`data:` Prefix)** | **Server-Sent Events** text protocol used by LLM APIs over HTTP: meaningful JSON payloads arrive on lines beginning with `data:`. | `'data: {"type": "token", "text": "Hello"}'` |
| **`[DONE]` Sentinel & `: keep-alive`** | Non-JSON SSE lines that parsers must safely ignore: `: keep-alive` heartbeats, blank separator lines, and the `data: [DONE]` end-of-stream marker. | `if not payload or payload == "[DONE]": return None` |
| **Union Type (`dict[...] \| None`)** | Type annotation using `\|` ("or") meaning a function returns either a dictionary *or* `None` when a line has no event payload. | `def parse_sse_data(line: str) -> dict[str, object] \| None:` |
| **String Slicing (`s[len("data:"):]`)** | Extracts the substring starting right after the 5-character `"data:"` prefix (index `5` to the end), avoiding magic numbers. | `clean[len("data:"):].strip()` |
| **`.strip()` & `.startswith()`** | String methods that trim leading/trailing whitespace (`\n`, spaces) and test whether a line starts with an exact prefix. | `if not stripped.startswith("data:"): return None` |
| **`json.loads()`** | Parses a JSON-formatted string into native Python objects (`dict`, `list`, `str`, `int`). | `json.loads('{"token": "hi", "idx": 0}')` |
| **`if False: yield ""` Pattern** | Unreachable stub in an unimplemented `async def` generator so Python and type checkers still recognize it as an `AsyncIterator` before `raise NotImplementedError`. | `if False: yield ""` (removed when solving) |
| **`"".join(tokens)`** | Glues a list of string chunks into a single continuous string with no extra separator between chunks. | `"".join(["Increase ", "DB "])` → `"Increase DB "` |

---

## Part 1: Core Python — Every Concept & Syntax Used in Lesson 15

### 1.1 Synchronous Generators (`yield`) & Lazy Iteration
A normal function using `return [1, 2, 3]` must finish computing every element and allocate the full list before the caller receives anything.
A **generator function** uses **`yield`** to emit one item at a time and suspend its execution state until the next item is requested:

```python
def step_counter(limit: int):
    for i in range(1, limit + 1):
        yield i   # Pauses here, emits `i`, and remembers `i` for the next step

gen = step_counter(3)
print(next(gen))  # 1
print(next(gen))  # 2
print(next(gen))  # 3
# Or consume all remaining items at once: list(step_counter(3)) -> [1, 2, 3]
```

Looping with `for x in step_counter(3):` calls `next()` behind the scenes and stops cleanly when the generator reaches the end.

### 1.2 Async Generators (`async def` + `yield`), `AsyncIterator[T]`, and `async for`
When items arrive over an asynchronous network socket (such as LLM token chunks or live tool status events), combine `async def` with `yield`, annotate the return type with `AsyncIterator[T]`, and consume it using **`async for`**:

```python
import asyncio
from typing import AsyncIterator

async def stream_words(words: list[str]) -> AsyncIterator[str]:
    for word in words:
        await asyncio.sleep(0.02)  # Non-blocking wait between chunks
        yield word                 # Emits one word as soon as it arrives

async def demo() -> None:
    async for token in stream_words(["Agent", "is", "ready"]):
        print(token, end=" ", flush=True)
```

Notice that `-> AsyncIterator[str]` tells callers (and type checkers) two things:
1. You do **not** `await stream_words(...)` once to get a list—calling `stream_words(...)` returns an async iterator directly.
2. You iterate over it with **`async for token in stream_words(...):`**.

### 1.3 Async List Comprehensions (`[tok async for tok in ...]`)
Just like `[x for x in items]` builds a list from a regular loop, Python supports **async comprehensions** inside `async def` functions to collect an entire `AsyncIterator` into a list in one readable expression:

```python
collected = [tok async for tok in stream_tokens("Agent streaming works")]
# Result: ["Agent", "streaming", "works"]
```

You will see this exact expression in `exercise_15.py`'s self-check assertion!

### 1.4 The `if False: yield ""` Typing Pattern in Unimplemented Exercises
Look at lines 42–61 of `exercise_15.py`:
```python
async def stream_tokens(text: str) -> AsyncIterator[str]:
    if False:  # Keeps Python's async generator type hint happy before you implement it
        yield ""
    raise NotImplementedError("Implement stream_tokens()")
```
Why is that seemingly strange `if False: yield ""` there?
- Python decides at **compile time** whether an `async def` is a **coroutine** (returns a single value via `await fn()`) or an **async generator** (returns an `AsyncIterator` for `async for`) by scanning its body for the `yield` keyword.
- Without `yield` anywhere in the body, `async def stream_tokens(...) -> AsyncIterator[str]: raise NotImplementedError(...)` triggers a type-checker error AND makes `[tok async for tok in stream_tokens(...)]` fail with `TypeError: 'async for' requires an object with __aiter__ method, got coroutine` before `NotImplementedError` even runs cleanly as a generator!
- Putting `yield ""` inside `if False:` is never executed at runtime, yet tells Python *"this function is an async generator"* so calling it produces an async generator whose body raises `NotImplementedError` as soon as iteration starts. Once you add your real `yield word` loop, delete `if False: yield ""`.

### 1.5 Server-Sent Events (SSE) Protocol & String Parsing
Almost every LLM streaming HTTP API (OpenAI, Gemini, Anthropic, FastAPI `StreamingResponse`) sends chunks over a single long-lived HTTP response formatted as **Server-Sent Events (SSE)**:

```text
: keep-alive

data: {"type": "token", "text": "Restart "}

data: {"type": "token", "text": "worker."}

data: [DONE]
```

To parse one raw SSE line safely:
1. **Trim whitespace:** `clean = line.strip()` strips spaces and `\n`.
2. **Filter non-data lines:** `if not clean.startswith("data:"): return None` ignores empty separator lines (`""`) and `: keep-alive` comment lines.
3. **Slice past `"data:"`:** `payload = clean[len("data:"):].strip()` uses `len("data:")` (`5`) instead of a hardcoded magic number to extract everything after `"data:"` and trim any space after the colon.
4. **Check for empty payload or `[DONE]`:** `if not payload or payload == "[DONE]": return None`.
5. **Decode JSON:** `json.loads(payload)` turns the JSON string into a Python `dict`. (Notice `dict[str, str] | None` in `example_15.py` vs `dict[str, object] | None` in `exercise_15.py`, where `"idx": 0` has an `int` value—`object` covers any JSON value type.)

---

## Part 2: Agentic AI Concepts Explained Simply

### 2.1 Streaming UX & Perceived Latency
Suppose an enterprise multi-step agent spends:
- `1.5s` planning steps,
- `2.0s` running diagnostic tools, and
- `3.0s` generating a detailed final explanation.

If the backend waits until the entire `6.5s` run finishes and returns one JSON blob via `return`, the user stares at a blank spinner for 6.5 seconds and thinks the app crashed.

### 2.2 Typed Agent Event Streams (`thinking` -> `tool_start` -> `tool_result` -> `token` -> `done`)
By wrapping the agent loop in an async generator (`AsyncIterator[dict[str, str]]`) and streaming events over SSE, the UI updates continuously from millisecond 1:
1. `{"event": "thinking", ...}` -> UI shows *"Planning steps..."* immediately (`< 50ms`).
2. `{"event": "tool_start", "tool": "search_runbook"}` -> UI displays a live tool activity badge.
3. `{"event": "tool_result", ...}` -> Observability logs capture intermediate tool evidence as it happens.
4. `{"event": "token", "text": "..."}` -> Words appear token-by-token as the LLM generates them, while the client collects chunks into `tokens` and joins them with `"".join(tokens)`.
5. `{"event": "done", "status": "completed"}` -> Client closes the stream cleanly.

---

## Part 3: Line-by-Line Walkthrough of `example_15.py`

Open [example_15.py](example_15.py) and trace every section:

1. **Imports (Lines 13–15):**
   - `asyncio` for event loop and non-blocking sleeps; `json` for decoding SSE JSON strings; `AsyncIterator` from `typing` for annotating the async generator.
2. **Synchronous Generator (`sync_step_numbers`, Lines 18–22):**
   - Loops `1..limit` and `yield`s one integer per step.
3. **SSE Line Parser (`parse_sse_line`, Lines 25–40):**
   - Return type `dict[str, str] | None`.
   - Line 31: `stripped = line.strip()`.
   - Lines 32–34: Returns `None` if `stripped` does not start with `"data:"`.
   - Line 36: Slices past `"data:"` (`stripped[len("data:") :].strip()`).
   - Lines 37–39: Returns `None` for empty payloads or `"[DONE]"`.
   - Line 40: Returns `dict(json.loads(payload))`.
4. **Async Agent Event Stream (`stream_agent_run`, Lines 43–58):**
   - Annotated `-> AsyncIterator[dict[str, str]]`.
   - Yields `"thinking"`, sleeps `0.02s`, yields `"tool_start"`, sleeps `0.03s`, yields `"tool_result"`, loops through 5 token chunks (`await asyncio.sleep(0.01)` + `yield {"event": "token", "text": token}`), and finishes by yielding `"done"`.
5. **Part A & Part B in `main()` (Lines 61–85):**
   - Line 68: `list(sync_step_numbers(3))` materializes `[1, 2, 3]`.
   - Lines 69–70: Demonstrates `parse_sse_line` on a valid token line and on `"data: [DONE]"`.
   - Lines 76–85: Initializes `tokens: list[str] = []`, iterates `async for ev in stream_agent_run("Fix connection timeout"):`, appends `ev["text"]` for `"token"` events, prints all status/tool events immediately, and prints `"".join(tokens)` at the end.
6. **Entry Point (Lines 88–89):**
   - `if __name__ == "__main__": asyncio.run(main())`.

---

## Part 4: Step-by-Step Guide for `exercise_15.py`

Open [exercise_15.py](exercise_15.py) and complete the two functions while keeping signatures and `run_checks()` intact:

1. **`parse_sse_data(line: str) -> dict[str, object] | None` (Lines 20–39):**
   ```python
   clean = line.strip()
   if not clean.startswith("data:"):
       return None
   payload = clean[len("data:"):].strip()
   if not payload or payload == "[DONE]":
       return None
   return json.loads(payload)
   ```
   - Checks 1–2 (lines 67–71) verify `""`, `": keep-alive"`, and `"data: [DONE]"` all return `None`, while `'data: {"token": "hi", "idx": 0}'` returns `{"token": "hi", "idx": 0}`.

2. **`stream_tokens(text: str) -> AsyncIterator[str]` (Lines 42–61):**
   - Delete both the `if False: yield ""` stub and `raise NotImplementedError(...)`.
   - Split `text` on whitespace with `text.split()`, sleep briefly, and `yield` each word:
     ```python
     for word in text.split():
         await asyncio.sleep(0.005)
         yield word
     ```
   - Check 3 (lines 74–75) runs the async comprehension `[tok async for tok in stream_tokens("Agent streaming works")]` and asserts `["Agent", "streaming", "works"]`.

Run both files from the repository root:
```bash
python module_05_async_concurrency_and_apis/lessons/lesson_15_async_generators_and_streaming_events/example_15.py
python module_05_async_concurrency_and_apis/lessons/lesson_15_async_generators_and_streaming_events/exercise_15.py
```

---

## Common Pitfalls

1. **Using `for` instead of `async for` on an async generator:** Python raises `TypeError: 'async_generator' object is not iterable`. Always use `async for` (or `[x async for x in ...]`) inside an `async def`.
2. **Writing `return value` inside an `async def ... yield` generator:** Returning a non-`None` value from an async generator is a Python `SyntaxError` (`'return' with value in async generator`). Emit values with `yield` and use bare `return` only to stop early.
3. **Forgetting to skip `: keep-alive` comments or blank lines in SSE streams:** Real HTTP streams send blank lines between events and `: keep-alive` heartbeats; calling `json.loads()` without checking `.startswith("data:")` crashes with `JSONDecodeError`.
4. **Calling `await stream_tokens(...)` directly:** You do **not** `await` an async generator call to start iterating—pass `stream_tokens(...)` straight to `async for ... in stream_tokens(...):`.

### Quick Check Questions
1. How does `yield` differ from `return` when streaming agent events? *(Answer: `yield` emits one event and pauses execution so more events can follow; `return` ends the function immediately.)*
2. Why can't you use a regular `for x in stream:` loop on an `async def ... yield` function? *(Answer: An async generator pauses asynchronously with `await` between yields, so it requires `async for` inside an `async def`.)*
3. What three kinds of SSE lines must `parse_sse_data` ignore by returning `None`? *(Answer: Blank lines, comment lines starting with `:`, and the `data: [DONE]` end-of-stream sentinel—plus empty `data:` lines.)*
4. Why does `exercise_15.py` include `if False: yield ""` inside the unimplemented `stream_tokens` stub? *(Answer: Python and type checkers only classify an `async def` as an async generator if `yield` appears in its body; `if False:` satisfies that check without running at runtime.)*
5. What does `[tok async for tok in stream_tokens("Agent streaming works")]` do? *(Answer: It is an async list comprehension that awaits each yielded token from `stream_tokens` and collects them into a `list[str]`.)*
