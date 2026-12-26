# Lesson 49 Exercise: Closures, Decorators & Generators
# Complete each # TODO item using closures, @wraps, parameterized decorators, and yield.
# Run this file until every check at the bottom prints [PASS]!

from functools import wraps


# --- Task 1: Closure factory ---
# TODO: Return an inner function add_prefix(text: str) -> str that remembers prefix
# and returns f"{prefix}{text}".
def make_prefixer(prefix: str):
    return None


# --- Task 2: Decorator preserving metadata with @wraps ---
# TODO: Wrap fn using @wraps(fn), uppercase the string returned by fn(*args, **kwargs).
def shout(fn):
    return fn


# --- Task 3: Parameterized @register_tool decorator ---
# TODO: Given registry dict and tool_name str, return a decorator that registers fn
# into registry[tool_name] = fn and returns fn unchanged (metadata preserved).
def register_tool(registry: dict, tool_name: str):
    return None


# --- Task 4: Lazy event generator with yield ---
# TODO: Yield one dict per item in items: {"index": i, "item": value} starting at i = 0.
def stream_items(items: list[str]):
    return None


# ================= CHECKS (do not edit below) =================
print("=== Lesson 49 Exercise Checks ===")

# Task 1
tagger = make_prefixer("[AGENT] ")
if tagger is None:
    print("[TODO] Task 1: make_prefixer returned None.")
elif tagger("ready") == "[AGENT] ready" and make_prefixer("-> ")("go") == "-> go":
    print("[PASS] Task 1: make_prefixer closure captured prefix cleanly.")
else:
    print(f"[FAIL] Task 1: unexpected output {tagger('ready')!r}.")

# Task 2
@shout
def greet(name: str) -> str:
    """Return a friendly greeting."""
    return f"hello {name}"

if greet("ada") == "HELLO ADA" and greet.__name__ == "greet" and greet.__doc__ == "Return a friendly greeting.":
    print("[PASS] Task 2: @shout uppercased output and preserved __name__/__doc__.")
elif greet("ada") == "hello ada":
    print("[TODO] Task 2: implement @shout wrapper returning uppercase.")
else:
    print(f"[FAIL] Task 2: out={greet('ada')!r}, __name__={greet.__name__!r}, __doc__={greet.__doc__!r}.")

# Task 3
my_tools: dict = {}
dec = register_tool(my_tools, "ping")
if dec is None:
    print("[TODO] Task 3: register_tool returned None.")
else:
    @dec
    def ping_fn() -> str:
        return "pong"

    if my_tools.get("ping") is ping_fn and ping_fn() == "pong":
        print("[PASS] Task 3: @register_tool registered ping_fn under 'ping'.")
    else:
        print(f"[FAIL] Task 3: my_tools={my_tools!r}.")

# Task 4
gen = stream_items(["plan", "act", "finish"])
if gen is None:
    print("[TODO] Task 4: stream_items returned None.")
else:
    first = next(gen)
    rest = list(gen)
    if first == {"index": 0, "item": "plan"} and rest == [{"index": 1, "item": "act"}, {"index": 2, "item": "finish"}]:
        print("[PASS] Task 4: stream_items lazily yielded all events.")
    else:
        print(f"[FAIL] Task 4: first={first!r}, rest={rest!r}.")
