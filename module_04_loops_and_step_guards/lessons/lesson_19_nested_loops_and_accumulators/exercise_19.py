# Lesson 19 Exercise: Nested Loops & Accumulators
# Complete each # TODO section using ONLY concepts up to Lesson 19.

# --- Task 1: Numeric accumulator ---
# For attempt in range(1, 5), each attempt costs attempt * 0.01 dollars.
# Accumulate the total into total_cost (expected: 0.01 + 0.02 + 0.03 + 0.04 = 0.10).
total_cost = 0.0
# TODO: Write a for loop with range(1, 5) updating total_cost += attempt * 0.01


# --- Task 2: Nested loop with status flag & trace accumulator ---
# Check 2 services (service_num in range(1, 3)), up to 3 attempts each (attempt in range(1, 4)).
#   - Service 1 ("auth") recovers on attempt 2.
#   - Service 2 ("search") never recovers (recover_on = 99).
# Track:
#   - total_checks (every attempt across both services; expected: 2 + 3 = 5)
#   - recovered_count (expected: 1)
#   - trace string (must include "auth: OK" and "search: ESCALATED")
total_checks = 0
recovered_count = 0
trace = ""

# TODO: Write the outer loop over service_num in range(1, 3):
#   - Reset recovered = False inside the outer loop
#   - Write the inner loop over attempt in range(1, 4):
#       - total_checks += 1
#       - If attempt == recover_on: set recovered = True, append f"{name}: OK\n" to trace, and break
#   - After the inner loop: if recovered, recovered_count += 1; else append f"{name}: ESCALATED\n" to trace


# ================= CHECKS (do not edit below) =================
print("=== Lesson 19 Exercise Checks ===")

if total_cost == 0.0:
    print("[TODO] Task 1: total_cost is still 0.0. Complete the accumulator loop.")
elif round(total_cost, 2) == 0.10:
    print("[PASS] Task 1: total_cost is $0.10.")
else:
    print(f"[FAIL] Task 1: expected total_cost=0.10, got {total_cost:.4f}.")

if total_checks == 0 and trace == "":
    print("[TODO] Task 2: total_checks is 0 and trace is empty. Complete the nested loop.")
elif total_checks == 5 and recovered_count == 1 and "auth: OK" in trace and "search: ESCALATED" in trace:
    print("[PASS] Task 2: 5 checks, 1 recovered, and trace contains both outcomes.")
else:
    print(
        f"[FAIL] Task 2: expected total_checks=5, recovered_count=1, 'auth: OK' and 'search: ESCALATED' in trace; "
        f"got total_checks={total_checks}, recovered_count={recovered_count}, trace={trace!r}."
    )
