"""Lesson 51 Example: JSON APIs with urllib.request & Local Mock Server.

Demonstrates sending JSON POST/GET requests with urllib.request.Request and
urlopen(..., timeout=...), encoding/decoding UTF-8 JSON payloads, and catching
HTTPError before URLError. Runs 100% offline against a local HTTPServer on
127.0.0.1 port 0 inside a daemon thread, shutting down cleanly in finally.
"""

from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import threading
from typing import Iterator
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class LocalLLMHandler(BaseHTTPRequestHandler):
    """Tiny offline HTTP server mimicking an LLM REST API."""

    def _send_json(self, status_code: int, payload: dict[str, object]) -> None:
        raw = json.dumps(payload).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self) -> None:
        if self.path == "/health":
            self._send_json(200, {"status": "ok", "mode": "offline-mock"})
        else:
            self._send_json(404, {"error": f"Unknown GET path: {self.path}"})

    def do_POST(self) -> None:
        if self.path != "/v1/chat":
            self._send_json(404, {"error": f"Unknown POST path: {self.path}"})
            return

        length = int(self.headers.get("Content-Length", "0"))
        body_bytes = self.rfile.read(length)
        try:
            payload = json.loads(body_bytes.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            self._send_json(400, {"error": "Invalid UTF-8 JSON body"})
            return

        prompt = str(payload.get("prompt", "")).strip()
        if not prompt:
            self._send_json(400, {"error": "Missing required field: prompt"})
            return

        self._send_json(
            200,
            {
                "model": payload.get("model", "local-mock-v1"),
                "reply": f"Mock answer for: {prompt}",
                "usage": {"total_tokens": len(prompt.split()) + 4},
            },
        )

    def log_message(self, format: str, *args: object) -> None:
        # Silence default stderr request logs so demo output stays clean.
        pass


@contextmanager
def run_mock_server() -> Iterator[str]:
    """Start LocalLLMHandler on 127.0.0.1 ephemeral port 0 and always clean up."""
    server = HTTPServer(("127.0.0.1", 0), LocalLLMHandler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{port}"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2.0)


def request_json(
    url: str,
    method: str = "GET",
    payload: dict[str, object] | None = None,
    timeout_s: float = 5.0,
) -> dict[str, object]:
    """Send an HTTP request and return a normalized result dict without crashing."""
    headers = {"Accept": "application/json"}
    data: bytes | None = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"

    req = Request(url=url, data=data, headers=headers, method=method)
    try:
        with urlopen(req, timeout=timeout_s) as resp:
            raw_text = resp.read().decode("utf-8")
            return {"ok": True, "status": resp.status, "data": json.loads(raw_text)}
    except HTTPError as exc:
        error_text = exc.read().decode("utf-8", errors="replace")
        try:
            error_body = json.loads(error_text)
        except json.JSONDecodeError:
            error_body = {"error": error_text}
        return {"ok": False, "status": exc.code, "error": error_body}
    except URLError as exc:
        return {"ok": False, "status": None, "error": str(exc.reason)}


def main() -> None:
    with run_mock_server() as base_url:
        print(f"Started local mock server at {base_url}")

        print("\n=== 1. GET /health ===")
        print(request_json(f"{base_url}/health"))

        print("\n=== 2. POST /v1/chat (200 OK) ===")
        print(
            request_json(
                f"{base_url}/v1/chat",
                method="POST",
                payload={"model": "local-mock-v1", "prompt": "Summarize HTTP status 429"},
            )
        )

        print("\n=== 3. POST /v1/chat (400 Bad Request -> HTTPError) ===")
        print(request_json(f"{base_url}/v1/chat", method="POST", payload={"prompt": "   "}))

        print("\n=== 4. GET /missing (404 Not Found -> HTTPError) ===")
        print(request_json(f"{base_url}/missing"))

    print("\n=== 5. After server shutdown (URLError) ===")
    closed_result = request_json(f"{base_url}/health", timeout_s=1.0)
    print(f"ok={closed_result['ok']}, status={closed_result['status']}, error_present={bool(closed_result['error'])}")


if __name__ == "__main__":
    main()
