# Lesson 19 Example: Nested Loops & Accumulators
# Agentic AI Tie-In: Scanning retries across multiple services & building a trace report

TOTAL_SERVICES = 3
MAX_ATTEMPTS = 3

# Accumulators initialized ONCE before the outer loop
total_probes = 0
services_recovered = 0
trace = ""

print("=== Multi-Service Health Check ===")

for service_num in range(1, TOTAL_SERVICES + 1):
    if service_num == 1:
        service_name = "auth"
        recover_on = 1
    elif service_num == 2:
        service_name = "billing"
        recover_on = 2
    else:
        service_name = "search"
        recover_on = 99  # Simulates a service that never recovers within MAX_ATTEMPTS

    # Status flag MUST be reset inside the outer loop, BEFORE the inner loop
    service_healthy = False
    trace += f"\n[Service: {service_name}]\n"

    for attempt in range(1, MAX_ATTEMPTS + 1):
        total_probes += 1
        if attempt == recover_on:
            service_healthy = True
            trace += f"  attempt {attempt}/{MAX_ATTEMPTS}: OK (recovered)\n"
            break
        else:
            trace += f"  attempt {attempt}/{MAX_ATTEMPTS}: 503 timeout\n"

    if service_healthy:
        services_recovered += 1
    else:
        trace += f"  -> ESCALATED: {service_name} failed all {MAX_ATTEMPTS} attempts\n"

print(trace)
print("=== Summary ===")
print(f"Total probes sent : {total_probes}")
print(f"Services recovered: {services_recovered}/{TOTAL_SERVICES}")
print(f"Services escalated: {TOTAL_SERVICES - services_recovered}/{TOTAL_SERVICES}")
