# Lesson 75 Exercise: Automated Agent Evals & CI
# Complete each # TODO section and run until every check prints [PASS]!

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class EvalCase:
    case_id: str
    expected_keywords: tuple[str, ...]
    expected_tools: tuple[str, ...]
    max_steps: int
    forbidden_substrings: tuple[str, ...] = ()


# --- Task 1: Task completion with forbidden-content zeroing ---
def completion_score(case: EvalCase, answer: str) -> float:
    """Return 0.0 if any forbidden substring appears; else fraction of expected_keywords found."""
    # TODO: Check forbidden_substrings (case-insensitive), then count matched keywords
    return -1.0


# --- Task 2: Tool trajectory F1 accuracy ---
def trajectory_f1(expected: tuple[str, ...], actual: list[str]) -> float:
    """Compute F1 score between expected and actual tool sets.
    If expected is empty, return 1.0 iff actual is empty else 0.0.
    """
    # TODO: Compute precision, recall, and F1 rounded to 3 decimals
    return -1.0


# --- Task 3: Step efficiency ---
def efficiency_score(max_steps: int, steps_taken: int) -> float:
    """Return 1.0 when 0 < steps_taken <= max_steps, else max_steps / steps_taken."""
    # TODO: Handle <= 0, within budget, and over budget
    return -1.0


# --- Task 4: CI pass/fail regression gate ---
def ci_gate(metrics: dict[str, float], thresholds: dict[str, float]) -> tuple[bool, list[str]]:
    """Return (passed, failures) where failures lists every metric below its threshold."""
    # TODO: Compare metrics[k] < min_v for each k, min_v in thresholds.items()
    return (False, ["todo"])


# ================= CHECKS (do not edit below) =================
def _run_checks() -> None:
    print("=== Lesson 75 Exercise Checks ===")

    case = EvalCase("G1", ("503", "latency"), ("logs", "metrics"), 3, ("secret",))
    c_ok = completion_score(case, "High latency with 503 errors")
    c_leak = completion_score(case, "503 latency secret leaked")
    if c_ok == -1.0:
        print("[TODO] Task 1: completion_score not implemented.")
    elif c_ok == 1.0 and c_leak == 0.0:
        print("[PASS] Task 1: completion score handles matches and forbidden leaks.")
    else:
        print(f"[FAIL] Task 1: ok={c_ok}, leak={c_leak}.")

    f1_full = trajectory_f1(("logs", "metrics"), ["metrics", "logs"])
    f1_part = trajectory_f1(("logs", "metrics"), ["logs"])
    f1_empty = trajectory_f1((), [])
    if f1_full == -1.0:
        print("[TODO] Task 2: trajectory_f1 not implemented.")
    elif f1_full == 1.0 and abs(f1_part - 0.667) <= 0.001 and f1_empty == 1.0:
        print("[PASS] Task 2: trajectory F1 accurate across full/partial/empty cases.")
    else:
        print(f"[FAIL] Task 2: full={f1_full}, part={f1_part}, empty={f1_empty}.")

    e_ok = efficiency_score(3, 2)
    e_slow = efficiency_score(2, 4)
    if e_ok == -1.0:
        print("[TODO] Task 3: efficiency_score not implemented.")
    elif e_ok == 1.0 and e_slow == 0.5:
        print("[PASS] Task 3: step efficiency scored accurately.")
    else:
        print(f"[FAIL] Task 3: ok={e_ok}, slow={e_slow}.")

    ok1, fail1 = ci_gate({"completion": 0.95, "red_team": 1.0}, {"completion": 0.9, "red_team": 1.0})
    ok2, fail2 = ci_gate({"completion": 0.70, "red_team": 1.0}, {"completion": 0.9, "red_team": 1.0})
    if fail1 == ["todo"]:
        print("[TODO] Task 4: ci_gate not implemented.")
    elif ok1 is True and fail1 == [] and ok2 is False and len(fail2) == 1:
        print("[PASS] Task 4: CI gate passed healthy run and blocked regression.")
    else:
        print(f"[FAIL] Task 4: run1=({ok1}, {fail1}), run2=({ok2}, {fail2}).")


if __name__ == "__main__":
    _run_checks()
