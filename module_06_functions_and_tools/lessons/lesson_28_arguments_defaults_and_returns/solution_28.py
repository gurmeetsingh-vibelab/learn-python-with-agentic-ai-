# Lesson 28 Solution: Arguments, Defaults & Tuple Returns
# Reference solution using ONLY Modules 01-05 plus Lessons 27-28.


def configure_search_tool(query, max_results=3, include_archived=False):
    """Return a dict with keys 'query' (stripped), 'max_results', and 'include_archived'."""
    return {
        "query": query.strip(),
        "max_results": max_results,
        "include_archived": include_archived,
    }


def route_decision(ticket):
    """Return (action, target) tuple based on keywords in ticket."""
    lowered = ticket.lower()
    if "503" in lowered or "outage" in lowered:
        return ("check_health", "checkout")
    if "invoice" in lowered or "refund" in lowered:
        return ("lookup_billing", "account")
    return ("reply_general", "user")


def record_observation(entry, history=None):
    """Safely append entry to history (avoiding the mutable default list trap) and return history."""
    if history is None:
        history = []
    history.append(entry)
    return history


def build_trace_tags(*tags, source="agent", **meta):
    """Return {'source': source, 'tags': list(tags), 'meta': meta}."""
    return {
        "source": source,
        "tags": list(tags),
        "meta": meta,
    }


# ================= CHECKS =================
print("=== Lesson 28 Solution Checks ===")

cfg_default = configure_search_tool("  outage  ")
cfg_custom = configure_search_tool("billing", max_results=10, include_archived=True)
if (
    cfg_default == {"query": "outage", "max_results": 3, "include_archived": False}
    and cfg_custom == {"query": "billing", "max_results": 10, "include_archived": True}
):
    print("[PASS] Task 1: defaults and keyword overrides work.")
else:
    print(f"[FAIL] Task 1: got default={cfg_default}, custom={cfg_custom}.")

act1, tgt1 = route_decision("503 on checkout")
act2, tgt2 = route_decision("Need an invoice copy")
act3, tgt3 = route_decision("How do I change theme?")
if (act1, tgt1) == ("check_health", "checkout") and (act2, tgt2) == ("lookup_billing", "account") and (act3, tgt3) == ("reply_general", "user"):
    print("[PASS] Task 2: route_decision returns unpackable (action, target) tuples.")
else:
    print(f"[FAIL] Task 2: got {(act1, tgt1)}, {(act2, tgt2)}, {(act3, tgt3)}.")

h1 = record_observation("step 1")
h2 = record_observation("step 2")
if h1 == ["step 1"] and h2 == ["step 2"]:
    print("[PASS] Task 3: record_observation avoids the mutable default list trap.")
else:
    print(f"[FAIL] Task 3: expected separate lists; got h1={h1}, h2={h2}.")

trace = build_trace_tags("503", "urgent", source="router", step=2)
if trace == {"source": "router", "tags": ["503", "urgent"], "meta": {"step": 2}}:
    print("[PASS] Task 4: build_trace_tags packs *args and **kwargs cleanly.")
else:
    print(f"[FAIL] Task 4: got {trace}.")
