# Module 11 — HTTP & Real LLM APIs

Welcome to **Module 11** of Phase 3 (Modern Typed Python, APIs & Concurrency). So far, you have mastered Python fundamentals, ReAct tool loops, sandboxing, structured logging, `unittest`/mocking, dataclasses, and `Protocol` contracts. Now you will connect those contracts to **real HTTP requests, JSON APIs, rate-limit resilience, secret hygiene, and multi-provider LLM adapters** — running **100% offline with 100% Python stdlib**.

---

## Learning Goals

By the end of this module, you will be able to:

1. Build and inspect URLs/query strings with `urllib.parse`, choose `GET` vs. `POST`, set `Content-Type`/`Authorization`/`Idempotency-Key` headers, enforce timeouts, and classify `200`/`400`/`401`/`403`/`404`/`429`/`500`/`503`.
2. Send UTF-8 JSON HTTP requests with `urllib.request.Request` and `urlopen(..., timeout=...)`, catch `HTTPError` before `URLError`, and test offline using a local `http.server.HTTPServer` bound to `127.0.0.1` port `0`.
3. Handle `429 Too Many Requests` using clamped `Retry-After` headers and jittered exponential backoff (`random.uniform`), load secrets from `os.environ`, and redact Bearer tokens and `sk-*` keys from all logs and error strings.
4. Normalize OpenAI-, Gemini-, and Anthropic-shaped JSON envelopes (including tool-call payloads and token counts) into a single frozen `LLMResponse` dataclass behind a swappable `Protocol` adapter.
5. Build and test a complete offline Resilient LLM HTTP Client paired with a thread-safe local Mock LLM API Server.

---

## Prerequisites

- **Modules 01–10** completed (control flow, collections, functions, `json`, `os.environ`, `try`/`except`, custom exceptions, `logging`, `unittest`, dataclasses with `frozen=True`, `Literal`, `Protocol`).
- **Offline Guarantee:** Every lesson and project test binds exclusively to `127.0.0.1` on ephemeral port `0` inside a daemon `threading.Thread` and shuts down cleanly with `server.shutdown()` and `server.server_close()`. Zero external internet calls, zero API keys required.

---

## Lessons

| Lesson | Folder | Core Python Concepts | Agentic AI Tie-In |
| :---: | :--- | :--- | :--- |
| **50** | [`lessons/lesson_50_http_basics_and_status_codes`](lessons/lesson_50_http_basics_and_status_codes/notes_50.md) | `urllib.parse`, `GET`/`POST`, headers, `200`/`400`/`401`/`403`/`404`/`429`/`500`/`503`, timeouts, idempotency | Exact anatomy of every LLM REST request & response |
| **51** | [`lessons/lesson_51_json_apis_and_urllib`](lessons/lesson_51_json_apis_and_urllib/notes_51.md) | `Request`, `urlopen(timeout=...)`, UTF-8 JSON bytes, `HTTPError` vs. `URLError`, local `HTTPServer` (`127.0.0.1:0`) | Zero-dependency offline-tested LLM HTTP transport |
| **52** | [`lessons/lesson_52_rate_limits_backoff_and_secrets`](lessons/lesson_52_rate_limits_backoff_and_secrets/notes_52.md) | `429 Retry-After`, jittered exponential backoff (`random.uniform`), `os.environ`, secret redaction | Resilient production LLM client wrapper |
| **53** | [`lessons/lesson_53_live_llm_adapter_patterns`](lessons/lesson_53_live_llm_adapter_patterns/notes_53.md) | `LLMResponse` & `ToolCall` dataclasses, `Protocol` adapters, OpenAI/Gemini/Anthropic JSON shapes, optional `httpx` notes | Swapping simulated mock servers ↔ live LLM APIs |

---

## Module Project

- **[`project_llm_api_client/`](project_llm_api_client/README.md)** — *Resilient LLM HTTP Client & Local Mock API Server*
  - `mock_server.py`: Thread-safe `MockLLMServer` (`127.0.0.1:0`) serving `/health` and OpenAI/Gemini/Anthropic endpoints with scripted `200`, `429 Retry-After`, `503`, `400`, `401`, and tool-call responses.
  - `llm_client.py`: `ResilientLLMClient` with `RetryPolicy`, `Idempotency-Key`, structured redacted JSON logging, custom exception hierarchy, and 3 provider adapters.
  - `test_llm_client.py`: 10-test offline `unittest` suite verifying happy path, retries, backoff math, secret redaction in exceptions and logs, tool-call normalization, env loading, and `URLError` handling.

---

## Run Commands

Run these from the repository root (`learn-python-with-agentic-ai-`):

### Lesson 50 — HTTP Basics & Status Codes
```bash
python3 module_11_http_and_llm_apis/lessons/lesson_50_http_basics_and_status_codes/example_50.py
python3 module_11_http_and_llm_apis/lessons/lesson_50_http_basics_and_status_codes/exercise_50.py
python3 module_11_http_and_llm_apis/lessons/lesson_50_http_basics_and_status_codes/solution_50.py
```

### Lesson 51 — JSON APIs with `urllib.request`
```bash
python3 module_11_http_and_llm_apis/lessons/lesson_51_json_apis_and_urllib/example_51.py
python3 module_11_http_and_llm_apis/lessons/lesson_51_json_apis_and_urllib/exercise_51.py
python3 module_11_http_and_llm_apis/lessons/lesson_51_json_apis_and_urllib/solution_51.py
```

### Lesson 52 — Rate Limits, Backoff & Secret Hygiene
```bash
python3 module_11_http_and_llm_apis/lessons/lesson_52_rate_limits_backoff_and_secrets/example_52.py
python3 module_11_http_and_llm_apis/lessons/lesson_52_rate_limits_backoff_and_secrets/exercise_52.py
python3 module_11_http_and_llm_apis/lessons/lesson_52_rate_limits_backoff_and_secrets/solution_52.py
```

### Lesson 53 — Live LLM Adapter Patterns
```bash
python3 module_11_http_and_llm_apis/lessons/lesson_53_live_llm_adapter_patterns/example_53.py
python3 module_11_http_and_llm_apis/lessons/lesson_53_live_llm_adapter_patterns/exercise_53.py
python3 module_11_http_and_llm_apis/lessons/lesson_53_live_llm_adapter_patterns/solution_53.py
```

### Module Project — Resilient LLM HTTP Client & Local Mock API Server
```bash
python3 module_11_http_and_llm_apis/project_llm_api_client/mock_server.py
python3 module_11_http_and_llm_apis/project_llm_api_client/llm_client.py
python3 -m unittest discover -s module_11_http_and_llm_apis/project_llm_api_client -p "test_*.py" -v
```
