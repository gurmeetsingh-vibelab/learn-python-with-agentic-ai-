"""Local offline Mock LLM API server (100% Python stdlib).

Always binds to 127.0.0.1 on ephemeral port 0 inside a daemon thread and shuts
down cleanly when the context manager exits. Supports OpenAI-, Gemini-, and
Anthropic-shaped JSON envelopes, scripted status codes (429 Retry-After, 503,
400, 401), and tool-call responses.
"""

from collections import deque
from dataclasses import dataclass, field
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import threading
from types import TracebackType


@dataclass(frozen=True)
class ScriptedResponse:
    """One pre-programmed HTTP response the mock server will return next."""

    status_code: int
    body: dict[str, object]
    headers: dict[str, str] = field(default_factory=dict)


@dataclass
class RecordedRequest:
    """Minimal snapshot of an HTTP request received by the mock server."""

    method: str
    path: str
    headers: dict[str, str]
    body: dict[str, object] | None


class MockLLMState:
    """Thread-safe shared state for MockLLMServer."""

    def __init__(self, valid_api_keys: set[str] | None = None) -> None:
        self._lock = threading.Lock()
        self.valid_api_keys: set[str] = (
            set(valid_api_keys) if valid_api_keys is not None else {"sk-local-test-key"}
        )
        self._queue: deque[ScriptedResponse] = deque()
        self.requests: list[RecordedRequest] = []

    def enqueue(self, *responses: ScriptedResponse) -> None:
        with self._lock:
            self._queue.extend(responses)

    def pop_scripted(self) -> ScriptedResponse | None:
        with self._lock:
            return self._queue.popleft() if self._queue else None

    def record(self, req: RecordedRequest) -> None:
        with self._lock:
            self.requests.append(req)

    def request_count(self) -> int:
        with self._lock:
            return len(self.requests)

    def clear_history(self) -> None:
        with self._lock:
            self.requests.clear()


def _build_default_openai(payload: dict[str, object]) -> dict[str, object]:
    prompt = str(payload.get("prompt", ""))
    model = str(payload.get("model", "gpt-mock-v1"))
    if prompt.startswith("tool:"):
        target = prompt.split(":", 1)[1].strip() or "api"
        return {
            "model": model,
            "choices": [
                {
                    "message": {
                        "content": None,
                        "tool_calls": [
                            {
                                "id": "call_mock_1",
                                "function": {
                                    "name": "check_service",
                                    "arguments": json.dumps({"service": target}),
                                },
                            }
                        ],
                    }
                }
            ],
            "usage": {"prompt_tokens": 14, "completion_tokens": 10},
        }
    return {
        "model": model,
        "choices": [{"message": {"content": f"OpenAI mock reply: {prompt}"}}],
        "usage": {"prompt_tokens": 10, "completion_tokens": 6},
    }


def _build_default_gemini(payload: dict[str, object]) -> dict[str, object]:
    prompt = str(payload.get("prompt", ""))
    model = str(payload.get("model", "gemini-mock-v1"))
    if prompt.startswith("tool:"):
        target = prompt.split(":", 1)[1].strip() or "api"
        parts: list[dict[str, object]] = [
            {"functionCall": {"name": "check_service", "args": {"service": target}}}
        ]
    else:
        parts = [{"text": f"Gemini mock reply: {prompt}"}]
    return {
        "modelVersion": model,
        "candidates": [{"content": {"parts": parts}}],
        "usageMetadata": {"promptTokenCount": 9, "candidatesTokenCount": 7},
    }


def _build_default_anthropic(payload: dict[str, object]) -> dict[str, object]:
    prompt = str(payload.get("prompt", ""))
    model = str(payload.get("model", "claude-mock-v1"))
    if prompt.startswith("tool:"):
        target = prompt.split(":", 1)[1].strip() or "api"
        content: list[dict[str, object]] = [
            {"type": "text", "text": f"Inspecting {target}."},
            {
                "type": "tool_use",
                "id": "toolu_mock_1",
                "name": "check_service",
                "input": {"service": target},
            },
        ]
    else:
        content = [{"type": "text", "text": f"Anthropic mock reply: {prompt}"}]
    return {
        "model": model,
        "content": content,
        "usage": {"input_tokens": 11, "output_tokens": 8},
    }


_DEFAULT_BUILDERS = {
    "/v1/openai/chat/completions": _build_default_openai,
    "/v1/gemini/generateContent": _build_default_gemini,
    "/v1/anthropic/messages": _build_default_anthropic,
}


class _MockLLMHTTPServer(HTTPServer):
    def __init__(self, server_address: tuple[str, int], handler_cls: type[BaseHTTPRequestHandler], state: MockLLMState) -> None:
        self.state = state
        super().__init__(server_address, handler_cls)


class _MockLLMHandler(BaseHTTPRequestHandler):
    server: _MockLLMHTTPServer

    def _send_json(
        self,
        status_code: int,
        payload: dict[str, object],
        extra_headers: dict[str, str] | None = None,
    ) -> None:
        raw = json.dumps(payload).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        if extra_headers:
            for key, value in extra_headers.items():
                self.send_header(key, value)
        self.end_headers()
        self.wfile.write(raw)

    def _authorize(self) -> bool:
        auth = self.headers.get("Authorization", "")
        if auth.startswith("Bearer "):
            token = auth.split(" ", 1)[1].strip()
            if token in self.server.state.valid_api_keys:
                return True
        # Deliberately echo received header so tests prove the client redacts it!
        self._send_json(401, {"error": f"Unauthorized request with header: {auth}"})
        return False

    def do_GET(self) -> None:
        self.server.state.record(
            RecordedRequest("GET", self.path, {k: v for k, v in self.headers.items()}, None)
        )
        if self.path == "/health":
            self._send_json(
                200,
                {"status": "ok", "requests_seen": self.server.state.request_count()},
            )
            return
        self._send_json(404, {"error": f"Unknown GET route: {self.path}"})

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", "0"))
        raw_bytes = self.rfile.read(length)
        try:
            payload = json.loads(raw_bytes.decode("utf-8")) if raw_bytes else {}
        except (UnicodeDecodeError, json.JSONDecodeError):
            self._send_json(400, {"error": "Invalid UTF-8 JSON body"})
            return

        self.server.state.record(
            RecordedRequest("POST", self.path, {k: v for k, v in self.headers.items()}, payload)
        )

        if self.path not in _DEFAULT_BUILDERS:
            self._send_json(404, {"error": f"Unknown POST route: {self.path}"})
            return

        if not self._authorize():
            return

        scripted = self.server.state.pop_scripted()
        if scripted is not None:
            self._send_json(scripted.status_code, scripted.body, scripted.headers)
            return

        body = _DEFAULT_BUILDERS[self.path](payload)
        self._send_json(200, body)

    def log_message(self, format: str, *args: object) -> None:
        pass


class MockLLMServer:
    """Context manager running the local Mock LLM HTTPServer on 127.0.0.1:0."""

    def __init__(self, valid_api_keys: set[str] | None = None) -> None:
        self.state = MockLLMState(valid_api_keys=valid_api_keys)
        self._server: _MockLLMHTTPServer | None = None
        self._thread: threading.Thread | None = None
        self.base_url: str = ""

    def __enter__(self) -> "MockLLMServer":
        self._server = _MockLLMHTTPServer(("127.0.0.1", 0), _MockLLMHandler, self.state)
        port = self._server.server_address[1]
        self.base_url = f"http://127.0.0.1:{port}"
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)
        self._thread.start()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        if self._server is not None:
            self._server.shutdown()
            self._server.server_close()
        if self._thread is not None:
            self._thread.join(timeout=2.0)


def main() -> None:
    from urllib.request import urlopen

    with MockLLMServer() as server:
        with urlopen(f"{server.base_url}/health", timeout=2.0) as resp:
            print(f"MockLLMServer running at {server.base_url}")
            print(f"GET /health -> {resp.status} {resp.read().decode('utf-8')}")
    print("MockLLMServer shut down cleanly.")


if __name__ == "__main__":
    main()
