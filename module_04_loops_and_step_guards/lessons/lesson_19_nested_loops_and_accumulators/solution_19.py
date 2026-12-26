# Lesson 19 Solution: Nested Loops & Accumulators
# Reference solution using ONLY concepts up to Lesson 19.

# --- Task 1: Numeric accumulator ---
total_cost = 0.0
for attempt in range(1, 5):
    total_cost += attempt * 0.01

# --- Task 2: Nested loop with status flag & trace accumulator ---
total_checks = 0
recovered_count = 0
trace = ""

for service_num in range(1, 3):
    if service_num == 1:
        name = "auth"
        recover_on = 2
    else:
        name = "search"
        recover_on = 99

    # Reset flag for each new service!
    recovered = False

    for attempt in range(1, 4):
        total_checks += 1
        if attempt == recover_on:
            recovered = True
            trace += f"{name}: OK\n"
            break

    if recovered:
        recovered_count += 1
    else:
        trace += f"{name}: ESCALATED\n"

# ================= CHECKS =================
print("=== Lesson 19 Solution Checks ===")

if round(total_cost, 2) == 0.10:
    print("[PASS] Task 1: total_cost is $0.10.")
else:
    print(f"[FAIL] Task 1: expected total_cost=0.10, got {total_cost:.4f}.")

if total_checks == 5 and recovered_count == 1 and "auth: OK" in trace and "search: ESCALATED" in trace:
    print("[PASS] Task 2: 5 checks, 1 recovered, and trace contains both outcomes.")
else:
    print(
        f"[FAIL] Task 2: expected total_checks=5, recovered_count=1, 'auth: OK' and 'search: ESCALATED' in trace; "
        f"got total_checks={total_checks}, recovered_count={recovered_count}, trace={trace!r}."
    )
