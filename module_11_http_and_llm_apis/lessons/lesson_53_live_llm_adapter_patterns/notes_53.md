# Lesson 53: Live LLM Adapter Patterns

**Lesson Goal:** Normalize OpenAI-, Gemini-, and Anthropic-shaped JSON envelopes (including tool-call payloads and token counts) into a single frozen `LLMResponse` dataclass behind a `Protocol` adapter so your agent can swap simulated mock servers and live LLM APIs cleanly.  
**Estimated Time:** 30 minutes  
**Prerequisites:** Modules 01–10 & Lessons 50–52 (dataclasses, `frozen=True`, `Protocol`, `Literal`, `json`, HTTP clients)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| **Adapter pattern** | Thin wrapper translating different external formats into one shared internal format. | A universal travel power plug letting every laptop fit one wall socket. | `response = adapter.normalize(raw)` |
| **Envelope** | Provider-specific outer JSON structure wrapping text, tool calls, and token usage. | Different courier boxes (yellow, brown, white) each holding the same book. | `raw["choices"][0]["message"]` |
| `LLMResponse` | Single frozen dataclass returned by every adapter so agent code never cares which vendor answered. | A standard receipt layout used by every store in a mall. | `LLMResponse(provider="openai", ...)` |
| `ToolCall` | Provider-independent dataclass storing `call_id`, tool `name`, and parsed `arguments` dict. | A standardized kitchen order ticket regardless of who took the order. | `ToolCall("call_1", "get_status", {...})` |
| `Protocol` | Structural interface stating which attributes/methods an adapter must provide. | A job checklist: anyone who can do all listed tasks qualifies. | `class LLMProviderAdapter(Protocol):` |
| **JSON-string args** | Some APIs (OpenAI) return tool arguments as a JSON *string*, not a dict. | Packing an instruction card inside a sealed string envelope. | `json.loads('{"service": "billing"}')` |
| `httpx` *(optional)* | Popular third-party Python HTTP client with async support & connection pooling (not imported here). | Upgrading from a reliable bicycle (`urllib`) to an electric commuter bike. | `httpx.post(url, json=..., timeout=10)` |

---

## Part 1: Core Python — Step by Step

### 1.1 Comparing the 3 Major LLM JSON Envelopes

| Concept | OpenAI shape | Gemini shape | Anthropic shape |
| :--- | :--- | :--- | :--- |
| **Text content** | `choices[0].message.content` | `candidates[0].content.parts[].text` | `content[type="text"].text` |
| **Tool calls** | `choices[0].message.tool_calls[]` | `candidates[0].content.parts[].functionCall` | `content[type="tool_use"]` |
| **Tool arguments** | `function.arguments` (**JSON string!**) | `functionCall.args` (dict) | `input` (dict) |
| **Usage tokens** | `usage.prompt_tokens` / `completion_tokens` | `usageMetadata.promptTokenCount` / `candidatesTokenCount` | `usage.input_tokens` / `output_tokens` |
| **Model field** | `model` | `modelVersion` | `model` |

### 1.2 Normalizing Tool Arguments Safely
Because OpenAI encodes `arguments` as a JSON string while Gemini and Anthropic send dicts, normalize both in one small helper:

```python
import json

def parse_json_args(raw_args: object) -> dict[str, object]:
    if isinstance(raw_args, dict):
        return dict(raw_args)
    if isinstance(raw_args, str):
        parsed = json.loads(raw_args)
        if not isinstance(parsed, dict):
            raise ValueError(f"Expected dict, got {type(parsed).__name__}")
        return parsed
    raise ValueError(f"Unsupported type: {type(raw_args).__name__}")
```

### 1.3 Frozen Dataclasses for Predictable Agent Contracts
Using `@dataclass(frozen=True)` for `ToolCall` and `LLMResponse` plus `tuple[ToolCall, ...]` prevents downstream code from mutating a provider response mid-turn. Notice how `str(message.get("content") or "")` safely turns OpenAI's `"content": null` into `""` instead of the string `"None"`!

### 1.4 Optional Comparison: stdlib `urllib.request` vs. `httpx` *(no import needed)*
In this course, every lesson stays **100% stdlib** so zero installs are required. In real production apps (and Module 12's optional bridge), engineers often upgrade the *transport* layer—never the *adapter* layer—to `httpx`:

| Feature | `urllib.request` (stdlib) | `httpx` *(optional enterprise dep)* |
| :--- | :--- | :--- |
| Installation | Built into Python 3.12 | `pip install httpx` (listed in `pyproject.toml`) |
| JSON POST syntax | `json.dumps(d).encode("utf-8")` + headers | `httpx.post(url, json=d, timeout=10.0)` |
| Connection pooling | New TCP connection per request by default | Built-in pool via `httpx.Client()` |
| Async & HTTP/2 | Sync only | Native `async with httpx.AsyncClient()` |
| SSE token streaming | Manual line parsing | `with client.stream(...) as r:` |

Because your adapters (`OpenAIAdapter`, `GeminiAdapter`, `AnthropicAdapter`) operate on plain decoded dicts, swapping `urllib.request` for `httpx` changes **only** the HTTP transport function!

```python
# Reference only — NOT imported or required in Module 11:
# import httpx
# resp = httpx.post(url, json=payload, headers=headers, timeout=10.0)
# resp.raise_for_status()
# llm_response = adapter.normalize(resp.json())
```

---

## Part 2: Agentic AI Connection

When vendor-specific keys leak into your agent loop, switching from OpenAI to Gemini (or running offline against your local mock server!) forces edits across dozens of files. With an adapter layer:

```python
def handle_agent_turn(adapter: LLMProviderAdapter, raw_payload: dict[str, object]) -> str:
    response = adapter.normalize(raw_payload)
    if response.tool_calls:
        first = response.tool_calls[0]
        return f"[{response.provider}/{response.model}] call tool {first.name}({first.arguments})"
    return f"[{response.provider}/{response.model}] reply: {response.text!r}"
```

One function handles **every** provider identically—whether the JSON came from `MockLLMServer` on `127.0.0.1` or a live cloud endpoint!

```text
Mock / Live JSON Envelope
   ├─ OpenAI   ("choices[0].message.tool_calls") ──┐
   ├─ Gemini   ("candidates[0].content.parts")   ──┼─> adapter.normalize(raw) ─> LLMResponse
   └─ Anthropic("content[type='tool_use']")      ──┘                               │
                                                                                   ▼
                                                                          Agent ReAct Loop
```

### Checking Text-Only vs. Tool-Call Envelopes
- **Text-only reply:** `response.tool_calls` is `()` (empty tuple), so the agent finishes and returns `response.text`.
- **Tool-call turn:** `response.tool_calls` contains one or more `ToolCall(call_id, name, arguments)` objects, so the agent executes each tool from its Tool Registry and feeds the observation back on the next turn.
- **Token accounting:** `response.input_tokens + response.output_tokens` uses the same two field names regardless of vendor naming (`prompt_tokens`, `promptTokenCount`, or `input_tokens`).

---

## Part 3: Line-by-Line Walkthrough of `example_53.py`

1. **Lines 15–31:** Frozen `ToolCall` and `LLMResponse` dataclasses define the single internal contract (`tool_calls: tuple[ToolCall, ...]`, `input_tokens`, `output_tokens`).
2. **Lines 34–39:** `LLMProviderAdapter(Protocol)` declares the required `provider` attribute and `normalize(raw_payload) -> LLMResponse` method.
3. **Lines 42–51:** `_parse_json_args()` handles both dict and JSON-string tool arguments and rejects non-dict JSON cleanly with `ValueError`.
4. **Lines 54–78:** `OpenAIAdapter` reads `choices[0]["message"]`, turns `None` content into `""`, decodes string `function.arguments`, and maps `prompt_tokens`/`completion_tokens`.
5. **Lines 81–108:** `GeminiAdapter` loops `candidates[0]["content"]["parts"]`, collecting `text` fragments and `functionCall` entries with `gem-{idx}` IDs, and maps `usageMetadata`.
6. **Lines 111–138:** `AnthropicAdapter` loops `content` blocks, splitting `type == "text"` and `type == "tool_use"` entries, and maps `input_tokens`/`output_tokens`.
7. **Lines 141–150:** `handle_agent_turn()` accepts any `LLMProviderAdapter` and interacts strictly with `LLMResponse`.
8. **Lines 153–217:** `main()` feeds 3 realistic vendor payloads through `handle_agent_turn()` and prints uniform output.

### Exact Output of `example_53.py`

```text
=== Normalizing 3 Provider Envelopes Through One Agent Function ===
[openai/gpt-mini] call tool get_status({'service': 'billing'}) | tokens=27
[gemini/gemini-flash] call tool get_status({'service': 'billing'}) | tokens=24
[anthropic/claude-haiku] call tool get_status({'service': 'billing'}) | tokens=31
```

---

## Part 4: Common Errors & Fixes (Verbatim Python 3.12 Output)

### 1. Using the wrong vendor's top-level JSON key -> `KeyError`
```text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
KeyError: 'choices'
```
**Fix:** Route each provider's JSON through its dedicated adapter (`GeminiAdapter` reads `"candidates"`, not `"choices"`).

### 2. Indexing `[0]` on an empty `choices` / `candidates` list -> `IndexError`
```text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
IndexError: list index out of range
```
**Fix:** Guard `if not choices: raise LLMResponseError("Provider returned empty choices")` before indexing `[0]`.

### 3. Concatenating `content: null` (`None`) with a string -> `TypeError`
```text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
TypeError: can only concatenate str (not "NoneType") to str
```
**Fix:** Normalize nullable text fields with `str(message.get("content") or "")`.

### 4. Mutating a frozen `LLMResponse` dataclass -> `FrozenInstanceError`
```text
Traceback (most recent call last):
  File "<string>", line 4, in <module>
  File "<string>", line 4, in __setattr__
dataclasses.FrozenInstanceError: cannot assign to field 'text'
```
**Fix:** Use `dataclasses.replace(response, text="...")` to create a modified copy while keeping the original immutable.

---

## Part 5: Quick Check Quiz

1. Why do OpenAI adapters call `json.loads()` on `function.arguments` while Gemini/Anthropic adapters usually receive a `dict`?
2. What bug happens if you write `str(message.get("content"))` when `content` is `None`?
3. Why does `LLMResponse` store `tool_calls` as a `tuple` instead of a `list`?
4. What does `LLMProviderAdapter(Protocol)` let you swap without rewriting your agent loop?
5. Why does changing from `urllib.request` to `httpx` *not* require rewriting your provider adapters?

<details>
<summary><b>Click to reveal answers</b></summary>

1. OpenAI's API serializes tool arguments as a JSON string (`'{"service": "billing"}'`), whereas Gemini's `args` and Anthropic's `input` are already JSON objects (`dict`).
2. `str(None)` silently turns missing content into the literal 4-character string `"None"`; use `str(message.get("content") or "")` instead.
3. A `tuple` is immutable, which pairs with `@dataclass(frozen=True)` so callers cannot accidentally mutate `response.tool_calls.append(...)`.
4. Any adapter implementing `.provider` and `.normalize(...)` — mock server adapters, OpenAI, Gemini, Anthropic, or future vendors.
5. Because transport (sending bytes over HTTP) and normalization (converting decoded JSON dicts into `LLMResponse`) are cleanly separated.

</details>

### Mini Extension Challenge
Add a `@property def total_tokens(self) -> int:` method to `LLMResponse` in `example_53.py`, and add a 4th sample payload with **only text** (zero tool calls) for `OpenAIAdapter`.

---

## Run Commands

```bash
python3 module_11_http_and_llm_apis/lessons/lesson_53_live_llm_adapter_patterns/example_53.py
python3 module_11_http_and_llm_apis/lessons/lesson_53_live_llm_adapter_patterns/exercise_53.py
python3 module_11_http_and_llm_apis/lessons/lesson_53_live_llm_adapter_patterns/solution_53.py
```
