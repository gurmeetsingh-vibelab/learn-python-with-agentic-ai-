# Lesson 70 Exercise: MCP Servers & Clients
# Complete each # TODO section to build a decoupled MCPServer/MCPClient pair.
# Run this file until every check at the bottom prints [PASS]!

from __future__ import annotations

from collections.abc import Callable
import json
from typing import Any

ToolFn = Callable[[dict[str, Any]], str]


# --- Task 1: Validate required arguments against a tool's inputSchema ---
def validate_required_args(schema: dict[str, Any], arguments: dict[str, Any]) -> str | None:
    """Return an error string if any required field is missing, else None."""
    # TODO: Check schema.get("required", []) against arguments.
    return "todo"


# --- Task 2: Minimal MCPServer supporting initialize, tools/list, tools/call ---
class MiniMCPServer:
    def __init__(self, name: str) -> None:
        self.name = name
        self._tools: dict[str, tuple[str, dict[str, Any], ToolFn]] = {}

    def register(self, name: str, description: str, schema: dict[str, Any], fn: ToolFn) -> None:
        self._tools[name] = (description, schema, fn)

    def handle_json(self, raw_request: str) -> str:
        """Handle JSON-RPC initialize, tools/list, and tools/call."""
        req = json.loads(raw_request)
        req_id = req.get("id")
        method = req.get("method")
        params = req.get("params", {})
        # TODO:
        # - "initialize": return {"serverInfo": {"name": self.name}}
        # - "tools/list": return {"tools": [{"name": ..., "description": ..., "inputSchema": ...}, ...]}
        # - "tools/call": look up tool, validate required args, return {"content": [{"type": "text", "text": ...}], "isError": bool}
        # - fallback: JSON-RPC error -32601
        return json.dumps({"jsonrpc": "2.0", "id": req_id, "result": {}})


# --- Task 3: Minimal MCPClient using only a transport callable ---
class MiniMCPClient:
    def __init__(self, transport: Callable[[str], str]) -> None:
        self._transport = transport
        self._next_id = 1

    def call_tool(self, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        """Send tools/call over self._transport and return response['result']."""
        # TODO: Build JSON-RPC 2.0 request, increment _next_id, send via _transport, parse JSON, return result.
        return {}


# ================= CHECKS (do not edit below) =================
def _run_checks() -> None:
    print("=== Lesson 70 Exercise Checks ===")

    err_missing = validate_required_args({"required": ["city"]}, {})
    err_ok = validate_required_args({"required": ["city"]}, {"city": "Bengaluru"})
    if err_missing == "todo":
        print("[TODO] Task 1: validate_required_args not implemented.")
    elif isinstance(err_missing, str) and "city" in err_missing and err_ok is None:
        print("[PASS] Task 1: validate_required_args caught missing field and passed valid args.")
    else:
        print(f"[FAIL] Task 1: err_missing={err_missing!r}, err_ok={err_ok!r}")

    server = MiniMCPServer("weather-mcp")
    server.register(
        "get_temp",
        "Get city temperature in C.",
        {"type": "object", "properties": {"city": {"type": "string"}}, "required": ["city"]},
        lambda args: f"{args['city']}: 24C",
    )
    listed = json.loads(server.handle_json(json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})))
    called = json.loads(
        server.handle_json(
            json.dumps({
                "jsonrpc": "2.0",
                "id": 2,
                "method": "tools/call",
                "params": {"name": "get_temp", "arguments": {"city": "Pune"}},
            })
        )
    )
    if listed.get("result") == {}:
        print("[TODO] Task 2: MiniMCPServer.handle_json returned empty result.")
    elif (
        [t["name"] for t in listed["result"]["tools"]] == ["get_temp"]
        and called["result"]["isError"] is False
        and called["result"]["content"][0]["text"] == "Pune: 24C"
    ):
        print("[PASS] Task 2: MiniMCPServer handled tools/list and tools/call.")
    else:
        print(f"[FAIL] Task 2: listed={listed}, called={called}")

    client = MiniMCPClient(transport=server.handle_json)
    res = client.call_tool("get_temp", {"city": "Delhi"})
    res_err = client.call_tool("get_temp", {})
    if res == {}:
        print("[TODO] Task 3: MiniMCPClient.call_tool returned empty dict.")
    elif res.get("content", [{}])[0].get("text") == "Delhi: 24C" and res_err.get("isError") is True:
        print("[PASS] Task 3: MiniMCPClient executed valid call and surfaced schema error.")
    else:
        print(f"[FAIL] Task 3: res={res}, res_err={res_err}")


if __name__ == "__main__":
    _run_checks()
