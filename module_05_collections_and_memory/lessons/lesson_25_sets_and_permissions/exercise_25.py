# Lesson 25 Exercise: Sets & Permissions
# Complete each # TODO section using ONLY Modules 01-04 + Lessons 21-25 concepts.
# Do NOT use nested dicts/lists, def, try/except, import, or comprehensions.
# Run this file until every check at the bottom prints [PASS]!

# --- Task 1: Create an empty set & add items ---
# Create an empty set called visited (NOT {}!) and add:
#   "https://a.test", "https://b.test", "https://a.test"
# Then safely discard "https://missing.test" using .discard().
visited = None
# TODO: Create visited = set(), .add() the three URLs, and .discard() "https://missing.test".


# --- Task 2: RBAC allowed and blocked tools ---
allowed_tools = {"read_kb", "get_status", "create_ticket"}
requested_tools = {"read_kb", "delete_all", "create_ticket", "export_pii"}
approved = set()
blocked = set()
# TODO: Set approved = requested_tools & allowed_tools
#       and blocked = requested_tools - allowed_tools.


# --- Task 3: Union & sorted list ---
team_a = {"read_kb", "search"}
team_b = {"search", "notify"}
combined_sorted = []
# TODO: Combine team_a and team_b with | and convert with sorted(...) into combined_sorted.


# --- Task 4: Deduplicate a list of error codes ---
raw_codes = ["503", "404", "503", "429", "404", "503"]
unique_codes_sorted = []
# TODO: Convert raw_codes to a set to remove duplicates, then pass to sorted(...).


# ================= CHECKS (do not edit below) =================
print("=== Lesson 25 Exercise Checks ===")

if visited is None:
    print("[TODO] Task 1: visited is still None.")
elif isinstance(visited, set) and visited == {"https://a.test", "https://b.test"}:
    print("[PASS] Task 1: visited is a set with 2 unique URLs.")
else:
    print(f"[FAIL] Task 1: got {visited!r} ({type(visited).__name__})")

if approved == set() and blocked == set():
    print("[TODO] Task 2: approved and blocked are still empty.")
elif approved == {"read_kb", "create_ticket"} and blocked == {"delete_all", "export_pii"}:
    print("[PASS] Task 2: RBAC intersection (&) and difference (-) are correct.")
else:
    print(f"[FAIL] Task 2: approved={approved!r}, blocked={blocked!r}")

if combined_sorted == []:
    print("[TODO] Task 3: combined_sorted is still empty.")
elif combined_sorted == ["notify", "read_kb", "search"]:
    print("[PASS] Task 3: Union and sorted() returned ['notify', 'read_kb', 'search'].")
else:
    print(f"[FAIL] Task 3: got {combined_sorted!r}")

if unique_codes_sorted == []:
    print("[TODO] Task 4: unique_codes_sorted is still empty.")
elif unique_codes_sorted == ["404", "429", "503"]:
    print("[PASS] Task 4: Deduplicated and sorted error codes.")
else:
    print(f"[FAIL] Task 4: got {unique_codes_sorted!r}")
