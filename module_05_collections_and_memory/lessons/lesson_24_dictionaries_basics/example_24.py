# Lesson 24 Example: Dictionaries Basics
# Agentic AI Tie-In: Structured messages & account/service lookup tables

print("=== Structured Message Record ===")
# 1. A structured message stored as a flat key -> value dictionary
message = {
    "role": "user",
    "content": "Checkout returns 503 on EU region",
    "priority": "high",
}

# 2. Direct lookup vs safe .get() lookup (avoids KeyError on missing keys)
print(f"Role    : {message['role']}")
print(f"Region  : {message.get('region', 'unknown')}")

# 3. Adding, updating, and removing keys
message["model"] = "gpt-mini"
message["priority"] = "critical"
removed_model = message.pop("model", "none")
message["temp_flag"] = True
del message["temp_flag"]
print(f"Popped key 'model': {removed_model!r}")

# 4. Inspecting .keys(), .values(), and .items()
print("\nMessage fields:")
for key, value in message.items():
    print(f"  {key:<10}: {value}")

# 5. Service ownership lookup table
print("\n=== Service Owner Lookup Table ===")
service_owners = {
    "checkout": "payments-team",
    "auth": "identity-team",
    "search": "discovery-team",
}
service_owners["billing"] = "finops-team"

print(f"Known services: {', '.join(service_owners.keys())}")
print(f"Owner of 'checkout': {service_owners.get('checkout', 'unassigned')}")
print(f"Owner of 'legacy'  : {service_owners.get('legacy', 'unassigned')}")
print(f"Total teams listed : {len(list(service_owners.values()))}")
