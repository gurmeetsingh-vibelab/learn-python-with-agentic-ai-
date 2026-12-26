# Lesson 69 Solution: JSON-RPC 2.0 & stdio Protocols

from __future__ import annotations

from collections.abc import Callable
import io
import json
from typing import Any

PARSE_ERROR = -32700
METHOD_NOT_FOUND = -32601
INVALID_PARAMS = -32602

HandlerFn = Callable[[dict[str, Any]], Any]


# --- Task 1: Build NDJSON frame encoder ---
def encode_ndjson(payload: dict[str, Any]) -> str:
    """Serialize payload as compact single-line JSON ending with '\\n'."""
    return json.dumps(payload, separators=(",", ":")) + "\n"


# --- Task 2: Dispatch a single JSON-RPC 2.0 line ---
def handle_rpc_line(raw_line: str, handlers: dict[str, HandlerFn]) -> dict[str, Any]:
    """Handle valid call, parse error (-32700), unknown method (-32601), bad params (-32602)."""
    try:
        payload = json.loads(raw_line)
    except json.JSONDecodeError as exc:
        return {
            "jsonrpc": "2.0",
            "id": None,
            "error": {"code": PARSE_ERROR, "message": f"Parse error: {exc.msg}"},
        }

    req_id = payload.get("id")
    method = payload.get("method")
    params = payload.get("params", {})

    if method not in handlers:
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": METHOD_NOT_FOUND, "message": f"Method not found: {method}"},
        }

    try:
        result = handlers[method](params)
    except (KeyError, ValueError) as exc:
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": INVALID_PARAMS, "message": f"Invalid params: {exc}"},
        }

    return {"jsonrpc": "2.0", "id": req_id, "result": result}


# --- Task 3: Process multiple lines from an in-memory stdio stream ---
def process_stream(
    in_stream: io.StringIO,
    out_stream: io.StringIO,
    handlers: dict[str, HandlerFn],
) -> int:
    """Read non-blank lines from in_stream, write encoded responses to out_stream, return count."""
    count = 0
    for line in in_stream:
        stripped = line.strip()
        if not stripped:
            continue
        response = handle_rpc_line(stripped, handlers)
        out_stream.write(encode_ndjson(response))
        count += 1
    return count


# ================= CHECKS (do not edit below) =================
def _run_checks() -> None:
    print("=== Lesson 69 Exercise Checks ===")

    encoded = encode_ndjson({"jsonrpc": "2.0", "id": 1, "method": "ping"})
    if encoded.endswith("\n") and encoded.count("\n") == 1 and json.loads(encoded)["method"] == "ping":
        print("[PASS] Task 1: encode_ndjson produced valid single-line NDJSON frame.")
    else:
        print(f"[FAIL] Task 1: got {encoded!r}")

    handlers: dict[str, HandlerFn] = {
        "echo": lambda p: {"text": p["text"]},
    }
    ok = handle_rpc_line('{"jsonrpc":"2.0","id":1,"method":"echo","params":{"text":"hi"}}', handlers)
    bad_json = handle_rpc_line("{oops", handlers)
    no_method = handle_rpc_line('{"jsonrpc":"2.0","id":2,"method":"nope"}', handlers)
    bad_params = handle_rpc_line('{"jsonrpc":"2.0","id":3,"method":"echo","params":{}}', handlers)

    if (
        ok.get("result") == {"text": "hi"}
        and bad_json.get("error", {}).get("code") == PARSE_ERROR
        and no_method.get("error", {}).get("code") == METHOD_NOT_FOUND
        and bad_params.get("error", {}).get("code") == INVALID_PARAMS
    ):
        print("[PASS] Task 2: handle_rpc_line handled ok, -32700, -32601, and -32602.")
    else:
        print(f"[FAIL] Task 2: ok={ok}, bad_json={bad_json}, no_method={no_method}, bad_params={bad_params}")

    in_buf = io.StringIO(
        '{"jsonrpc":"2.0","id":10,"method":"echo","params":{"text":"a"}}\n'
        "\n"
        '{"jsonrpc":"2.0","id":11,"method":"echo","params":{"text":"b"}}\n'
    )
    out_buf = io.StringIO()
    count = process_stream(in_buf, out_buf, handlers)
    lines = out_buf.getvalue().splitlines()
    if count == 2 and len(lines) == 2 and json.loads(lines[1])["id"] == 11:
        print("[PASS] Task 3: process_stream framed 2 responses and skipped blank lines.")
    else:
        print(f"[FAIL] Task 3: count={count}, lines={lines!r}")


if __name__ == "__main__":
    _run_checks()
