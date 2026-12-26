# Module 11 Project — Resilient LLM HTTP Client & Local Mock API Server

A **100% Python stdlib, 100% offline** HTTP client and local mock LLM server combining everything from Lessons 50–53:

- **URLs, methods, headers, status codes & idempotency** (Lesson 50)
- **`urllib.request.Request`, `urlopen(..., timeout=...)`, UTF-8 JSON, `HTTPError`/`URLError`** (Lesson 51)
- **`429 Retry-After`, jittered exponential backoff, `os.environ` keys & secret redaction** (Lesson 52)
- **Swappable provider adapters (`OpenAIAdapter`, `GeminiAdapter`, `AnthropicAdapter`) & tool-call normalization** (Lesson 53)

---

## Files

| File | Purpose |
| :--- | :--- |
| [`mock_server.py`](mock_server.py) | Thread-safe offline `HTTPServer` bound to `127.0.0.1` port `0` inside a daemon thread. Serves `/health` plus OpenAI-, Gemini-, and Anthropic-shaped endpoints with scripted `429 Retry-After`, `503`, `400`, `401`, and tool-call responses. |
| [`llm_client.py`](llm_client.py) | `ResilientLLMClient` with `RetryPolicy`, `ProviderAdapter` Protocol, `LLMResponse`/`ToolCall` frozen dataclasses, structured JSON logging, secret redaction, and custom exception hierarchy. |
| [`test_llm_client.py`](test_llm_client.py) | 10-test `unittest` suite verifying `200`, `Idempotency-Key`, `429 Retry-After`, `503` backoff recovery, `429` exhaustion, `401` redaction (exceptions & logs), `400` fail-fast, 3-provider tool-call normalization, `os.environ` loading, and `URLError` handling. |

---

## Run Commands

Run from the repository root (`learn-python-with-agentic-ai-`):

```bash
python3 module_11_http_and_llm_apis/project_llm_api_client/mock_server.py
python3 module_11_http_and_llm_apis/project_llm_api_client/llm_client.py
python3 -m unittest discover -s module_11_http_and_llm_apis/project_llm_api_client -p "test_*.py" -v
```
