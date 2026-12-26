# Lesson 30 Exercise: First-Class Functions & Lambdas
# Complete each function below using ONLY Modules 01-05 plus Lessons 27-30.


def build_registry(fn_ping, fn_lookup):
    """Return a dict mapping 'ping' -> fn_ping and 'lookup' -> fn_lookup (NO parentheses!)."""
    # TODO: Return the tool registry dict storing function objects as values.
    return {}


def call_registered_tool(registry, name, arg):
    """Look up name in registry; call it with arg or return 'UNKNOWN_TOOL: <name>'."""
    # TODO: Use registry.get(name). If None, return f"UNKNOWN_TOOL: {name}".
    # Otherwise return tool_fn(arg).
    return ""


def apply_formatter(value, formatter_fn):
    """Call formatter_fn with value and return the result."""
    # TODO: Return formatter_fn(value).
    return ""


def sort_by_priority(items):
    """Return a new list of dicts sorted by item['priority'] highest first using lambda."""
    # TODO: Return sorted(items, key=lambda ..., reverse=True).
    return []


# ================= CHECKS (do not edit below) =================
print("=== Lesson 30 Exercise Checks ===")


def sample_ping(host):
    return f"pong:{host}"


def sample_lookup(key):
    return f"value:{key}"


reg = build_registry(sample_ping, sample_lookup)
if reg == {}:
    print("[TODO] Task 1: build_registry still returns {}.")
elif reg.get("ping") is sample_ping and reg.get("lookup") is sample_lookup:
    print("[PASS] Task 1: build_registry stores function objects without calling them.")
else:
    print(f"[FAIL] Task 1: got {reg}.")

if reg == {}:
    print("[TODO] Task 2: complete Task 1 first to test call_registered_tool.")
else:
    r_ok = call_registered_tool(reg, "ping", "api")
    r_bad = call_registered_tool(reg, "drop", "db")
    if r_ok == "" and r_bad == "":
        print("[TODO] Task 2: call_registered_tool still returns ''.")
    elif r_ok == "pong:api" and r_bad == "UNKNOWN_TOOL: drop":
        print("[PASS] Task 2: call_registered_tool dispatches cleanly and handles unknown names.")
    else:
        print(f"[FAIL] Task 2: got r_ok={r_ok!r}, r_bad={r_bad!r}.")

fmt_res = apply_formatter("  alert  ", lambda text: text.strip().upper())
if fmt_res == "":
    print("[TODO] Task 3: apply_formatter still returns ''.")
elif fmt_res == "ALERT":
    print("[PASS] Task 3: apply_formatter invokes the passed function.")
else:
    print(f"[FAIL] Task 3: expected 'ALERT', got {fmt_res!r}.")

raw_items = [
    {"id": "low", "priority": 1},
    {"id": "high", "priority": 5},
    {"id": "mid", "priority": 3},
]
sorted_items = sort_by_priority(raw_items)
if sorted_items == []:
    print("[TODO] Task 4: sort_by_priority still returns [].")
elif [item["id"] for item in sorted_items] == ["high", "mid", "low"]:
    print("[PASS] Task 4: sort_by_priority ranks highest priority first via lambda.")
else:
    print(f"[FAIL] Task 4: got {sorted_items}.")
