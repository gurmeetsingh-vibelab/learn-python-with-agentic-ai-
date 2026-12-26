# Lesson 46 Solution: Type Hints, Unions & Literals

from collections.abc import Callable
from typing import Literal, get_type_hints

# --- Task 1: Define type aliases ---
Role = Literal["system", "user", "assistant", "tool"]
ToolFn = Callable[[dict[str, object]], dict[str, object]]


# --- Task 2: Annotate and implement normalize_tag ---
def normalize_tag(tag: str | None) -> str:
    if tag is None or not tag.strip():
        return "untagged"
    return tag.strip().lower()


# --- Task 3: Annotate and implement register_tool ---
def register_tool(registry: dict[str, ToolFn], name: str, fn: ToolFn) -> list[str]:
    registry[name] = fn
    return sorted(registry.keys())


# --- Task 4: Annotate and implement format_status ---
def format_status(status: Literal["ok", "retry", "error"], detail: str | None = None) -> str:
    prefix = f"[{status.upper()}]"
    return prefix if detail is None else f"{prefix} {detail}"


# ================= CHECKS (do not edit below) =================
print("=== Lesson 46 Exercise Checks ===")

if Role == Literal["system", "user", "assistant", "tool"] and ToolFn == Callable[[dict[str, object]], dict[str, object]]:
    print("[PASS] Task 1: Role and ToolFn type aliases defined correctly.")
else:
    print(f"[TODO] Task 1: update Role ({Role!r}) and ToolFn ({ToolFn!r}) aliases.")

hints_2 = get_type_hints(normalize_tag)
if (
    normalize_tag(None) == "untagged"
    and normalize_tag("  Urgent ") == "urgent"
    and normalize_tag("   ") == "untagged"
    and hints_2.get("tag") == (str | None)
    and hints_2.get("return") is str
):
    print("[PASS] Task 2: normalize_tag logic and annotations match.")
else:
    print(f"[FAIL] Task 2: check logic and hints ({hints_2!r}).")

reg: dict[str, Callable[[dict[str, object]], dict[str, object]]] = {}
sample_tool = lambda args: {"ok": True}  # noqa: E731
out_3 = register_tool(reg, "beta", sample_tool)
out_3b = register_tool(reg, "alpha", sample_tool)
hints_3 = get_type_hints(register_tool)
if out_3b == ["alpha", "beta"] and "return" in hints_3 and hints_3["return"] == list[str]:
    print("[PASS] Task 3: register_tool stores tools and returns sorted names with hints.")
else:
    print(f"[FAIL] Task 3: out={out_3b!r}, hints={hints_3!r}.")

hints_4 = get_type_hints(format_status)
if (
    format_status("ok") == "[OK]"
    and format_status("retry", "rate limited") == "[RETRY] rate limited"
    and hints_4.get("status") == Literal["ok", "retry", "error"]
    and hints_4.get("detail") == (str | None)
    and hints_4.get("return") is str
):
    print("[PASS] Task 4: format_status logic and Literal/Union hints match.")
else:
    print(f"[FAIL] Task 4: check logic and hints ({hints_4!r}).")
