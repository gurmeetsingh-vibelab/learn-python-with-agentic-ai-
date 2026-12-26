# Lesson 28 Example: Arguments, Defaults, Tuple Returns & *args/**kwargs
# Uses only concepts from Modules 01-05 plus Lessons 27-28.


def build_tool_call(tool_name, target, timeout_sec=10, dry_run=True):
    """Build a configurable tool-call dictionary with sensible defaults."""
    return {
        "tool": tool_name,
        "target": target,
        "timeout_sec": timeout_sec,
        "dry_run": dry_run,
    }


def decide_next_action(ticket_text):
    """Return an (action, target) tuple for a support ticket."""
    lowered = ticket_text.lower()
    if "503" in lowered or "outage" in lowered:
        return ("check_health", "checkout")
    if "invoice" in lowered or "refund" in lowered:
        return ("lookup_billing", "account")
    return ("reply_general", "user")


def unsafe_add_note(note, history=[]):
    """BUGGY pattern: a mutable default list is shared across every call!"""
    history.append(note)
    return history


def safe_add_note(note, history=None):
    """SAFE pattern: default to None and create a fresh list inside the function."""
    if history is None:
        history = []
    history.append(note)
    return history


def summarize_checks(*checks, agent_name="SupportBot", **options):
    """Collect extra check names (*args) and keyword options (**kwargs)."""
    return {
        "agent": agent_name,
        "checks": checks,
        "options": options,
    }


# 1. Positional vs keyword arguments & defaults
print("=== Positional, Keyword & Default Arguments ===")
print(build_tool_call("check_health", "checkout"))
print(build_tool_call("restart_worker", "payments", dry_run=False, timeout_sec=30))
print()

# 2. Returning tuples & unpacking
print("=== Returning & Unpacking (action, target) ===")
action, target = decide_next_action("HTTP 503 outage on checkout page")
print(f"Chosen action={action!r}, target={target!r}")
print()

# 3. Mutable default trap vs safe None default
print("=== Mutable Default Trap ===")
print("unsafe call 1:", unsafe_add_note("first ticket"))
print("unsafe call 2:", unsafe_add_note("second ticket"))
print("safe call 1  :", safe_add_note("first ticket"))
print("safe call 2  :", safe_add_note("second ticket"))
print()

# 4. *args and **kwargs
print("=== *args and **kwargs ===")
summary = summarize_checks("health", "billing", "latency", region="in-west", retries=2)
print(summary)
