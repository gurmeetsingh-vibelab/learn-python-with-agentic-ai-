# Lesson 15: Core Python — Async Generators & Streaming Agent Events

---

## Part 1: Core Python — Generators (`yield`) & Async Generators (`async for`)

### Regular Generators vs. Lists
A function using `return [1, 2, 3]` builds the **entire list** before handing anything back.
A **generator** uses **`yield`** to produce values **one at a time**, as they become ready:

```python
def count_up(n: int):
    for i in range(1, n + 1):
        yield i

for number in count_up(3):
    print(number)  # Prints 1, then 2, then 3
```

### Async Generators (`async def` + `yield` + `async for`)
Combine `async def` with `yield` when items arrive asynchronously over time (such as chunks from an HTTP stream or Server-Sent Events / **SSE**):

```python
async def stream_words(words: list[str]):
    for word in words:
        await asyncio.sleep(0.02)
        yield word

async for chunk in stream_words(["Agent", "ready", "!"]):
    print(chunk)
```

### Parsing Server-Sent Events (SSE)
Real LLM streaming APIs (OpenAI, Gemini, Anthropic) send HTTP lines formatted like:
`data: {"type": "token", "text": "Hello"}`
followed by `data: [DONE]` when finished. Stripping `"data: "` and calling `json.loads(...)` parses each streamed event cleanly.

---

## Part 2: Why This Matters in Agentic AI

An agent taking 4 tool calls + final synthesis might run for 10 seconds total. Without streaming, the user stares at a blank spinner for 10 seconds!
With **async event streaming**:
- Step 1 yields `{"event": "status", "detail": "Searching runbooks..."}`
- Step 2 yields `{"event": "tool_done", "tool": "search_kb"}`
- Step 3 yields `{"event": "token", "text": "Restart "}` ... token by token!
- Step 4 yields `{"event": "done"}`

That powers every modern chat UI and FastAPI SSE endpoint.

---

## Part 3: Walkthrough of `example_15.py`

In [example_15.py](example_15.py):
1. **Part A (Simple Basics):** Demonstrates a synchronous `yield` generator and a basic `async for` countdown stream.
2. **Part B (Streaming Agent Events & SSE Parsing):**
   - `parse_sse_line(line)` extracts JSON dictionaries from `"data: {...}"` strings and ignores `"[DONE]"` or empty keepalive lines.
   - `stream_agent_run(goal)` yields live structured events (`thinking`, `tool_start`, `tool_result`, `token`, `done`) consumed with `async for event in stream_agent_run(...)`.

---

## Part 4: Guide for `exercise_15.py`

Open [exercise_15.py](exercise_15.py) and implement:
1. `parse_sse_data(line)`:
   - Strip whitespace. If it does not start with `"data:"`, return `None`.
   - Slice/remove `"data:"` and strip again. If the remainder is `""` or `"[DONE]"`, return `None`.
   - Otherwise parse and return `json.loads(payload)`.
2. `stream_tokens(text)`:
   - Split `text` into words (`text.split()`), `await asyncio.sleep(0.005)` before each word, and `yield` each word one by one.

Run `example_15.py` and `exercise_15.py`:
```bash
python module_05_async_concurrency_and_apis/lessons/lesson_15_async_generators_and_streaming_events/example_15.py
python module_05_async_concurrency_and_apis/lessons/lesson_15_async_generators_and_streaming_events/exercise_15.py
```

---

## Common Pitfalls

1. **Using regular `for` instead of `async for` on an async generator:** Raises `TypeError: 'async_generator' object is not iterable`.
2. **Mixing `return value` inside a generator with `yield`:** In an async generator, `return x` with a value is a `SyntaxError` in Python! Use `yield` for all emitted events and bare `return` to stop early.

### Quick Check Questions
1. How does `yield` differ from `return` when streaming LLM responses?
2. What keyword loop consumes an `async def ... yield` generator?
3. What does `data: [DONE]` signal in an SSE stream?
