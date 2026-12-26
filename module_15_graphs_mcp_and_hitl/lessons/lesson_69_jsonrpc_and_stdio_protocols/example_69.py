# Lesson 69 Example: JSON-RPC 2.0 & stdio Protocols
# Implements JSON-RPC 2.0 envelopes, standard errors, and NDJSON framing over StringIO.

from __future__ import annotations

from collections.abc import Callable
import io
import json
from typing import Any

JSONRPC_VERSION = "2.0"
PARSE_ERROR = -32700
INVALID_REQUEST = -32600
METHOD_NOT_FOUND = -32601
INVALID_PARAMS = -32602

HandlerFn = Callable[[dict[str, Any]], Any]


def make_request(
    req_id: int | str,
    method: str,
    params: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build a valid JSON-RPC 2.0 request envelope."""
    return {
        "jsonrpc": JSONRPC_VERSION,
        "id": req_id,
        "method": method,
        "params": params if params is not None else {},
    }


def make_result(req_id: int | str | None, result: Any) -> dict[str, Any]:
    """Build a valid JSON-RPC 2.0 success response envelope."""
    return {"jsonrpc": JSONRPC_VERSION, "id": req_id, "result": result}


def make_error(
    req_id: int | str | None,
    code: int,
    message: str,
    data: Any | None = None,
) -> dict[str, Any]:
    """Build a valid JSON-RPC 2.0 error response envelope."""
    err: dict[str, Any] = {"code": code, "message": message}
    if data is not None:
        err["data"] = data
    return {"jsonrpc": JSONRPC_VERSION, "id": req_id, "error": err}


def encode_frame(message: dict[str, Any]) -> str:
    """Serialize one JSON-RPC message as a single newline-delimited frame."""
    return json.dumps(message, separators=(",", ":")) + "\n"


def dispatch_line(raw_line: str, handlers: dict[str, HandlerFn]) -> dict[str, Any] | None:
    """Parse one NDJSON line, validate envelope, and route to a handler."""
    stripped = raw_line.strip()
    if not stripped:
        return None

    try:
        payload = json.loads(stripped)
    except json.JSONDecodeError as exc:
        return make_error(None, PARSE_ERROR, "Parse error", {"detail": exc.msg})

    if not isinstance(payload, dict) or payload.get("jsonrpc") != JSONRPC_VERSION:
        return make_error(None, INVALID_REQUEST, "Invalid Request")

    req_id = payload.get("id")
    method = payload.get("method")
    params = payload.get("params", {})

    if not isinstance(method, str) or not method:
        return make_error(req_id, INVALID_REQUEST, "Invalid Request: missing method")
    if not isinstance(params, dict):
        return make_error(req_id, INVALID_PARAMS, "Invalid params: expected object")

    handler = handlers.get(method)
    if handler is None:
        return make_error(req_id, METHOD_NOT_FOUND, f"Method not found: {method}")

    try:
        return make_result(req_id, handler(params))
    except (KeyError, TypeError, ValueError) as exc:
        return make_error(req_id, INVALID_PARAMS, f"Invalid params: {exc}")


def serve_stdio(
    in_stream: io.TextIOBase,
    out_stream: io.TextIOBase,
    handlers: dict[str, HandlerFn],
) -> int:
    """Read NDJSON requests line-by-line and write JSON-RPC responses."""
    processed = 0
    for line in in_stream:
        response = dispatch_line(line, handlers)
        if response is not None:
            out_stream.write(encode_frame(response))
            out_stream.flush()
            processed += 1
    return processed


def handle_ping(_params: dict[str, Any]) -> dict[str, str]:
    return {"status": "pong"}


def handle_add(params: dict[str, Any]) -> dict[str, float]:
    if "a" not in params or "b" not in params:
        raise ValueError("parameters 'a' and 'b' are required")
    return {"sum": float(params["a"]) + float(params["b"])}


def main() -> None:
    handlers: dict[str, HandlerFn] = {
        "ping": handle_ping,
        "math/add": handle_add,
    }

    inbound_lines = [
        encode_frame(make_request(1, "ping")),
        encode_frame(make_request(2, "math/add", {"a": 14, "b": 28})),
        encode_frame(make_request(3, "math/add", {"a": 14})),  # missing 'b' -> -32602
        encode_frame(make_request(4, "unknown/op")),  # unknown -> -32601
        "{broken-json\n",  # malformed -> -32700
    ]

    in_buf = io.StringIO("".join(inbound_lines))
    out_buf = io.StringIO()
    count = serve_stdio(in_buf, out_buf, handlers)

    print(f"Processed {count} JSON-RPC frames over StringIO:")
    for line in out_buf.getvalue().splitlines():
        print(" ", line)


if __name__ == "__main__":
    main()
