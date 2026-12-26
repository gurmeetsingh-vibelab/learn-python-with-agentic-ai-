# Lesson 52 Exercise: Rate Limits, Backoff & Secret Hygiene
# Complete each # TODO function using only Python stdlib.
# Run this file until every check at the bottom prints [PASS]!

import os
import random
import re


# --- Task 1: Load an API key safely from environment variables ---
def get_required_env(name: str) -> str:
    """Return stripped os.environ[name], or raise RuntimeError if missing/blank."""
    # TODO: Use os.environ.get(name, "").strip() and raise RuntimeError if empty.
    return ""


# --- Task 2: Parse a numeric Retry-After header with clamping ---
def parse_retry_after_seconds(value: str | None, max_delay: float = 10.0) -> float | None:
    """Convert numeric Retry-After string to float clamped to [0, max_delay], else None."""
    # TODO: Handle None, invalid strings (ValueError), and negative numbers.
    return None


# --- Task 3: Exponential backoff with random.uniform jitter ---
def backoff_with_jitter(
    attempt: int,
    base_delay: float = 0.5,
    max_delay: float = 8.0,
    rng: random.Random | None = None,
) -> float:
    """Compute min(max_delay, base_delay * 2**(attempt-1)) then apply equal jitter."""
    # TODO: Use rng (or random) .uniform(0.0, capped * 0.5) plus capped * 0.5.
    return -1.0


# --- Task 4: Redact Bearer tokens and sk-* keys from logs/errors ---
def scrub_secrets(message: str) -> str:
    """Replace 'Bearer <token>' values and 'sk-...' API keys with [REDACTED]."""
    # TODO: Use re.sub to mask Bearer tokens (keep 'Bearer ') and sk-* keys.
    return message


# ================= CHECKS (do not edit below) =================
print("=== Lesson 52 Exercise Checks ===")

os.environ["LESSON52_TEST_KEY"] = "  sk-test-9999  "
os.environ.pop("LESSON52_MISSING_KEY", None)
val = get_required_env("LESSON52_TEST_KEY")
if not val:
    print("[TODO] Task 1: get_required_env returned empty string.")
elif val == "sk-test-9999":
    try:
        get_required_env("LESSON52_MISSING_KEY")
        print("[FAIL] Task 1: expected RuntimeError for missing env var.")
    except RuntimeError:
        print("[PASS] Task 1: get_required_env loaded trimmed key and rejected missing var.")
else:
    print(f"[FAIL] Task 1: got {val!r}.")

p1 = parse_retry_after_seconds("2.5")
p2 = parse_retry_after_seconds("99", max_delay=10.0)
p3 = parse_retry_after_seconds("Wed, 21 Oct 2015 07:28:00 GMT")
p4 = parse_retry_after_seconds("-3")
if p1 is None and p2 is None:
    print("[TODO] Task 2: parse_retry_after_seconds returned None for valid header.")
elif p1 == 2.5 and p2 == 10.0 and p3 is None and p4 is None:
    print("[PASS] Task 2: parse_retry_after_seconds parsed, clamped, and rejected invalid values.")
else:
    print(f"[FAIL] Task 2: p1={p1!r}, p2={p2!r}, p3={p3!r}, p4={p4!r}.")

rng1 = random.Random(7)
rng2 = random.Random(7)
d1 = backoff_with_jitter(1, base_delay=0.5, max_delay=8.0, rng=rng1)
d2 = backoff_with_jitter(3, base_delay=0.5, max_delay=8.0, rng=rng1)
d_cap = backoff_with_jitter(10, base_delay=0.5, max_delay=4.0, rng=rng2)
if d1 < 0:
    print("[TODO] Task 3: backoff_with_jitter not implemented yet.")
elif 0.25 <= d1 <= 0.5 and 1.0 <= d2 <= 2.0 and 2.0 <= d_cap <= 4.0:
    print("[PASS] Task 3: backoff_with_jitter scaled exponentially and respected max_delay.")
else:
    print(f"[FAIL] Task 3: d1={d1!r}, d2={d2!r}, d_cap={d_cap!r}.")

raw_err = "Auth failed: Authorization: Bearer my-secret-token and key sk-live-ABCD1234"
cleaned = scrub_secrets(raw_err)
if cleaned == raw_err:
    print("[TODO] Task 4: scrub_secrets returned unchanged string.")
elif "my-secret-token" not in cleaned and "sk-live-ABCD1234" not in cleaned and "Bearer [REDACTED]" in cleaned:
    print("[PASS] Task 4: scrub_secrets masked both Bearer token and sk-* key.")
else:
    print(f"[FAIL] Task 4: cleaned={cleaned!r}.")
