# Lesson 31 Solution: Comprehensions & Transforms
# Reference solution using ONLY Modules 01-05 plus Lessons 27-31.


def clean_tags(raw_tags):
    """Return a list of stripped, lowercased tags, dropping empty or whitespace-only entries."""
    return [tag.strip().lower() for tag in raw_tags if tag.strip() != ""]


def index_scores(records):
    """Return a dict mapping rec['name'] -> rec['score'] for each record dict."""
    return {rec["name"]: rec["score"] for rec in records}


def unique_ok_tools(events):
    """Return a set of ev['tool'] names for events where ev['ok'] is True."""
    return {ev["tool"] for ev in events if ev["ok"]}


def budget_check(messages, max_tokens):
    """Return (total_tokens, has_critical, fits_budget)."""
    total_tokens = sum(len(m["text"]) // 4 for m in messages)
    has_critical = any(m["priority"] == 3 for m in messages)
    return (total_tokens, has_critical, total_tokens <= max_tokens)


# ================= CHECKS =================
print("=== Lesson 31 Solution Checks ===")

tags = clean_tags(["  503 ", "", "   ", "API", "Billing "])
if tags == ["503", "api", "billing"]:
    print("[PASS] Task 1: clean_tags stripped, lowercased, and filtered blanks.")
else:
    print(f"[FAIL] Task 1: got {tags}.")

scores = index_scores([{"name": "checkout", "score": 9}, {"name": "billing", "score": 4}])
if scores == {"checkout": 9, "billing": 4}:
    print("[PASS] Task 2: index_scores built the lookup dictionary.")
else:
    print(f"[FAIL] Task 2: got {scores}.")

ok_tools = unique_ok_tools([
    {"tool": "ping", "ok": True},
    {"tool": "ping", "ok": True},
    {"tool": "restart", "ok": False},
    {"tool": "lookup", "ok": True},
])
if ok_tools == {"ping", "lookup"}:
    print("[PASS] Task 3: unique_ok_tools collected unique successful tools.")
else:
    print(f"[FAIL] Task 3: got {ok_tools}.")

msgs = [
    {"text": "System ready now", "priority": 1},
    {"text": "503 outage alert", "priority": 3},
    {"text": "Checked retry ok", "priority": 2},
]
b_res = budget_check(msgs, 15)
if b_res == (12, True, True) and budget_check(msgs, 10) == (12, True, False):
    print("[PASS] Task 4: budget_check computed totals and flags with generator expressions.")
else:
    print(f"[FAIL] Task 4: got {b_res}.")
