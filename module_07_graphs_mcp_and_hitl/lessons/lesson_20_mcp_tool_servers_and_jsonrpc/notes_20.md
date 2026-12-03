# Lesson 20: Model Context Protocol (MCP) & JSON-RPC Tool Servers

---

## Part 1: Core Python — Decorators with Arguments, Closures & JSON-RPC 2.0

### 1.1 How Python Decorators Work Under the Hood
A **decorator** is syntactic sugar: writing `@my_dec` above `def foo():` is identical to running `foo = my_dec(foo)` right after defining `foo`!

When a decorator accepts **arguments** (like `@server.tool("ping", risk="low")`), there are **three nested layers**:
1. Outer factory `tool(name, risk)` receives configuration and returns `decorator`.
2. Middle `decorator(fn)` receives the Python function `fn`, registers it inside `self._tools`, and **returns `fn` unchanged**!
3. Inner `fn` runs normally whenever called directly OR through the registry!

```python
class Registry:
    def __init__(self) -> None:
        self.tools = {}

    def tool(self, name: str):
        def decorator(fn):
            self.tools[name] = fn   # Side effect at definition time!
            return fn               # Preserve the original function!
        return decorator

reg = Registry()

@reg.tool("square")
def square(x: int) -> int:
    return x * x

print(square(5))               # 25 (still works normally!)
print(reg.tools["square"](5))  # 25 (also callable by name!)
```

### 1.2 Keyword Argument Unpacking (`**args`)
When a dictionary `args = {"a": 4, "b": 6}` arrives from JSON, Python's `**args` unpacks its keys into keyword arguments: `fn(**args)` is identical to `fn(a=4, b=6)`. If the JSON passes wrong or missing keys, Python raises `TypeError`—which a server catches and turns into a clean error response!

### 1.3 JSON-RPC 2.0 Message Format
JSON-RPC 2.0 is a minimal remote-procedure-call protocol over JSON strings (transportable over stdin/stdout, HTTP, or SSE):
- **Request:** `{"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "read_metrics", "arguments": {"service": "checkout"}}}`
- **Success Response:** `{"jsonrpc": "2.0", "id": 1, "result": {"content": "..."}}`
- **Error Response:** `{"jsonrpc": "2.0", "id": 1, "error": {"code": -32602, "message": "Invalid params"}}` (`-32601` = Method not found, `-32602` = Invalid params).

---

## Part 2: Why This Matters in Agentic AI

**Model Context Protocol (MCP)** has become the industry standard for connecting AI agents to tools, databases, and APIs:
- **Without MCP:** Every agent repo hardcodes custom Slack/Jira/Postgres wrappers directly in-process—creating tight coupling, credential sprawl, and massive prompt bloat.
- **With MCP:**
  - Tools live in isolated **MCP Servers** (the "hands") exposing `tools/list` (discovery) and `tools/call` (execution).
  - Agents act as **MCP Clients** (the "brain") communicating purely via JSON-RPC.
  - One GitHub MCP server or Postgres MCP server works across Claude, Gemini, LangGraph, Cursor, and your own Python agents!

Our `MiniMCPServer` mirrors Python's official **`FastMCP`** (`@mcp.tool()`).

---

## Part 3: Walkthrough of `example_20.py`

In [example_20.py](example_20.py):
1. **Part A (`Simple @decorator Basics`):** Uses `@command("hello")` to register `say_hello` into `commands["hello"]` automatically.
2. **Part B (`MiniMCPServer` & `MiniMCPClient`):**
   - `@server.tool("read_metrics", required_args=("service",), risk="low")` captures the function's docstring automatically (`fn.__doc__`) as the MCP tool description!
   - `MiniMCPClient` never touches `server._tools` directly—it serializes JSON-RPC strings via `_send(...)` and receives JSON-RPC responses back from `server.handle_json(...)`.
   - Tests 4 calls: `tools/list`, valid `tools/call`, missing argument (`error -32602`), and unknown tool (`error -32602`).

---

## Part 4: Guide for `exercise_20.py`

In [exercise_20.py](exercise_20.py), complete `MCPToolServer`:
1. **`tool(self, name, description)`**
   - Define `def decorator(fn):`, store `self._tools[name] = {"name": name, "description": description, "fn": fn}`, and `return fn`.
2. **`handle_request(self, request)`**
   - Handle `"tools/list"` -> return `{"jsonrpc": "2.0", "id": req_id, "result": {"tools": [...]}}` (note: do **not** include the Python `"fn"` object inside the JSON-serializable tools list!).
   - Handle `"tools/call"` -> look up tool; if missing return `error` with `code: -32602`; call `fn(**args)` inside `try / except TypeError` and return `result: {"content": output}`.
   - Any other method -> return `error` with `code: -32601`.

Run both files:
```bash
python module_07_graphs_mcp_and_hitl/lessons/lesson_20_mcp_tool_servers_and_jsonrpc/example_20.py
python module_07_graphs_mcp_and_hitl/lessons/lesson_20_mcp_tool_servers_and_jsonrpc/exercise_20.py
```

---

## Common Pitfalls

1. **Forgetting `return fn` inside a decorator:** Causes the decorated function name to become `None`!
2. **Putting non-JSON-serializable function objects into `tools/list` results:** Only serialize `name`, `description`, and schema metadata (`dict`/`list`/`str`), never the Python callable itself.
3. **Not catching `TypeError` on `fn(**args)`:** Missing or unexpected JSON arguments from an LLM raise `TypeError`—catch it and return JSON-RPC error `-32602`.

### Quick Check Questions
1. Why does `@server.tool("ping")` require 3 nested function levels (`tool -> decorator -> fn`)? *(Answer: Because `@server.tool("ping")` is called with arguments first, returning the decorator that then receives `fn`.)*
2. What do `tools/list` and `tools/call` do in MCP? *(Answer: `tools/list` discovers available tool schemas; `tools/call` executes a named tool with arguments.)*
3. Why does MCP separate the agent "brain" from tool "hands"? *(Answer: Security isolation, reusability across agents, and cleaner context management.)*
