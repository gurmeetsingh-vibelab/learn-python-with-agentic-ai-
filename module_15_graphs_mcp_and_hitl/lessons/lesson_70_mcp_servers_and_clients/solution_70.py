# Lesson 70 Solution: MCP Servers & Clients

from __future__ import annotations

from collections.abc import Callable
import json
from typing import Any

ToolFn = Callable[[dict[str, Any]], str]


# --- Task 1: Validate required arguments against a tool's inputSchema ---
def validate_required_args(schema: dict[str, Any], arguments: dict[str, Any]) -> str | None:
    """Return an error string if any required field is missing, else None."""
    for field_name in schema.get("required", []):
        if field_name not in arguments:
            return f"Missing required argument: {field_name}"
    return None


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

        if method == "initialize":
            return json.dumps({
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"serverInfo": {"name": self.name}},
            })

        if method == "tools/list":
            tools = [
                {"name": name, "description": desc, "inputSchema": schema}
                for name, (desc, schema, _fn) in self._tools.items()
            ]
            return json.dumps({"jsonrpc": "2.0", "id": req_id, "result": {"tools": tools}})

        if method == "tools/call":
            tool_name = params.get("name")
            arguments = params.get("arguments", {})
            entry = self._tools.get(tool_name)
            if entry is None:
                return json.dumps({
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "error": {"code": -32602, "message": f"Unknown tool: {tool_name}"},
                })
            _desc, schema, fn = entry
            error_msg = validate_required_args(schema, arguments)
            if error_msg is not None:
                return json.dumps({
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [{"type": "text", "text": error_msg}],
                        "isError": True,
                    },
                })
            return json.dumps({
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": fn(arguments)}],
                    "isError": False,
                },
            })

        return json.dumps({
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -32601, "message": f"Method not found: {method}"},
        })


# --- Task 3: Minimal MCPClient using only a transport callable ---
class MiniMCPClient:
    def __init__(self, transport: Callable[[str], str]) -> None:
        self._transport = transport
        self._next_id = 1

    def call_tool(self, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        """Send tools/call over self._transport and return response['result']."""
        req_id = self._next_id
        self._next_id += 1
        request = {
            "jsonrpc": "2.0",
            "id": req_id,
            "method": "tools/call",
            "params": {"name": name, "arguments": arguments},
        }
        response = json.loads(self._transport(json.dumps(request)))
        if "error" in response:
            raise RuntimeError(response["error"]["message"])
        return response["result"]


# ================= CHECKS (do not edit below) =================
def _run_checks() -> None:
    print("=== Lesson 70 Exercise Checks ===")

    err_missing = validate_required_args({"required": ["city"]}, {})
    err_ok = validate_required_args({"required": ["city"]}, {"city": "Bengaluru"})
    if isinstance(err_missing, str) and "city" in err_missing and err_ok is None:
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
    if (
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
    if res.get("content", [{}])[0].get("text") == "Delhi: 24C" and res_err.get("isError") is True:
        print("[PASS] Task 3: MiniMCPClient executed valid call and surfaced schema error.")
    else:
        print(f"[FAIL] Task 3: res={res}, res_err={res_err}")


if __name__ == "__main__":
    _run_checks()
