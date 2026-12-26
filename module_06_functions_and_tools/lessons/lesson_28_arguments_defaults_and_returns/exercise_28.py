# Lesson 28 Exercise: Arguments, Defaults & Tuple Returns
# Complete each function below using ONLY Modules 01-05 plus Lessons 27-28.


def configure_search_tool(query, max_results=3, include_archived=False):
    """Return a dict with keys 'query' (stripped), 'max_results', and 'include_archived'."""
    # TODO: Return the config dictionary.
    return {}


def route_decision(ticket):
    """Return (action, target):
    - '503' or 'outage' -> ('check_health', 'checkout')
    - 'invoice' or 'refund' -> ('lookup_billing', 'account')
    - otherwise -> ('reply_general', 'user')
    """
    # TODO: Inspect ticket.lower() and return the matching 2-tuple.
    return ("", "")


def record_observation(entry, history=None):
    """Safely append entry to history (avoiding the mutable default list trap) and return history."""
    # TODO: If history is None, create a new empty list.
    # Append entry and return history.
    return []


def build_trace_tags(*tags, source="agent", **meta):
    """Return {'source': source, 'tags': list(tags), 'meta': meta}."""
    # TODO: Return the trace dictionary using *tags, source, and **meta.
    return {}


# ================= CHECKS (do not edit below) =================
print("=== Lesson 28 Exercise Checks ===")

cfg_default = configure_search_tool("  outage  ")
cfg_custom = configure_search_tool("billing", max_results=10, include_archived=True)
if cfg_default == {}:
    print("[TODO] Task 1: configure_search_tool still returns {}.")
elif (
    cfg_default == {"query": "outage", "max_results": 3, "include_archived": False}
    and cfg_custom == {"query": "billing", "max_results": 10, "include_archived": True}
):
    print("[PASS] Task 1: defaults and keyword overrides work.")
else:
    print(f"[FAIL] Task 1: got default={cfg_default}, custom={cfg_custom}.")

act1, tgt1 = route_decision("503 on checkout")
act2, tgt2 = route_decision("Need an invoice copy")
act3, tgt3 = route_decision("How do I change theme?")
if act1 == "":
    print("[TODO] Task 2: route_decision still returns ('', '').")
elif (act1, tgt1) == ("check_health", "checkout") and (act2, tgt2) == ("lookup_billing", "account") and (act3, tgt3) == ("reply_general", "user"):
    print("[PASS] Task 2: route_decision returns unpackable (action, target) tuples.")
else:
    print(f"[FAIL] Task 2: got {(act1, tgt1)}, {(act2, tgt2)}, {(act3, tgt3)}.")

h1 = record_observation("step 1")
h2 = record_observation("step 2")
if h1 == [] and h2 == []:
    print("[TODO] Task 3: record_observation still returns [].")
elif h1 == ["step 1"] and h2 == ["step 2"]:
    print("[PASS] Task 3: record_observation avoids the mutable default list trap.")
else:
    print(f"[FAIL] Task 3: expected separate lists; got h1={h1}, h2={h2}.")

trace = build_trace_tags("503", "urgent", source="router", step=2)
if trace == {}:
    print("[TODO] Task 4: build_trace_tags still returns {}.")
elif trace == {"source": "router", "tags": ["503", "urgent"], "meta": {"step": 2}}:
    print("[PASS] Task 4: build_trace_tags packs *args and **kwargs cleanly.")
else:
    print(f"[FAIL] Task 4: got {trace}.")
