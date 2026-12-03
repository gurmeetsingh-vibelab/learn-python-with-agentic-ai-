# Lesson 20: Core Python — Model Context Protocol (MCP) & JSON-RPC Tool Servers

---

## Part 1: Core Python — Decorators (`@tool`) & JSON-RPC 2.0 Envelopes

### Understanding Python Decorators (`@decorator`)
A **decorator** is simply a function that wraps or registers another function when Python defines it. You have already used `@dataclass`—now let's see how frameworks like `FastMCP` or `FastAPI` build `@server.tool()`!

```python
registry = {}

def register_tool(name: str):
    def decorator(fn):
        registry[name] = fn   # Save the function into registry!
        return fn             # Return the original function unchanged
    return decorator

@register_tool("ping")
def ping_service(host: str) -> str:
    return f"{host}: pong"
```
When Python reads `@register_tool("ping")`, it automatically inserts `ping_service` into `registry["ping"]`—zero manual boilerplate!

### What Is JSON-RPC 2.0?
JSON-RPC is a lightweight, language-neutral message format for calling functions across a process or network boundary (stdin/stdout, HTTP, or SSE):

- **Request:**
  ```json
  {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "ping", "arguments": {"host": "api"}}}
  ```
- **Success Response:**
  ```json
  {"jsonrpc": "2.0", "id": 1, "result": {"content": "api: pong"}}
  ```
- **Error Response:**
  ```json
  {"jsonrpc": "2.0", "id": 1, "error": {"code": -32601, "message": "Unknown tool 'drop_db'"}}
  ```

---

## Part 2: Why This Matters in Agentic AI

In early AI demos, developers dumped 15 raw Python functions directly into the same script as the LLM prompt. That caused three production headaches:
1. **Tight coupling:** Every agent had to re-implement database/Slack/GitHub tool connectors.
2. **Security blast radius:** Giving the agent process direct DB credentials meant prompt injection could access anything in-process.
3. **Context bloat:** Stuffing 50 tool schemas into every prompt wastes tokens.

### How MCP (Model Context Protocol) Solves This
**MCP** separates the **Agent ("Brain" / Client)** from independent **Tool Servers ("Hands" / MCP Server)**:
- An MCP Server exposes standardized JSON-RPC endpoints:
  - `tools/list` -> returns tool names, descriptions (from docstrings!), and parameter schemas.
  - `tools/call` -> validates arguments, runs the sandboxed tool, and returns structured content.
- An MCP Client (your agent runtime) discovers tools dynamically via `tools/list` and invokes them via `tools/call`—whether the server runs over `stdio` or HTTP/SSE!

In Python's official `mcp` package (`FastMCP`), you write `@mcp.tool()`; under the hood, it works exactly like the `MiniMCPServer` you build in this lesson!

---

## Part 3: Walkthrough of `example_20.py`

In [example_20.py](example_20.py):
1. **Part A (Simple Decorator + JSON-RPC Basics):** Uses a small `@register` decorator to auto-populate a dictionary of functions and formats a JSON-RPC request/response pair.
2. **Part B (`MiniMCPServer` & `MiniMCPClient`):**
   - Registers `read_metrics` and `query_logs` using `@server.tool(...)` (capturing `description`, `required_args`, and `risk_level`).
   - `MiniMCPClient` sends JSON-RPC requests for `tools/list`, a valid `tools/call`, and an invalid `tools/call` (missing required arg / unknown tool), showing clean JSON-RPC error codes without crashing!

---

## Part 4: Guide for `exercise_20.py`

Open [exercise_20.py](exercise_20.py) and complete `MCPToolServer`:
1. `tool(self, name, description)`: return a decorator that stores `{"name": name, "description": description, "fn": fn}` in `self._tools[name]` and returns `fn`.
2. `handle_request(self, request)`:
   - Read `req_id = request.get("id")` and `method = request.get("method")`.
   - If `method == "tools/list"`, return `{"jsonrpc": "2.0", "id": req_id, "result": {"tools": [...]}}`.
   - If `method == "tools/call"`, extract `params["name"]` and `params.get("arguments", {})`:
     - If unknown tool -> return JSON-RPC `"error"` with `code: -32602`.
     - Otherwise call `fn(**arguments)` (catching `TypeError` for bad args) and return `"result": {"content": output}`.
   - For any other method -> return `"error"` with `code: -32601`.

Run `example_20.py` and `exercise_20.py`:
```bash
python module_07_graphs_mcp_and_hitl/lessons/lesson_20_mcp_tool_servers_and_jsonrpc/example_20.py
python module_07_graphs_mcp_and_hitl/lessons/lesson_20_mcp_tool_servers_and_jsonrpc/exercise_20.py
```

---

## Common Pitfalls

1. **Decorator forgetting `return fn`:** If your decorator forgets `return fn`, the decorated function turns into `None` when called directly!
2. **Exposing raw tracebacks across RPC boundaries:** Return clean JSON-RPC error objects (`code`, `message`) instead of leaking internal stack traces or secrets to the agent.

### Quick Check Questions
1. How does `@server.tool()` avoid manually maintaining a separate registration table?
2. What are the two core MCP tool methods (`tools/...`)?
3. Why is decoupling tools into MCP servers safer than running everything inside one monolithic agent process?
