# Lesson 69 Exercise: JSON-RPC 2.0 & stdio Protocols
# Complete each # TODO section to frame, parse, and dispatch JSON-RPC 2.0 messages.
# Run this file until every check at the bottom prints [PASS]!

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
    # TODO: Return json.dumps(...) + "\n" using compact separators.
    return ""


# --- Task 2: Dispatch a single JSON-RPC 2.0 line ---
def handle_rpc_line(raw_line: str, handlers: dict[str, HandlerFn]) -> dict[str, Any]:
    """Handle valid call, parse error (-32700), unknown method (-32601), bad params (-32602)."""
    # TODO:
    # 1. Try json.loads(raw_line); on JSONDecodeError return error code -32700 with id=None.
    # 2. Extract req_id, method, params (default {}).
    # 3. If method not in handlers, return error code -32601 with id=req_id.
    # 4. Call handlers[method](params); on ValueError/KeyError return -32602.
    # 5. Otherwise return {"jsonrpc": "2.0", "id": req_id, "result": value}.
    return {}


# --- Task 3: Process multiple lines from an in-memory stdio stream ---
def process_stream(
    in_stream: io.StringIO,
    out_stream: io.StringIO,
    handlers: dict[str, HandlerFn],
) -> int:
    """Read non-blank lines from in_stream, write encoded responses to out_stream, return count."""
    # TODO: Loop through in_stream, skip blank lines, call handle_rpc_line, write encode_ndjson.
    return 0


# ================= CHECKS (do not edit below) =================
def _run_checks() -> None:
    print("=== Lesson 69 Exercise Checks ===")

    encoded = encode_ndjson({"jsonrpc": "2.0", "id": 1, "method": "ping"})
    if encoded == "":
        print("[TODO] Task 1: encode_ndjson returned empty string.")
    elif encoded.endswith("\n") and encoded.count("\n") == 1 and json.loads(encoded)["method"] == "ping":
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

    if ok == {}:
        print("[TODO] Task 2: handle_rpc_line returned empty dict.")
    elif (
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
    if count == 0 and lines == []:
        print("[TODO] Task 3: process_stream processed 0 lines.")
    elif count == 2 and len(lines) == 2 and json.loads(lines[1])["id"] == 11:
        print("[PASS] Task 3: process_stream framed 2 responses and skipped blank lines.")
    else:
        print(f"[FAIL] Task 3: count={count}, lines={lines!r}")


if __name__ == "__main__":
    _run_checks()
