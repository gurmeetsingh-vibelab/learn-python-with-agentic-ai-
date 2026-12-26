# Lesson 25 Example: Sets & Permissions
# Agentic AI Tie-In: RBAC allowed-tool sets and visited-URL deduplication

print("=== RBAC Tool Permission Sets ===")
# 1. Sets store unique, unordered hashable items
viewer_tools = {"read_ticket", "search_kb", "get_status"}
ops_tools = {"read_ticket", "get_status", "restart_service", "rollback_deploy"}
requested_tools = {"search_kb", "restart_service", "delete_database"}

# 2. Set math: intersection (&), difference (-), union (|)
all_known_tools = viewer_tools | ops_tools
allowed_for_viewer = requested_tools & viewer_tools
blocked_for_viewer = requested_tools - viewer_tools

print(f"All known tools (sorted): {sorted(all_known_tools)}")
print(f"Viewer allowed          : {sorted(allowed_for_viewer)}")
print(f"Viewer blocked          : {sorted(blocked_for_viewer)}")

# 3. O(1) fast membership check
candidate = "delete_database"
if candidate in all_known_tools:
    print(f"Tool '{candidate}' is registered.")
else:
    print(f"Tool '{candidate}' is UNKNOWN and denied!")

# 4. Empty set MUST use set(), never {} (which creates a dict!)
visited_urls = set()
crawl_queue = [
    "https://docs.example.com/auth",
    "https://docs.example.com/api",
    "https://docs.example.com/auth",
    "https://docs.example.com/limits",
    "https://docs.example.com/api",
]

print("\n=== Visited-URL Deduplication ===")
skipped_count = 0
for url in crawl_queue:
    if url in visited_urls:
        skipped_count += 1
        print(f"  [SKIP] Duplicate: {url}")
    else:
        visited_urls.add(url)
        print(f"  [FETCH] Visiting: {url}")

# 5. .discard() removes safely without raising KeyError if absent
visited_urls.discard("https://docs.example.com/not-there")
print(f"\nUnique URLs fetched: {len(visited_urls)} | Duplicates skipped: {skipped_count}")
print(f"Sorted visited URLs: {sorted(visited_urls)}")
