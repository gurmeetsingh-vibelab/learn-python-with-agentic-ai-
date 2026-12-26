# Lesson 41 Solution: Mocking & Deterministic Tests
# Reference solution using Modules 01-08 concepts and unittest.mock.

from unittest.mock import Mock, patch


def default_llm(prompt):
    """Simulated live API — must NEVER be called directly in offline tests."""
    raise RuntimeError("Live API call blocked in offline tests!")


def ask_agent_with_retry(prompt, llm_fn=None, max_attempts=3):
    """Call llm_fn (or default_llm) and retry ConnectionError up to max_attempts times."""
    chosen = default_llm if llm_fn is None else llm_fn
    for attempt in range(1, max_attempts + 1):
        try:
            return {"ok": True, "reply": chosen(prompt), "attempts": attempt}
        except ConnectionError as exc:
            last_error = str(exc)
    return {"ok": False, "error": last_error, "attempts": max_attempts}


# --- Task 1: Return a simple fake callable ---
def make_fake_llm(fixed_reply):
    """Return a plain function taking (prompt) and always returning fixed_reply."""
    def fake(prompt):
        return fixed_reply

    return fake


# --- Task 2: Return a Mock configured with return_value ---
def make_mock_llm(reply):
    """Return a Mock whose return_value is reply."""
    return Mock(return_value=reply)


# --- Task 3: Return a flaky Mock that fails N times then succeeds ---
def make_flaky_llm(failures, final_reply):
    """Return a Mock whose side_effect raises ConnectionError `failures` times then returns final_reply."""
    events = [ConnectionError(f"temp failure {i}") for i in range(1, failures + 1)]
    events.append(final_reply)
    return Mock(side_effect=events)


# --- Task 4: Patch default_llm so ask_agent_with_retry runs offline ---
def run_with_patched_default(prompt, patched_reply):
    """Patch f'{__name__}.default_llm' to return patched_reply and call ask_agent_with_retry(prompt)."""
    with patch(f"{__name__}.default_llm", return_value=patched_reply):
        return ask_agent_with_retry(prompt)


# ================= CHECKS =================
print("=== Lesson 41 Solution Checks ===")

fake = make_fake_llm("ok-fake")
res1 = ask_agent_with_retry("hi", llm_fn=fake)
if res1 == {"ok": True, "reply": "ok-fake", "attempts": 1}:
    print("[PASS] Task 1: make_fake_llm injected a working fake callable.")
else:
    print(f"[FAIL] Task 1: unexpected result {res1!r}.")

mock_fn = make_mock_llm("ok-mock")
res2 = ask_agent_with_retry("ping", llm_fn=mock_fn)
if res2 == {"ok": True, "reply": "ok-mock", "attempts": 1} and mock_fn.call_count == 1:
    print("[PASS] Task 2: make_mock_llm returned 'ok-mock' and recorded 1 call.")
else:
    print(f"[FAIL] Task 2: res={res2!r}, call_count={mock_fn.call_count}.")

flaky = make_flaky_llm(2, "recovered")
res3 = ask_agent_with_retry("status", llm_fn=flaky, max_attempts=3)
if res3 == {"ok": True, "reply": "recovered", "attempts": 3} and flaky.call_count == 3:
    print("[PASS] Task 3: make_flaky_llm failed twice and recovered on attempt 3.")
else:
    print(f"[FAIL] Task 3: res={res3!r}, call_count={flaky.call_count}.")

res4 = run_with_patched_default("check", "from-patch")
if res4 == {"ok": True, "reply": "from-patch", "attempts": 1}:
    print("[PASS] Task 4: run_with_patched_default intercepted default_llm offline.")
else:
    print(f"[FAIL] Task 4: unexpected result {res4!r}.")
