# Lesson 49 Example: Closures, Decorators (@tool) & Event Generators
# Builds a reusable @tool registration decorator, a logging decorator with functools.wraps,
# and a lazy step-event generator using `yield` and `next()`.

from collections.abc import Callable, Iterator
from functools import wraps
from typing import Any


# --- 1. Closure Example: Counter Factory ---
def make_step_counter(start: int = 1) -> Callable[[], int]:
    """Return a function that remembers and increments `count` across calls."""
    count = start - 1

    def next_step() -> int:
        nonlocal count
        count += 1
        return count

    return next_step


# --- 2. Simple Decorator with functools.wraps ---
def log_call(fn: Callable[..., Any]) -> Callable[..., Any]:
    """Wrap any function to print its call name and return value."""

    @wraps(fn)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        print(f"  [TRACE] calling {fn.__name__}(args={args}, kwargs={kwargs})")
        result = fn(*args, **kwargs)
        print(f"  [TRACE] {fn.__name__} -> {result!r}")
        return result

    return wrapper


# --- 3. Parameterized Decorator: @tool(name=..., desc=...) ---
TOOL_REGISTRY: dict[str, dict[str, Any]] = {}


def tool(name: str, desc: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """Register a Python function into TOOL_REGISTRY with metadata."""

    def decorator(fn: Callable[..., Any]) -> Callable[..., Any]:
        @wraps(fn)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            return fn(*args, **kwargs)

        TOOL_REGISTRY[name] = {
            "name": name,
            "desc": desc,
            "fn": wrapper,
        }
        return wrapper

    return decorator


@tool(name="add_numbers", desc="Add two integers together.")
@log_call
def add_numbers(a: int, b: int) -> int:
    """Return the sum of a and b."""
    return a + b


@tool(name="word_count", desc="Count whitespace-separated words in text.")
def word_count(text: str) -> int:
    """Return the number of words in text."""
    return len(text.split())


# --- 4. Lazy Step-Event Generator with `yield` ---
def run_agent_events(plan: list[tuple[str, dict[str, Any]]]) -> Iterator[dict[str, Any]]:
    """Yield one structured event per step instead of waiting for all steps to finish."""
    next_step = make_step_counter(start=1)
    yield {"step": next_step(), "type": "start", "total_planned": len(plan)}

    for tool_name, kwargs in plan:
        entry = TOOL_REGISTRY.get(tool_name)
        if entry is None:
            yield {"step": next_step(), "type": "error", "error": f"Unknown tool: {tool_name}"}
            return
        output = entry["fn"](**kwargs)
        yield {"step": next_step(), "type": "tool_result", "tool": tool_name, "output": output}

    yield {"step": next_step(), "type": "finish", "status": "ok"}


def main() -> None:
    print("=== Lesson 49: Closures, Decorators & Generators ===")
    print("Registered tools:", sorted(TOOL_REGISTRY.keys()))
    print("Preserved __name__:", add_numbers.__name__)
    print("Preserved __doc__:", add_numbers.__doc__)

    plan: list[tuple[str, dict[str, Any]]] = [
        ("add_numbers", {"a": 12, "b": 30}),
        ("word_count", {"text": "typed agent tools are reliable"}),
    ]

    events = run_agent_events(plan)
    print("First event via next():", next(events))
    print("Remaining events via for-loop:")
    for event in events:
        print(" ", event)


if __name__ == "__main__":
    main()
