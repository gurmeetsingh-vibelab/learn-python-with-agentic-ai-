# Lesson 30 Solution: First-Class Functions & Lambdas
# Reference solution using ONLY Modules 01-05 plus Lessons 27-30.


def build_registry(fn_ping, fn_lookup):
    """Return a dict mapping 'ping' -> fn_ping and 'lookup' -> fn_lookup (NO parentheses!)."""
    return {
        "ping": fn_ping,
        "lookup": fn_lookup,
    }


def call_registered_tool(registry, name, arg):
    """Look up name in registry; call it with arg or return 'UNKNOWN_TOOL: <name>'."""
    tool_fn = registry.get(name)
    if tool_fn is None:
        return f"UNKNOWN_TOOL: {name}"
    return tool_fn(arg)


def apply_formatter(value, formatter_fn):
    """Call formatter_fn with value and return the result."""
    return formatter_fn(value)


def sort_by_priority(items):
    """Return a new list of dicts sorted by item['priority'] highest first using lambda."""
    return sorted(items, key=lambda item: item["priority"], reverse=True)


# ================= CHECKS =================
print("=== Lesson 30 Solution Checks ===")


def sample_ping(host):
    return f"pong:{host}"


def sample_lookup(key):
    return f"value:{key}"


reg = build_registry(sample_ping, sample_lookup)
if reg.get("ping") is sample_ping and reg.get("lookup") is sample_lookup:
    print("[PASS] Task 1: build_registry stores function objects without calling them.")
else:
    print(f"[FAIL] Task 1: got {reg}.")

r_ok = call_registered_tool(reg, "ping", "api")
r_bad = call_registered_tool(reg, "drop", "db")
if r_ok == "pong:api" and r_bad == "UNKNOWN_TOOL: drop":
    print("[PASS] Task 2: call_registered_tool dispatches cleanly and handles unknown names.")
else:
    print(f"[FAIL] Task 2: got r_ok={r_ok!r}, r_bad={r_bad!r}.")

fmt_res = apply_formatter("  alert  ", lambda text: text.strip().upper())
if fmt_res == "ALERT":
    print("[PASS] Task 3: apply_formatter invokes the passed function.")
else:
    print(f"[FAIL] Task 3: expected 'ALERT', got {fmt_res!r}.")

raw_items = [
    {"id": "low", "priority": 1},
    {"id": "high", "priority": 5},
    {"id": "mid", "priority": 3},
]
sorted_items = sort_by_priority(raw_items)
if [item["id"] for item in sorted_items] == ["high", "mid", "low"]:
    print("[PASS] Task 4: sort_by_priority ranks highest priority first via lambda.")
else:
    print(f"[FAIL] Task 4: got {sorted_items}.")
