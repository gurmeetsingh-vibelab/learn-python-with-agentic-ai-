# Lesson 58: Async Generators & SSE Streaming

**Lesson Goal:** Build non-blocking streaming pipelines using async generators (`async def` + `yield`), consume them with `async for`, parse Server-Sent Events (`data: {...}`, `[DONE]`), and emit typed agent progress events.  
**Estimated Time:** 30–35 minutes  
**Prerequisites:** Modules 01–11 (generators, `yield`, `json`, `@dataclass(frozen=True)`, `Literal`) & Lessons 54–57

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| **Async generator** | An `async def` function containing `yield` that produces values over time. | A sushi conveyor belt delivering plates as the chef finishes each one. | `async def stream(): yield tok` |
| `async for` | Loops over an async generator or async iterator, awaiting each item. | Picking plates off the conveyor belt as they arrive. | `async for ev in stream():` |
| `AsyncIterator[T]` | Type hint describing an async stream yielding items of type `T`. | A label promising "this belt delivers `StreamEvent` items." | `-> AsyncIterator[StreamEvent]` |
| **SSE (Server-Sent Events)** | Simple UTF-8 text streaming format over HTTP used by most LLM APIs. | Live ticker lines pushed down a wire one update at a time. | `data: {"text": "Hi"}\n\n` |
| `data: {...}` | Standard SSE payload line carrying JSON chunk data. | One labeled postcard containing a piece of the reply. | `line[5:].strip()` |
| `data: [DONE]` | Common sentinel line signaling the end of an LLM SSE stream. | The caboose car showing the train is finished. | `if payload == "[DONE]": return` |
| `: keep-alive` | SSE comment line (starts with `:`) used to keep proxies open. | A friendly "still here!" tap on the microphone. | `if line.startswith(":"): continue` |
| **Typed stream event** | Frozen dataclass with a `Literal` event kind and payload dict. | Standardized colored envelopes (`token`, `tool_start`, `done`). | `StreamEvent(kind="token", data=...)` |

---

## Part 1: Core Python — Step by Step

### 1.1 Writing an Async Generator (`async def` + `yield`)
In Lesson 49 you learned regular generators (`def` + `yield`). Adding `async` lets you `await` network I/O between every yielded chunk:

```python
import asyncio
from collections.abc import AsyncIterator

async def count_tokens(words: list[str]) -> AsyncIterator[str]:
    for word in words:
        await asyncio.sleep(0.01)
        yield word

async def main() -> None:
    async for tok in count_tokens(["Agents", "stream", "live"]):
        print(tok)

asyncio.run(main())
```

**Exact output:**
```text
Agents
stream
live
```

Each item prints the moment it is produced—you never buffer the whole answer in memory before showing progress to the user.

### 1.2 Async Comprehensions
Just like regular list comprehensions, Python supports `async for` inside `[...]` inside an `async def`:

```python
events = [ev async for ev in count_tokens(["a", "b"])]
```

### 1.3 Parsing Server-Sent Events (SSE)
OpenAI-compatible and many other LLM streaming APIs send lines formatted like:

```text
: keep-alive ping

data: {"type": "token", "text": "Hello "}
data: {"type": "token", "text": "world!"}
data: [DONE]
```

To parse one line safely:
1. `.strip()` whitespace.
2. Skip blank lines (`""`) and comments starting with `":"`.
3. Skip lines that don't start with `"data:"`.
4. Extract `payload = line[5:].strip()`.
5. Check `if payload == "[DONE]":` **before** calling `json.loads(payload)`!
6. Otherwise parse `json.loads(payload)` and verify it is a `dict`.

### 1.4 Typed Agent Events (`token`, `tool_start`, `tool_end`, `done`)
Instead of yielding raw strings, real agent UIs emit structured immutable events:

```python
EventKind = Literal["token", "tool_start", "tool_end", "done"]

@dataclass(frozen=True)
class StreamEvent:
    kind: EventKind
    data: dict[str, object]
```

Your CLI renderer, web UI WebSocket, and unit tests all consume the exact same clean event contract.

---

## Part 2: Agentic AI Connection

Waiting 8 seconds for a blank screen feels broken—even if the answer is brilliant. Streaming typed events changes the user experience completely:

- **t = 50 ms:** `[TOOL START] search_docs` (user immediately sees activity)
- **t = 420 ms:** `[TOOL END] search_docs (hits=2)` (user sees progress)
- **t = 550 ms:** `[TOKEN] 'Async '` (time-to-first-token feels instant!)
- **t = 900 ms:** `[DONE] status=complete`

Because `stream_agent_events()` is an async generator, the caller can stop early (`break`) whenever a user clicks "Stop generating," and downstream iteration halts immediately.

---

## Part 3: Line-by-Line Walkthrough of `example_58.py`

1. **`StreamEvent` (lines 18–23):** Frozen dataclass pairing `kind: Literal["token", "tool_start", "tool_end", "done"]` with a `data: dict[str, object]` payload.
2. **`parse_sse_line(...)` (lines 26–39):** Ignores blanks, `:` comments, and non-`data:` lines; returns `"DONE"` on `[DONE]`; otherwise parses JSON and validates it is a `dict`.
3. **`fake_sse_transport(...)` (lines 42–46):** Async generator mimicking chunk-by-chunk HTTP arrival using `await asyncio.sleep(delay_s)` before each `yield line`.
4. **`stream_agent_events(...)` (lines 49–60):** Reads raw lines via `async for`, ignores `None`, yields a final `StreamEvent(kind="done", ...)` and `return`s immediately on `"DONE"` (so trailing lines are ignored), and wraps valid JSON chunks into `StreamEvent`.
5. **`main()` (lines 63–90):** Feeds a realistic SSE transcript including a keep-alive comment, blank line, tool lifecycle events, 3 tokens, `data: [DONE]`, and a trailing chunk after `[DONE]`. Renders each event and prints the assembled final string.

**Verified output from `example_58.py`:**
```text
[TOOL START] search_docs
[TOOL END]   search_docs (hits=2)
[TOKEN]      'Async '
[TOKEN]      'streams '
[TOKEN]      'stay responsive.'
[DONE]       status=complete

Final assembled text: 'Async streams stay responsive.'
```

Notice `"IGNORED AFTER DONE"` never appeared because `stream_agent_events()` executed `return` as soon as it encountered `"DONE"`.

---

## Part 4: Common Errors & Fixes

All four outputs below were reproduced verbatim on Python 3.12.16:

### 1. Using plain `for` on an async generator
```text
TypeError: 'async_generator' object is not iterable
```
**Fix:** Use `async for item in gen():` inside an `async def` function.

### 2. Using `async for` outside an `async def`
```text
  File "<string>", line 1
SyntaxError: 'async for' outside async function
```
**Fix:** Move the `async for` loop inside an `async def` function and run it with `asyncio.run(...)`.

### 3. Calling `await gen()` on an async generator
```text
TypeError: object async_generator can't be used in 'await' expression
```
**Fix:** Do not `await` an async generator directly—iterate over it with `async for item in gen():`.

### 4. Calling `json.loads()` before checking `[DONE]`
```text
json.decoder.JSONDecodeError: Expecting value: line 1 column 2 (char 1)
```
**Fix:** Always check `if payload == "[DONE]": return "DONE"` *before* passing `payload` to `json.loads()`.

---

## Part 5: Quick Check Quiz & Mini Challenge

1. **What turns an `async def` function into an async generator?**
   <details><summary>Show Answer</summary>Using the <code>yield</code> keyword inside the <code>async def</code> body.</details>

2. **Why must you check `payload == "[DONE]"` before calling `json.loads(payload)`?**
   <details><summary>Show Answer</summary><code>[DONE]</code> is a plain text sentinel, not valid JSON, so <code>json.loads("[DONE]")</code> raises <code>JSONDecodeError</code>.</details>

3. **How should an SSE parser handle lines starting with `:` (like `: keep-alive`)?**
   <details><summary>Show Answer</summary>Skip them—lines starting with <code>:</code> are SSE comments used to prevent idle connection timeouts.</details>

4. **Can you write `await my_async_gen()` to get its first item?**
   <details><summary>Show Answer</summary>No—use <code>async for item in my_async_gen():</code> or <code>await anext(my_async_gen())</code>.</details>

### Mini Extension Challenge
Add a `"metric"` event kind (e.g., `data: {"type": "metric", "tokens": 5}`) to `example_58.py` and render total token count when the `"done"` event arrives.

---

## Run Commands

Run from the repository root (`learn-python-with-agentic-ai-`):

```bash
python3 module_12_async_and_streaming/lessons/lesson_58_async_generators_and_sse_streaming/example_58.py
python3 module_12_async_and_streaming/lessons/lesson_58_async_generators_and_sse_streaming/exercise_58.py
python3 module_12_async_and_streaming/lessons/lesson_58_async_generators_and_sse_streaming/solution_58.py
```
