# Lesson 27 Example: Defining Functions as Callable Agent Tools
# Uses only concepts from Modules 01-05 plus def, docstrings, and return.


def check_service_health(service_name):
    """Return a health status summary for the given service name."""
    cleaned = service_name.strip().lower()
    if cleaned == "":
        return None
    if cleaned == "checkout":
        return "checkout: DEGRADED (HTTP 503 latency spike)"
    if cleaned == "billing":
        return "billing: HEALTHY (p95=42ms)"
    return f"{cleaned}: UNKNOWN (not in monitoring catalog)"


def estimate_tokens(text):
    """Estimate token count using the rough 4-characters-per-token rule."""
    return len(text) // 4


def log_agent_event(stage, detail):
    """Print a formatted agent log line without returning a value."""
    print(f"[{stage.upper()}] {detail}")


# 1. Inspecting a function's docstring (how agent frameworks read tool docs)
print("=== Tool Documentation ===")
print("check_service_health:", check_service_health.__doc__)
print("estimate_tokens     :", estimate_tokens.__doc__)
print()

# 2. Calling functions that RETURN values (save the result in a variable)
print("=== Running Diagnostic Tools ===")
checkout_status = check_service_health("Checkout")
billing_status = check_service_health("billing")
empty_status = check_service_health("   ")

print(checkout_status)
print(billing_status)
print("Blank input returned:", empty_status, "| is None:", empty_status is None)
print()

# 3. Reusing a returned value in further logic
tokens = estimate_tokens(checkout_status)
print(f"Observation length: {len(checkout_status)} chars (~{tokens} tokens)")
print()

# 4. return vs print(): log_agent_event prints, so its return value is None
print("=== print() vs return ===")
log_result = log_agent_event("observe", checkout_status)
print("Return value of log_agent_event:", log_result, "| is None:", log_result is None)
