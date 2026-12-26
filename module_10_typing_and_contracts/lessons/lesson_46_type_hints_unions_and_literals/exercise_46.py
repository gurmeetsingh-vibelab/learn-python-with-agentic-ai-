# Lesson 46 Exercise: Type Hints, Unions & Literals
# Complete each # TODO item with accurate Python 3.11+ type hints and logic.
# Run this file until every check at the bottom prints [PASS]!

from collections.abc import Callable
from typing import Literal, get_type_hints

# --- Task 1: Define type aliases ---
# TODO: Replace `object` with:
#   - Role = Literal["system", "user", "assistant", "tool"]
#   - ToolFn = Callable[[dict[str, object]], dict[str, object]]
Role = object
ToolFn = object


# --- Task 2: Annotate and implement normalize_tag ---
# TODO: Add type hints: (tag: str | None) -> str
# Return "untagged" when tag is None or blank after stripping; otherwise lowercase stripped tag.
def normalize_tag(tag):
    return None


# --- Task 3: Annotate and implement register_tool ---
# TODO: Add type hints: (registry: dict[str, ToolFn], name: str, fn: ToolFn) -> list[str]
# Store fn under name in registry and return sorted list of all registered tool names.
def register_tool(registry, name, fn):
    return None


# --- Task 4: Annotate and implement format_status ---
# TODO: Add type hints: (status: Literal["ok", "retry", "error"], detail: str | None = None) -> str
# Return "[OK]" if detail is None, or "[OK] detail" if detail is provided (uppercased status in brackets).
def format_status(status, detail=None):
    return None


# ================= CHECKS (do not edit below) =================
print("=== Lesson 46 Exercise Checks ===")

# Task 1
if Role == Literal["system", "user", "assistant", "tool"] and ToolFn == Callable[[dict[str, object]], dict[str, object]]:
    print("[PASS] Task 1: Role and ToolFn type aliases defined correctly.")
else:
    print(f"[TODO] Task 1: update Role ({Role!r}) and ToolFn ({ToolFn!r}) aliases.")

# Task 2
hints_2 = get_type_hints(normalize_tag)
if normalize_tag(None) is None:
    print("[TODO] Task 2: normalize_tag returned None.")
elif (
    normalize_tag(None) == "untagged"
    and normalize_tag("  Urgent ") == "urgent"
    and normalize_tag("   ") == "untagged"
    and hints_2.get("tag") == (str | None)
    and hints_2.get("return") is str
):
    print("[PASS] Task 2: normalize_tag logic and annotations match.")
else:
    print(f"[FAIL] Task 2: check logic and hints ({hints_2!r}).")

# Task 3
reg: dict[str, Callable[[dict[str, object]], dict[str, object]]] = {}
sample_tool = lambda args: {"ok": True}  # noqa: E731
out_3 = register_tool(reg, "beta", sample_tool)
if out_3 is None:
    print("[TODO] Task 3: register_tool returned None.")
else:
    out_3b = register_tool(reg, "alpha", sample_tool)
    hints_3 = get_type_hints(register_tool)
    if out_3b == ["alpha", "beta"] and "return" in hints_3 and hints_3["return"] == list[str]:
        print("[PASS] Task 3: register_tool stores tools and returns sorted names with hints.")
    else:
        print(f"[FAIL] Task 3: out={out_3b!r}, hints={hints_3!r}.")

# Task 4
hints_4 = get_type_hints(format_status)
if format_status("ok") is None:
    print("[TODO] Task 4: format_status returned None.")
elif (
    format_status("ok") == "[OK]"
    and format_status("retry", "rate limited") == "[RETRY] rate limited"
    and hints_4.get("status") == Literal["ok", "retry", "error"]
    and hints_4.get("detail") == (str | None)
    and hints_4.get("return") is str
):
    print("[PASS] Task 4: format_status logic and Literal/Union hints match.")
else:
    print(f"[FAIL] Task 4: check logic and hints ({hints_4!r}).")
