# Lesson 49 Solution: Closures, Decorators & Generators

from collections.abc import Callable, Iterator
from functools import wraps
from typing import Any


# --- Task 1: Closure factory ---
def make_prefixer(prefix: str) -> Callable[[str], str]:
    def add_prefix(text: str) -> str:
        return f"{prefix}{text}"

    return add_prefix


# --- Task 2: Decorator preserving metadata with @wraps ---
def shout(fn: Callable[..., str]) -> Callable[..., str]:
    @wraps(fn)
    def wrapper(*args: Any, **kwargs: Any) -> str:
        return fn(*args, **kwargs).upper()

    return wrapper


# --- Task 3: Parameterized @register_tool decorator ---
def register_tool(registry: dict[str, Callable[..., Any]], tool_name: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    def decorator(fn: Callable[..., Any]) -> Callable[..., Any]:
        registry[tool_name] = fn
        return fn

    return decorator


# --- Task 4: Lazy event generator with yield ---
def stream_items(items: list[str]) -> Iterator[dict[str, object]]:
    for i, value in enumerate(items):
        yield {"index": i, "item": value}


# ================= CHECKS (do not edit below) =================
print("=== Lesson 49 Exercise Checks ===")

tagger = make_prefixer("[AGENT] ")
if tagger("ready") == "[AGENT] ready" and make_prefixer("-> ")("go") == "-> go":
    print("[PASS] Task 1: make_prefixer closure captured prefix cleanly.")
else:
    print(f"[FAIL] Task 1: unexpected output {tagger('ready')!r}.")

@shout
def greet(name: str) -> str:
    """Return a friendly greeting."""
    return f"hello {name}"

if greet("ada") == "HELLO ADA" and greet.__name__ == "greet" and greet.__doc__ == "Return a friendly greeting.":
    print("[PASS] Task 2: @shout uppercased output and preserved __name__/__doc__.")
else:
    print(f"[FAIL] Task 2: out={greet('ada')!r}, __name__={greet.__name__!r}, __doc__={greet.__doc__!r}.")

my_tools: dict[str, Callable[..., Any]] = {}
dec = register_tool(my_tools, "ping")

@dec
def ping_fn() -> str:
    return "pong"

if my_tools.get("ping") is ping_fn and ping_fn() == "pong":
    print("[PASS] Task 3: @register_tool registered ping_fn under 'ping'.")
else:
    print(f"[FAIL] Task 3: my_tools={my_tools!r}.")

gen = stream_items(["plan", "act", "finish"])
first = next(gen)
rest = list(gen)
if first == {"index": 0, "item": "plan"} and rest == [{"index": 1, "item": "act"}, {"index": 2, "item": "finish"}]:
    print("[PASS] Task 4: stream_items lazily yielded all events.")
else:
    print(f"[FAIL] Task 4: first={first!r}, rest={rest!r}.")
