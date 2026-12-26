# Lesson 25 Solution: Sets & Permissions
# Reference solution using ONLY Modules 01-04 + Lessons 21-25 concepts.

# --- Task 1: Create an empty set & add items ---
visited = set()
visited.add("https://a.test")
visited.add("https://b.test")
visited.add("https://a.test")
visited.discard("https://missing.test")

# --- Task 2: RBAC allowed and blocked tools ---
allowed_tools = {"read_kb", "get_status", "create_ticket"}
requested_tools = {"read_kb", "delete_all", "create_ticket", "export_pii"}
approved = requested_tools & allowed_tools
blocked = requested_tools - allowed_tools

# --- Task 3: Union & sorted list ---
team_a = {"read_kb", "search"}
team_b = {"search", "notify"}
combined_sorted = sorted(team_a | team_b)

# --- Task 4: Deduplicate a list of error codes ---
raw_codes = ["503", "404", "503", "429", "404", "503"]
unique_codes_sorted = sorted(set(raw_codes))

# ================= CHECKS =================
print("=== Lesson 25 Solution Checks ===")

if isinstance(visited, set) and visited == {"https://a.test", "https://b.test"}:
    print("[PASS] Task 1: visited is a set with 2 unique URLs.")
else:
    print(f"[FAIL] Task 1: got {visited!r} ({type(visited).__name__})")

if approved == {"read_kb", "create_ticket"} and blocked == {"delete_all", "export_pii"}:
    print("[PASS] Task 2: RBAC intersection (&) and difference (-) are correct.")
else:
    print(f"[FAIL] Task 2: approved={approved!r}, blocked={blocked!r}")

if combined_sorted == ["notify", "read_kb", "search"]:
    print("[PASS] Task 3: Union and sorted() returned ['notify', 'read_kb', 'search'].")
else:
    print(f"[FAIL] Task 3: got {combined_sorted!r}")

if unique_codes_sorted == ["404", "429", "503"]:
    print("[PASS] Task 4: Deduplicated and sorted error codes.")
else:
    print(f"[FAIL] Task 4: got {unique_codes_sorted!r}")
