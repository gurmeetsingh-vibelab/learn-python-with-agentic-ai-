# Lesson 20: Model Context Protocol (MCP) & JSON-RPC Tool Servers

Imagine building five different AI assistants—a CLI triage agent, a Slack bot, a web copilot, a code reviewer, and a LangGraph incident responder—all needing access to Jira, GitHub, and production metrics. If every agent hardcodes its own custom Python functions and API tokens directly inside its own process, you end up duplicating tool wrappers five times and leaking credentials everywhere.

**Model Context Protocol (MCP)** solves this by splitting tools out into standalone **MCP Servers** (the "hands") that speak a universal JSON-RPC 2.0 protocol to any **MCP Client** (the "brain"). In this lesson, you will build both sides from scratch using Python decorators, `@dataclass`, `**kwargs` unpacking, and `json`.

---

## Glossary: Key Terms Used in This Lesson (With Explanations & Examples)

| Term | Plain-English Explanation | Concrete Example |
| :--- | :--- | :--- |
| `@decorator` with Args | A 3-layer function pattern where calling `@server.tool("ping")` first returns a `decorator(fn)` that registers `fn` and returns `fn` unchanged. | `@server.tool("read_metrics", required_args=("service",))` |
| Closure | An inner function that remembers and accesses variables from its enclosing outer function even after the outer function has finished returning. | `decorator(fn)` remembers `name`, `risk`, and `self` |
| `fn.__doc__` | Special Python attribute storing the docstring text written at the top of a function, or `None` if no docstring exists. | `desc = (fn.__doc__ or "").strip()` |
| `**args` (Kwargs Unpacking) | Expands a dictionary's key-value pairs into named keyword arguments when calling a function. | `spec.fn(**{"service": "checkout"})` -> `spec.fn(service="checkout")` |
| `TypeError` | Python exception raised when a function receives missing, extra, or wrongly named arguments during `fn(**args)`. | `except TypeError as exc:` returns error `-32602` |
| JSON-RPC 2.0 Envelope | A lightweight standard JSON object format for remote calls containing `"jsonrpc": "2.0"`, `"id"`, `"method"`/`"params"`, or `"result"`/`"error"`. | `{"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}` |
| `-32601` & `-32602` | Standard JSON-RPC 2.0 error codes: `-32601` means **Method not found** (bad RPC method); `-32602` means **Invalid params** (missing/unknown tool or args). | `{"code": -32602, "message": "Unknown tool 'drop_db'"}` |
| `tools/list` vs. `tools/call` | The two core MCP operations: `tools/list` discovers available tool schemas; `tools/call` executes a named tool with JSON arguments. | `client._send("tools/call", {"name": "read_metrics", ...})` |
| `@dataclass` | A Python decorator from `dataclasses` that automatically generates `__init__`, `__repr__`, and field storage from type-annotated attributes. | `@dataclass class MCPToolDef:` |
| `Callable[..., str]` | A type hint describing any function accepting arbitrary arguments (`...`) that returns a `str`. | `fn: Callable[..., str]` |
| `tuple[str, ...]` | A type hint for a tuple containing zero or more `str` elements (variable length, unlike fixed `tuple[str, int]`). | `required_args: tuple[str, ...] = ()` |
| `dict[str, object] \| None` | A Python 3.10+ union type hint meaning a value may be either a `dict[str, object]` or `None`. | `params: dict[str, object] \| None = None` |
| List Comprehension | A compact `[expr for item in iterable if cond]` expression that builds a new list in one readable line. | `[a for a in spec.required_args if a not in args]` |
| Short-Circuit `or` Fallback | Evaluates `a or b` and returns `b` whenever `a` is falsy (`None`, `""`, `{}`), preventing `AttributeError` or `None` surprises. | `params or {}` or `(fn.__doc__ or "").strip()` |
| `json.dumps` / `json.loads` | Converts Python dicts/lists into a JSON text string (`dumps`) and parses a JSON text string back into Python objects (`loads`). | `req = json.dumps({...}); data = json.loads(raw)` |
| Brain / Hands Decoupling | Architecture separating agent reasoning (MCP Client) from tool execution & credentials (MCP Server) over a clean JSON boundary. | `MiniMCPClient` never accesses `server._tools` directly |

---

## Part 1: Core Python — Every Concept & Syntax Used in Lesson 20

### 1.1 Decorators Without vs. With Arguments (`@decorator` & Closures)
At its core, a Python **decorator** is syntactic sugar: writing `@my_dec` above `def foo():` tells Python to run `foo = my_dec(foo)` immediately after `foo` is defined.

When a decorator takes **arguments**—like `@server.tool("read_metrics", risk="low")`—Python actually runs **two calls in a row**:
1. First, `server.tool("read_metrics", risk="low")` runs and returns an inner function `decorator`.
2. Next, Python immediately calls `decorator(read_metrics)` with the decorated function `fn`.
3. `decorator` registers `fn` in `self._tools` (a side effect at definition time!) and **must `return fn`** so the original function remains callable by its normal Python name.

```python
class Registry:
    def __init__(self) -> None:
        self.tools: dict[str, object] = {}

    def tool(self, name: str):
        # `decorator` is a closure: it captures `self` and `name` from `tool()`.
        def decorator(fn):
            self.tools[name] = fn
            return fn  # Returning `fn` keeps `square(5)` working normally!
        return decorator

reg = Registry()

@reg.tool("square")
def square(x: int) -> int:
    return x * x

print(square(5))               # 25 (normal Python call still works)
print(reg.tools["square"](5))  # 25 (registry lookup also works)
```

Notice what happens if you forget `return fn`: `square` becomes `None`, and calling `square(5)` crashes with `TypeError: 'NoneType' object is not callable`! Why does `decorator` still remember `self` and `name` even after `reg.tool("square")` has already returned? Because of a **closure**—Python bundles the enclosing local variables (`self`, `name`, `required_args`, `risk`) together with the inner function object.

### 1.2 Reading Docstrings (`fn.__doc__`) and Short-Circuit `or` Chains
Every Python function stores its triple-quoted docstring in a special dunder ("double underscore") attribute: `fn.__doc__`. If no docstring was written, `fn.__doc__` is `None`. Look at how `MiniMCPServer.tool` turns that into a reliable tool description:

```python
desc = (fn.__doc__ or "").strip() or f"Execute {name}"
```

Let's trace this left to right:
1. If `fn.__doc__` is `None`, `None or ""` evaluates to `""` so `.strip()` never crashes with `AttributeError: 'NoneType' object has no attribute 'strip'`.
2. `.strip()` removes leading/trailing spaces and newlines from multi-line docstrings.
3. If the stripped string is empty (`""`, which is falsy in Python), `"" or f"Execute {name}"` falls back to `"Execute read_metrics"`.

### 1.3 `@dataclass`, `tuple[str, ...]`, and `Callable[..., str]`
Instead of storing raw nested dictionaries inside `MiniMCPServer._tools`, `example_20.py` defines a typed record using `@dataclass`:

```python
from dataclasses import dataclass
from typing import Callable

@dataclass
class MCPToolDef:
    name: str
    description: str
    required_args: tuple[str, ...]
    risk: str
    fn: Callable[..., str]
```

- **`@dataclass`** writes `__init__(self, name, description, required_args, risk, fn)` and a readable `__repr__` automatically, saving boilerplate.
- **`tuple[str, ...]`**: Adding `, ...` (ellipsis) inside `tuple[...]` means "zero or more `str` items" (e.g., `()`, `("service",)`, or `("env", "region")`). Watch out for Python's 1-item tuple syntax: `("service",)` needs a trailing comma! Without that comma, `("service")` is just a plain `str` in parentheses.
- **`Callable[..., str]`**: Inside `Callable`, the ellipsis `...` means "accepts any parameter signature," while `str` after the comma specifies the return type.

### 1.4 Unpacking JSON Dictionaries with `**args` & Catching `TypeError`
When a JSON-RPC client sends `{"service": "checkout"}`, `json.loads(...)` gives you a Python `dict`. How do you call a Python function whose parameter names match the keys of that dict? With **`**` keyword argument unpacking**:

```python
def read_metrics(service: str) -> str:
    return f"{service}: ok"

args = {"service": "checkout"}
result = read_metrics(**args)   # Identical to: read_metrics(service="checkout")
```

If an LLM hallucinates an extra key (`{"srv": "checkout"}`) or omits a required parameter (`{}`), `fn(**args)` raises Python's **`TypeError`**. A production tool server catches `TypeError` (`except TypeError as exc:`) and translates it into a structured JSON-RPC `-32602` error response so the server never crashes and the LLM can read the message and fix its call.

### 1.5 List Comprehensions, Union Types (`| None`), and `json.dumps` / `json.loads`
`example_20.py` uses two concise list comprehensions inside `handle_json`:

```python
# Build JSON-safe schemas for every registered tool (explicitly omitting `t.fn`!):
listed = [
    {"name": t.name, "description": t.description, "required_args": list(t.required_args), "risk": t.risk}
    for t in self._tools.values()
]

# Find required argument names missing from the caller's `args` dict:
missing = [arg for arg in spec.required_args if arg not in args]
```

In `MiniMCPClient._send`:
```python
def _send(self, method: str, params: dict[str, object] | None = None) -> dict[str, object]:
    ...
    req = json.dumps({"jsonrpc": "2.0", "id": self._next_id, "method": method, "params": params or {}})
    raw_resp = self._server.handle_json(req)
    return dict(json.loads(raw_resp))
```

- **`dict[str, object] | None = None`**: Python 3.10+ union syntax (`|` means "or"). Callers can omit `params` (`self._send("tools/list")`), in which case `params` defaults to `None` and `params or {}` substitutes `{}`.
- **Why `json.dumps` -> `handle_json` -> `json.loads`?** Serializing to a JSON string and parsing it back enforces a real wire boundary: if you accidentally put a raw Python function object (`t.fn`) inside `tools/list`, `json.dumps` immediately catches the mistake with `TypeError: Object of type function is not JSON serializable`.

### 1.6 JSON-RPC 2.0 Message Format & Standard Error Codes
JSON-RPC 2.0 is a minimal, transport-agnostic protocol (it works identically over stdin/stdout pipes, HTTP POST, or SSE streams):

- **Request:**
  `{"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "read_metrics", "arguments": {"service": "checkout"}}}`
- **Success Response:**
  `{"jsonrpc": "2.0", "id": 2, "result": {"content": "checkout: error_rate=11%, p95=610ms"}}`
- **Error Response:**
  `{"jsonrpc": "2.0", "id": 3, "error": {"code": -32602, "message": "Missing required args: ['service']"}}`

Two reserved error codes you use in Lesson 20:
- **`-32601` (Method not found):** The `"method"` field itself is unsupported (not `"tools/list"` or `"tools/call"`).
- **`-32602` (Invalid params):** The method exists (`"tools/call"`), but the tool name is unknown or its arguments are missing/invalid.

---

## Part 2: Agentic AI Concepts Explained Simply

### 2.1 The "Brain" vs. "Hands" Problem
Without a shared protocol, every AI framework requires custom tool bindings:
- Agent A (LangGraph) wraps Slack in a LangChain `@tool`.
- Agent B (CLI script) writes its own Slack helper.
- Agent C (IDE copilot) cannot reuse either of them—and every agent holds Slack tokens in its own memory.

### 2.2 How MCP Solves It (Mapping to `FastMCP`)
**MCP** standardizes the boundary between **MCP Clients (the brain)** and **MCP Servers (the hands)**:

```text
┌─────────────────────────┐   JSON-RPC 2.0 ("tools/list", "tools/call")   ┌─────────────────────────┐
│  Agent / MiniMCPClient  │ ────────────────────────────────────────────▶ │     MiniMCPServer       │
│        ("Brain")        │ ◀──────────────────────────────────────────── │        ("Hands")        │
│  Decides WHICH tool     │    JSON-safe schemas & tool output strings    │  Owns credentials,      │
│  and WHEN to call it    │                                               │  validation & execution │
└─────────────────────────┘                                               └─────────────────────────┘
```

1. **Dynamic Discovery (`tools/list`):** At startup, the client asks the server what tools exist, their descriptions (from `fn.__doc__`), required arguments, and metadata like `risk="low"` or `risk="high"`—no hardcoded tool list in the agent!
2. **Typed Execution (`tools/call`):** When the LLM emits a tool call, the client sends a JSON-RPC request; the server validates inputs, runs the Python function, and returns serialized output (or a structured JSON-RPC error the LLM can read and self-correct from).
3. **Security & Risk Metadata:** Notice `risk="high"` on `restart_service` in `example_20.py`. In Lesson 21, you will see how the agent runtime inspects that metadata to pause for **Human-in-the-Loop (HITL)** approval before running high-risk tools!

| Our `MiniMCPServer` (Lesson 20) | Official Python `FastMCP` |
| :--- | :--- |
| `server = MiniMCPServer("ops-tools-mcp")` | `mcp = FastMCP("ops-tools-mcp")` |
| `@server.tool("read_metrics", ...)` | `@mcp.tool()` |
| `fn.__doc__` -> tool description | Function docstring -> MCP schema description |
| `"tools/list"` & `"tools/call"` JSON-RPC | Built-in MCP `list_tools` & `call_tool` handlers |

### 2.3 Runnable Examples in Action

**Example 1: Registering Tools, Discovering Schemas (`tools/list`), and Calling a Tool (`tools/call`)**
```python
from example_20 import MiniMCPClient, MiniMCPServer

srv = MiniMCPServer("support-mcp")

@srv.tool("lookup_order", required_args=("order_id",), risk="low")
def lookup_order(order_id: str) -> str:
    """Look up order status and shipping carrier by order ID."""
    return f"Order {order_id}: shipped via BlueDart"

@srv.tool("issue_refund", required_args=("order_id", "amount"), risk="high")
def issue_refund(order_id: str, amount: int) -> str:
    """Refund a customer order (requires HITL approval)."""
    return f"Refunded ${amount} for {order_id}"

client = MiniMCPClient(srv)
tools = client.list_tools()
print("Discovered:", [(t["name"], t["risk"]) for t in tools])
print("Order call:", client.call_tool("lookup_order", {"order_id": "ORD-42"}))
```
Output:
```text
Discovered: [('lookup_order', 'low'), ('issue_refund', 'high')]
Order call: {'jsonrpc': '2.0', 'id': 2, 'result': {'content': 'Order ORD-42: shipped via BlueDart'}}
```

**Example 2: Structured JSON-RPC Errors (`-32601` Method Not Found vs. `-32602` Invalid Params)**
```python
# Continuing with `client` from Example 1:
print("Unknown method:", client._send("resources/list"))
print("Missing args  :", client.call_tool("issue_refund", {"order_id": "ORD-42"}))
```
Output:
```text
Unknown method: {'jsonrpc': '2.0', 'id': 3, 'error': {'code': -32601, 'message': "Unknown method 'resources/list'"}}
Missing args  : {'jsonrpc': '2.0', 'id': 4, 'error': {'code': -32602, 'message': "Missing required args: ['amount']"}}
```

---

## Practice: Run the Example & Exercise

Run the worked example first to see decorator registration and JSON-RPC 2.0 round-trips in action, then complete `MCPToolServer` in the exercise file until all 5 checks pass:

```bash
python module_07_graphs_mcp_and_hitl/lessons/lesson_20_mcp_tool_servers_and_jsonrpc/example_20.py
python module_07_graphs_mcp_and_hitl/lessons/lesson_20_mcp_tool_servers_and_jsonrpc/exercise_20.py
```

---

## Common Pitfalls

1. **Forgetting `return fn` inside `decorator(fn)`:** Replaces the decorated function with `None`, breaking both direct calls (`add(2, 3)`) and Check 1.
2. **Returning `"fn"` inside `tools/list`:** Clients (and `json.dumps`) cannot serialize Python function objects—only return JSON-safe schema fields (`name`, `description`, etc.).
3. **Mixing up `-32601` and `-32602`:** Use `-32601` when the JSON-RPC `"method"` itself is unknown, and `-32602` when `"method"` is `"tools/call"` but the tool name or arguments are invalid.
4. **Skipping `try / except TypeError` around `fn(**args)`:** When an LLM supplies wrong parameter names or misses an argument, `**args` raises `TypeError`; catch it and return `-32602` instead of crashing the server.

### Quick Check Questions
1. Why does `@server.tool("read_metrics")` need three nested levels (`tool -> decorator -> fn`) while `@dataclass` only needs two? *(Answer: `@server.tool("read_metrics")` is called with arguments first to produce a decorator, which then receives `fn`; `@dataclass` takes the class directly without an extra configuration call.)*
2. What happens if `decorator(fn)` stores `fn` in `self._tools` but forgets `return fn`? *(Answer: The function variable name in the module gets rebound to `None`, so calling the function directly raises `TypeError`.)*
3. Why does `MiniMCPClient._send` serialize with `json.dumps` and deserialize with `json.loads` even when both client and server run in the same script? *(Answer: It enforces a strict JSON-only boundary so non-serializable objects like Python callables cannot accidentally leak across the MCP interface.)*
4. What is the difference between JSON-RPC error codes `-32601` and `-32602`? *(Answer: `-32601` means the RPC method itself is not found, whereas `-32602` means invalid parameters such as an unknown tool name or wrong arguments.)*
5. How does MCP decouple an agent's "brain" from its "hands"? *(Answer: The agent client discovers schemas via `tools/list` and invokes tools via `tools/call` over JSON-RPC, while the MCP server isolates credentials, validation, and execution.)*
