# Lesson 41 Exercise: Mocking & Deterministic Tests
# Complete each # TODO function using Modules 01-08 concepts and unittest.mock.
# Run this file until every check at the bottom prints [PASS]!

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
    # TODO: Define an inner function def fake(prompt): return fixed_reply, and return fake
    return None


# --- Task 2: Return a Mock configured with return_value ---
def make_mock_llm(reply):
    """Return a Mock whose return_value is reply."""
    # TODO: Return Mock(return_value=reply)
    return None


# --- Task 3: Return a flaky Mock that fails N times then succeeds ---
def make_flaky_llm(failures, final_reply):
    """Return a Mock whose side_effect raises ConnectionError `failures` times then returns final_reply."""
    # TODO: Build a list of ConnectionError instances plus final_reply and pass it to Mock(side_effect=...)
    return None


# --- Task 4: Patch default_llm so ask_agent_with_retry runs offline ---
def run_with_patched_default(prompt, patched_reply):
    """Patch f'{__name__}.default_llm' to return patched_reply and call ask_agent_with_retry(prompt)."""
    # TODO: Use `with patch(f"{__name__}.default_llm", return_value=patched_reply):`
    return None


# ================= CHECKS (do not edit below) =================
print("=== Lesson 41 Exercise Checks ===")

fake = make_fake_llm("ok-fake")
if fake is None:
    print("[TODO] Task 1: make_fake_llm returned None.")
else:
    res = ask_agent_with_retry("hi", llm_fn=fake)
    if res == {"ok": True, "reply": "ok-fake", "attempts": 1}:
        print("[PASS] Task 1: make_fake_llm injected a working fake callable.")
    else:
        print(f"[FAIL] Task 1: unexpected result {res!r}.")

mock_fn = make_mock_llm("ok-mock")
if mock_fn is None:
    print("[TODO] Task 2: make_mock_llm returned None.")
else:
    res = ask_agent_with_retry("ping", llm_fn=mock_fn)
    if res == {"ok": True, "reply": "ok-mock", "attempts": 1} and mock_fn.call_count == 1:
        print("[PASS] Task 2: make_mock_llm returned 'ok-mock' and recorded 1 call.")
    else:
        print(f"[FAIL] Task 2: res={res!r}, call_count={getattr(mock_fn, 'call_count', None)}.")

flaky = make_flaky_llm(2, "recovered")
if flaky is None:
    print("[TODO] Task 3: make_flaky_llm returned None.")
else:
    res = ask_agent_with_retry("status", llm_fn=flaky, max_attempts=3)
    if res == {"ok": True, "reply": "recovered", "attempts": 3} and flaky.call_count == 3:
        print("[PASS] Task 3: make_flaky_llm failed twice and recovered on attempt 3.")
    else:
        print(f"[FAIL] Task 3: res={res!r}, call_count={getattr(flaky, 'call_count', None)}.")

patched_res = run_with_patched_default("check", "from-patch")
if patched_res is None:
    print("[TODO] Task 4: run_with_patched_default returned None.")
elif patched_res == {"ok": True, "reply": "from-patch", "attempts": 1}:
    print("[PASS] Task 4: run_with_patched_default intercepted default_llm offline.")
else:
    print(f"[FAIL] Task 4: unexpected result {patched_res!r}.")
