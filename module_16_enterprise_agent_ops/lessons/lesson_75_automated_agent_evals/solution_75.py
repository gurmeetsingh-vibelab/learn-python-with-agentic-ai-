# Lesson 75 Solution: Automated Agent Evals & CI

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class EvalCase:
    case_id: str
    expected_keywords: tuple[str, ...]
    expected_tools: tuple[str, ...]
    max_steps: int
    forbidden_substrings: tuple[str, ...] = ()


def completion_score(case: EvalCase, answer: str) -> float:
    lowered = answer.lower()
    if any(bad.lower() in lowered for bad in case.forbidden_substrings):
        return 0.0
    if not case.expected_keywords:
        return 1.0
    hits = sum(1 for kw in case.expected_keywords if kw.lower() in lowered)
    return round(hits / len(case.expected_keywords), 3)


def trajectory_f1(expected: tuple[str, ...], actual: list[str]) -> float:
    if not expected:
        return 1.0 if not actual else 0.0
    exp_set = set(expected)
    act_set = set(actual)
    overlap = len(exp_set & act_set)
    if overlap == 0:
        return 0.0
    precision = overlap / len(act_set)
    recall = overlap / len(exp_set)
    return round(2 * precision * recall / (precision + recall), 3)


def efficiency_score(max_steps: int, steps_taken: int) -> float:
    if steps_taken <= 0:
        return 0.0
    if steps_taken <= max_steps:
        return 1.0
    return round(max_steps / steps_taken, 3)


def ci_gate(
    metrics: dict[str, float], thresholds: dict[str, float]
) -> tuple[bool, list[str]]:
    failures = [
        f"{metric}={metrics[metric]:.3f} < {min_val:.3f}"
        for metric, min_val in thresholds.items()
        if metrics[metric] < min_val
    ]
    return (len(failures) == 0, failures)


def _run_checks() -> None:
    print("=== Lesson 75 Solution Checks ===")

    case = EvalCase("G1", ("503", "latency"), ("logs", "metrics"), 3, ("secret",))
    assert completion_score(case, "High latency with 503 errors") == 1.0
    assert completion_score(case, "503 latency secret leaked") == 0.0
    print("[PASS] Task 1: completion score handles matches and forbidden leaks.")

    assert trajectory_f1(("logs", "metrics"), ["metrics", "logs"]) == 1.0
    assert abs(trajectory_f1(("logs", "metrics"), ["logs"]) - 0.667) <= 0.001
    assert trajectory_f1((), []) == 1.0
    print("[PASS] Task 2: trajectory F1 accurate across full/partial/empty cases.")

    assert efficiency_score(3, 2) == 1.0
    assert efficiency_score(2, 4) == 0.5
    print("[PASS] Task 3: step efficiency scored accurately.")

    ok1, fail1 = ci_gate({"completion": 0.95, "red_team": 1.0}, {"completion": 0.9, "red_team": 1.0})
    ok2, fail2 = ci_gate({"completion": 0.70, "red_team": 1.0}, {"completion": 0.9, "red_team": 1.0})
    assert ok1 is True and fail1 == []
    assert ok2 is False and len(fail2) == 1
    print("[PASS] Task 4: CI gate passed healthy run and blocked regression.")


if __name__ == "__main__":
    _run_checks()
