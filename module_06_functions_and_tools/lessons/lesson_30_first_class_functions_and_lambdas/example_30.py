# Lesson 30 Example: First-Class Functions, Lambdas & Dynamic Tool Registry
# Uses only concepts from Modules 01-05 plus Lessons 27-30 (no imports).


def check_health(target):
    """Return a simulated health check report."""
    return f"health({target}): DEGRADED (503 spike)"


def lookup_billing(target):
    """Return a simulated billing lookup result."""
    return f"billing({target}): 1 unpaid invoice"


def search_docs(target):
    """Return a simulated runbook search result."""
    return f"docs({target}): See Runbook RB-204"


# 1. Functions are values! Notice there are NO parentheses () here.
selected_tool = check_health
print("=== Functions as Values ===")
print("Function object name:", selected_tool.__name__)
print("Calling via variable:", selected_tool("checkout"))
print()

# 2. Dynamic Tool Registry: dict mapping string names -> Python functions
TOOL_REGISTRY = {
    "check_health": check_health,
    "lookup_billing": lookup_billing,
    "search_docs": search_docs,
}


def dispatch_tool(registry, tool_name, target):
    """Look up and execute a registered tool without an if/elif chain."""
    tool_fn = registry.get(tool_name)
    if tool_fn is None:
        return f"ERROR: Unknown tool {tool_name!r}"
    return tool_fn(target)


print("=== Dynamic Tool Dispatch ===")
print(dispatch_tool(TOOL_REGISTRY, "check_health", "checkout"))
print(dispatch_tool(TOOL_REGISTRY, "lookup_billing", "acct-99"))
print(dispatch_tool(TOOL_REGISTRY, "delete_db", "prod"))
print()


# 3. Passing a function as an argument
def run_with_audit(tool_fn, target):
    """Run any tool function and wrap its output with an audit tag."""
    output = tool_fn(target)
    return f"[AUDIT:{tool_fn.__name__}] {output}"


print("=== Passing Functions as Arguments ===")
print(run_with_audit(search_docs, "503"))
print()

# 4. lambda + sorted(..., key=lambda ...) for priority ranking
tickets = [
    {"id": "T-1", "title": "Update logo color", "priority": 1},
    {"id": "T-2", "title": "503 checkout outage", "priority": 3},
    {"id": "T-3", "title": "Invoice PDF missing", "priority": 2},
]

ranked = sorted(tickets, key=lambda item: item["priority"], reverse=True)
print("=== Ranked Tickets (lambda key) ===")
for ticket in ranked:
    print(f"P{ticket['priority']} | {ticket['id']}: {ticket['title']}")
