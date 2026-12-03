# Lesson 15: Async Generators & Streaming Agent Events

---

## Part 1: Core Python — Generators (`yield`), `async for`, and SSE Parsing

### 1.1 Synchronous Generators (`yield`) & Lazy Iteration
A function with `return [1, 2, 3]` computes every single element and allocates the whole list before returning anything.
A **generator function** uses **`yield`** to pause and hand back one item at a time—resuming right from that exact line when the caller asks for the next item:

```python
def step_counter(limit: int):
    for i in range(1, limit + 1):
        yield i   # Pauses here, emits `i`, and remembers `i` for the next step!

gen = step_counter(3)
print(next(gen))  # 1
print(next(gen))  # 2
print(next(gen))  # 3
```
Looping with `for x in step_counter(3):` calls `next()` automatically until the generator finishes.

### 1.2 Async Generators (`async def` + `yield`) & `async for`
When items arrive asynchronously over time (for example, streamed tokens from an LLM HTTP socket or completed background tool tasks), combine `async def` with `yield`, and consume it using **`async for`**:

```python
import asyncio
from typing import AsyncIterator

async def stream_words(words: list[str]) -> AsyncIterator[str]:
    for word in words:
        await asyncio.sleep(0.02)
        yield word

async def demo() -> None:
    async for token in stream_words(["Agent", "is", "ready"]):
        print(token, end=" ", flush=True)
```

### 1.3 Server-Sent Events (SSE) Protocol Format
Almost every LLM streaming API (OpenAI, Gemini, Anthropic, FastAPI `StreamingResponse`) streams text lines over HTTP using **Server-Sent Events (SSE)**:
```text
: keep-alive

data: {"type": "token", "text": "Restart "}

data: {"type": "token", "text": "worker."}

data: [DONE]
```
Notice how an SSE parser handles each line:
- Blank lines and `:` comment lines (`: keep-alive`) are ignored (`return None`).
- Lines starting with `data:` have the `"data:"` prefix stripped (`line[len("data:"):].strip()`).
- `[DONE]` signals end-of-stream (`return None`).
- Everything else is parsed via `json.loads(...)`.

---

## Part 2: Why This Matters in Agentic AI

An enterprise multi-step agent might spend 1.5s planning, 2s running tools, and 3s generating a final answer. If the backend waits until the entire run finishes before returning anything, the UI looks frozen for 6.5 seconds!

Streaming **typed agent events** via an async generator transforms UX and debuggability:
1. `{"event": "thinking", ...}` -> UI shows *"Planning steps..."* immediately (`< 50ms`).
2. `{"event": "tool_start", "tool": "search_runbook"}` -> UI shows live tool progress!
3. `{"event": "tool_result", ...}` -> Observability UI logs intermediate evidence.
4. `{"event": "token", "text": "..."}` -> Words appear live as they stream.
5. `{"event": "done"}` -> Client closes the stream cleanly.

---

## Part 3: Walkthrough of `example_15.py`

In [example_15.py](example_15.py):
1. **Part A (`Simple Generator & SSE Parsing Basics`):**
   - Converts `sync_step_numbers(3)` into `[1, 2, 3]` with `list(...)`.
   - Parses `'data: {"type": "token", "text": "Hello"}'` into a `dict`, and confirms `'data: [DONE]'` returns `None`.
2. **Part B (`Streaming Agent Events`):**
   - `stream_agent_run(goal)` yields `"thinking"`, `"tool_start"`, `"tool_result"`, 5 `"token"` chunks, and `"done"`.
   - `main()` consumes the stream with `async for ev in stream_agent_run(...)`, printing status events immediately while assembling token chunks into the final sentence `"".join(tokens)`.

---

## Part 4: Guide for `exercise_15.py`

In [exercise_15.py](exercise_15.py), implement two functions:

1. **`parse_sse_data(line)`**
   - Strip whitespace: `clean = line.strip()`.
   - Return `None` if `not clean.startswith("data:")`.
   - Extract `payload = clean[len("data:"):].strip()`.
   - Return `None` if `not payload` or `payload == "[DONE]"`.
   - Return `json.loads(payload)`.

2. **`stream_tokens(text)`**
   - Split `text.split()` into words.
   - For each word: `await asyncio.sleep(0.005)` and `yield word`.
   - *(Note: Remove the placeholder `if False: yield ""` and `raise NotImplementedError(...)` lines when you write your loop!)*

Run both files:
```bash
python module_05_async_concurrency_and_apis/lessons/lesson_15_async_generators_and_streaming_events/example_15.py
python module_05_async_concurrency_and_apis/lessons/lesson_15_async_generators_and_streaming_events/exercise_15.py
```

---

## Common Pitfalls

1. **Using `for` instead of `async for` on an async generator:** Python raises `TypeError: 'async_generator' object is not iterable`.
2. **Writing `return value` inside an `async def ... yield` generator:** In Python, returning a non-`None` value inside a generator with `yield` is a `SyntaxError` (`'return' with value in async generator`). Always emit values with `yield` and use bare `return` only to stop early.
3. **Forgetting to ignore `: keep-alive` or blank lines in SSE streams:** Real HTTP streams send empty lines between events and `: ping` comments; trying `json.loads` on them crashes without prefix filtering.

### Quick Check Questions
1. How does `yield` differ from `return` when streaming tokens? *(Answer: `yield` emits one item and pauses so the function can continue emitting more; `return` terminates the function.)*
2. Why can't you use a normal `for x in stream:` loop on an `async def ... yield` function? *(Answer: It yields asynchronously and requires `async for` inside an `async def`.)*
3. What two non-JSON lines commonly appear in SSE streams that parsers must ignore? *(Answer: Blank/comment lines starting with `:` and the `data: [DONE]` sentinel.)*
