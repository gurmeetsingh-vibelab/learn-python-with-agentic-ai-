# Lesson 70: MCP Servers & Clients

**Lesson Goal:** Implement the core Model Context Protocol (MCP) lifecycle—`initialize`, `tools/list`, and `tools/call`—with JSON input schemas and a decoupled `MCPServer` + `MCPClient` communicating strictly over a JSON-RPC 2.0 transport seam.  
**Estimated Time:** 35–40 minutes  
**Prerequisites:** Modules 01–14 and Lesson 69 (JSON-RPC 2.0 envelopes, error codes, dataclasses, schema validation)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| **MCP** | Model Context Protocol—an open JSON-RPC standard connecting AI apps to tool servers. | USB-C for AI tools: one plug works with every laptop and gadget. | `MCP_PROTOCOL_VERSION = "2024-11-05"` |
| `initialize` | Handshake exchanging protocol version, server info, and capabilities. | Introducing yourself and agreeing on a language before ordering. | `client.initialize()` |
| `tools/list` | Discovery method returning tool names, descriptions, and JSON schemas. | Asking the waiter for the menu before placing an order. | `tools = client.list_tools()` |
| `tools/call` | Execution method invoking one named tool with validated arguments. | Placing an order using an exact dish name and options. | `client.call_tool("check_service", {"service": "payments"})` |
| `inputSchema` | JSON Schema object declaring parameter types and `required` fields. | The order form marking which checkboxes are mandatory. | `{"type": "object", "required": ["service"]}` |
| `isError` | Boolean inside a `tools/call` result indicating a recoverable tool/arg error. | Returning a note saying "missing table number" instead of shutting down the kitchen. | `{"content": [...], "isError": True}` |
| **Transport seam** | Callable or pipe passing serialized JSON strings between client and server. | Passing written order slips through a kitchen window. | `MCPClient(transport=server.handle_json)` |
| **Decoupling** | Client never imports or references tool handler functions directly. | Diners never walk behind the counter to operate the stove. | `raw = self._transport(json.dumps(req))` |

---

## Part 1: Core Python — Step by Step

### 1.1 Describing Tool Contracts with JSON Schema
In MCP, every tool advertises its contract as a plain JSON dictionary so **any** LLM or client—even one written in another language—knows how to call it:

```python
schema = {"type": "object", "properties": {"service": {"type": "string"}}, "required": ["service"]}
print(schema["required"], list(schema["properties"]))
```

**Exact output:**
```text
['service'] ['service']
```

### 1.2 Watch Out for Python's `bool` Is an `int` Quirk!
In Python, `isinstance(True, int)` returns `True` because `bool` subclasses `int`. When validating JSON schema `"integer"` or `"number"` arguments, always reject booleans explicitly:

```python
if expected in ("integer", "number") and isinstance(value, bool):
    return f"Argument {key!r} must be {expected}, got bool"
```

### 1.3 Protocol Errors vs. Tool Errors (`isError: True`)
MCP separates two very different failure layers:
- **JSON-RPC `error` object** (`-32601`, `-32602`): The request itself broke the protocol (e.g., unknown MCP method or unknown tool name).
- **`result` with `"isError": true`**: The protocol call succeeded, *and* the tool reported a bad argument or runtime problem as readable text so the LLM can self-correct and retry!

---

## Part 2: Agentic AI Connection

### 2.1 Separating the Agent "Brain" from Sandboxed Tool "Hands"
MCP turns tool integration into a **client/server architecture**:

```text
  [Agent Brain / LLM] ──▶ [MCPClient] ══ JSON-RPC 2.0 ══▶ [MCPServer] ──▶ [Sandboxed Tools]
                           (no tool imports)                (validates schemas & enforces policy)
```

Because `MCPClient` depends **only** on `transport: Callable[[str], str]`, you can swap the transport without changing a single line of agent code:
- **Unit tests:** `transport=server.handle_json` (in-memory, instant, deterministic)
- **Local CLI:** `stdin`/`stdout` pipes to a sandboxed subprocess
- **Enterprise cloud:** HTTPS / SSE endpoint behind an auth gateway

### 2.2 Optional Bridge: Real `FastMCP` Server Snippet
When the official `mcp` package *is* installed in a production repo (NOT imported in Module 15), `FastMCP` generates the same `inputSchema` and JSON-RPC handlers automatically from type hints:

```python
# Optional reference snippet — NOT imported or required in Module 15
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("ops-sandbox-mcp")

@mcp.tool()
def check_service(service: str) -> str:
    """Return current health status for a named service."""
    return f"{service}: healthy"

if __name__ == "__main__":
    mcp.run(transport="stdio")
```

Notice how `@mcp.tool()` is simply automating the exact `MCPServer.register_tool(...)` pattern you built by hand in `example_70.py`.

---

## Part 3: Line-by-Line Walkthrough of `example_70.py`

1. **`MCPTool` Dataclass (lines 19–31):** Holds `name`, `description`, `input_schema`, and `handler`, with `.to_descriptor()` returning the JSON-safe `tools/list` entry (hiding the Python `handler` function!).
2. **`MCPServer.register_tool(...)` (lines 41–48):** Adds a tool descriptor and handler to `self._tools`.
3. **`_validate_args(...)` (lines 50–70):** Checks all `required` keys exist and checks runtime types (`string`, `integer`, `number`, `boolean`), explicitly blocking `bool` where `integer`/`number` is expected.
4. **`handle_json(...)` (lines 72–128):**
   - `initialize` → returns `protocolVersion`, `serverInfo`, and `capabilities`.
   - `tools/list` → returns `[t.to_descriptor() for t in self._tools.values()]`.
   - `tools/call` → returns JSON-RPC `-32602` for unknown tool names, `result.isError=True` for schema validation errors, and `result.isError=False` with `content: [{"type": "text", "text": output}]` on success.
   - Any other method → JSON-RPC `-32601` (`Method not found`).
5. **`MCPClient` (lines 131–163):** Knows *nothing* about `MCPServer` internals—only calls `self._transport(json.dumps(envelope))` with an auto-incrementing request ID and raises `RuntimeError` on JSON-RPC `error` envelopes.
6. **`build_ops_server()` & `main()` (lines 166–216):** Registers `check_service` and `restart_service`, connects `MCPClient(transport=server.handle_json)`, runs `initialize()`, `list_tools()`, a valid call, and an invalid call (`replicas="two"`).

**Verified output from `example_70.py`:**
```text
Connected to: ops-sandbox-mcp v1.2.0
Protocol:     2024-11-05

Discovered tools: ['check_service', 'restart_service']
check_service: {'content': [{'type': 'text', 'text': 'payments: degraded (HTTP 503)'}], 'isError': False}
schema guard:  {'content': [{'type': 'text', 'text': "Argument 'replicas' must be integer, got str"}], 'isError': True}
```

---

## Part 4: Common Errors & Fixes

All four error lines below were reproduced verbatim on Python 3.12.16:

### 1. Accessing a missing required tool argument without validating first
```text
KeyError: 'service'
```
**Fix:** Run `_validate_args(tool, arguments)` before invoking `tool.handler(arguments)` and return `{"content": [...], "isError": True}` so the agent gets actionable feedback.

### 2. Passing a string where an integer is expected
```text
TypeError: can only concatenate str (not "int") to str
```
**Fix:** Validate each argument against `inputSchema["properties"]` before executing the handler—and remember to reject `bool` values when expecting `integer` or `number`.

### 3. Reading `response["result"]` before checking `"error"` in the client
```text
KeyError: 'result'
```
**Fix:** Always check `if "error" in response:` first in `MCPClient._rpc(...)` and raise a clear exception containing `err["code"]` and `err["message"]`.

### 4. Using a tool descriptor dict as a dictionary key
```text
TypeError: unhashable type: 'dict'
```
**Fix:** Key tool registries by the unique string `tool["name"]`, never by the descriptor dictionary itself.

---

## Part 5: Quick Check Quiz & Mini Challenge

1. **What are the three core MCP methods implemented in `example_70.py`?**
   <details><summary>Show Answer</summary><code>initialize</code>, <code>tools/list</code>, and <code>tools/call</code>.</details>

2. **Why does `MCPTool.to_descriptor()` omit the `handler` field?**
   <details><summary>Show Answer</summary>Python functions aren't JSON-serializable, and clients should only see the tool's public contract—never server implementation details.</details>

3. **When should an MCP server return `isError: True` instead of a JSON-RPC `error`?**
   <details><summary>Show Answer</summary>When the tool call is well-formed at the protocol level but fails argument validation or domain execution—returning <code>isError: True</code> lets the LLM read the text message and retry with fixed arguments.</details>

4. **Why does `MCPClient` accept a `transport` callable instead of an `MCPServer` instance?**
   <details><summary>Show Answer</summary>To enforce decoupling: the same client works with in-memory tests, <code>stdio</code> subprocess pipes, or remote HTTP transports.</details>

5. **Why check `isinstance(value, bool)` separately when validating `"integer"` arguments?**
   <details><summary>Show Answer</summary>In Python, <code>bool</code> is a subclass of <code>int</code>, so <code>isinstance(True, int)</code> evaluates to <code>True</code> unless you explicitly guard against it.</details>

### Mini Extension Challenge
Add a **third MCP tool** `list_incidents` (taking an optional `severity: string` argument) to `build_ops_server()`, and verify via `MCPClient` that both `list_incidents()` with `{}` and `list_incidents({"severity": "sev1"})` pass schema validation.

---

## Run Commands

Run from the repository root (`learn-python-with-agentic-ai-`):

```bash
python3 module_15_graphs_mcp_and_hitl/lessons/lesson_70_mcp_servers_and_clients/example_70.py
python3 module_15_graphs_mcp_and_hitl/lessons/lesson_70_mcp_servers_and_clients/exercise_70.py
python3 module_15_graphs_mcp_and_hitl/lessons/lesson_70_mcp_servers_and_clients/solution_70.py
```
