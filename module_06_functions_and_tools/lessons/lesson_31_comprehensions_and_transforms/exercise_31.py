# Lesson 31 Exercise: Comprehensions & Transforms
# Complete each function below using ONLY Modules 01-05 plus Lessons 27-31.


def clean_tags(raw_tags):
    """Return a list of stripped, lowercased tags, dropping empty or whitespace-only entries."""
    # TODO: Use a list comprehension with an if filter.
    return []


def index_scores(records):
    """Return a dict mapping rec['name'] -> rec['score'] for each record dict."""
    # TODO: Use a dict comprehension.
    return {}


def unique_ok_tools(events):
    """Return a set of ev['tool'] names for events where ev['ok'] is True."""
    # TODO: Use a set comprehension with an if filter.
    return set()


def budget_check(messages, max_tokens):
    """Return (total_tokens, has_critical, fits_budget).
    - total_tokens: sum of len(m['text']) // 4 across messages
    - has_critical: True if any message has m['priority'] == 3
    - fits_budget: total_tokens <= max_tokens
    """
    # TODO: Use generator expressions inside sum(...) and any(...).
    return (-1, False, False)


# ================= CHECKS (do not edit below) =================
print("=== Lesson 31 Exercise Checks ===")

tags = clean_tags(["  503 ", "", "   ", "API", "Billing "])
if tags == []:
    print("[TODO] Task 1: clean_tags still returns [].")
elif tags == ["503", "api", "billing"]:
    print("[PASS] Task 1: clean_tags stripped, lowercased, and filtered blanks.")
else:
    print(f"[FAIL] Task 1: got {tags}.")

scores = index_scores([{"name": "checkout", "score": 9}, {"name": "billing", "score": 4}])
if scores == {}:
    print("[TODO] Task 2: index_scores still returns {}.")
elif scores == {"checkout": 9, "billing": 4}:
    print("[PASS] Task 2: index_scores built the lookup dictionary.")
else:
    print(f"[FAIL] Task 2: got {scores}.")

ok_tools = unique_ok_tools([
    {"tool": "ping", "ok": True},
    {"tool": "ping", "ok": True},
    {"tool": "restart", "ok": False},
    {"tool": "lookup", "ok": True},
])
if ok_tools == set():
    print("[TODO] Task 3: unique_ok_tools still returns set().")
elif ok_tools == {"ping", "lookup"}:
    print("[PASS] Task 3: unique_ok_tools collected unique successful tools.")
else:
    print(f"[FAIL] Task 3: got {ok_tools}.")

msgs = [
    {"text": "System ready now", "priority": 1},   # 16 // 4 = 4
    {"text": "503 outage alert", "priority": 3},   # 16 // 4 = 4
    {"text": "Checked retry ok", "priority": 2},   # 16 // 4 = 4
]
b_res = budget_check(msgs, 15)
if b_res == (-1, False, False):
    print("[TODO] Task 4: budget_check still returns (-1, False, False).")
elif b_res == (12, True, True) and budget_check(msgs, 10) == (12, True, False):
    print("[PASS] Task 4: budget_check computed totals and flags with generator expressions.")
else:
    print(f"[FAIL] Task 4: got {b_res}.")
