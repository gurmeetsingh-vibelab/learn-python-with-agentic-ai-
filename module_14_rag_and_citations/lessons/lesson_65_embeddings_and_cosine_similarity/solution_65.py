# Lesson 65 Solution: Embeddings & Cosine Similarity

from __future__ import annotations

import math
import re

TOKEN_RE = re.compile(r"[a-z0-9]+")

CONCEPTS: tuple[tuple[str, ...], ...] = (
    ("refund", "money", "back", "reimburse", "credit"),
    ("stolen", "lost", "breach", "security", "revoke"),
    ("login", "password", "auth", "token", "signin"),
    ("hotel", "meal", "receipt", "travel", "expense"),
)


# --- Task 1: Dot product with dimension guard ---
def dot_product(a: list[float], b: list[float]) -> float:
    """Return sum(x * y) for equal-length vectors; raise ValueError on mismatch."""
    if len(a) != len(b):
        raise ValueError(f"vector lengths must match: {len(a)} != {len(b)}")
    return sum(x * y for x, y in zip(a, b, strict=True))


# --- Task 2: Vector magnitude (Euclidean length) ---
def magnitude(vec: list[float]) -> float:
    """Return math.sqrt(sum of squares) for vec."""
    return math.sqrt(sum(x * x for x in vec))


# --- Task 3: Cosine similarity with zero-vector safety guard ---
def cosine_similarity(a: list[float], b: list[float]) -> float:
    """Return dot(a, b) / (mag(a) * mag(b)), or 0.0 if either vector has zero length."""
    if len(a) != len(b):
        raise ValueError(f"vector lengths must match: {len(a)} != {len(b)}")
    mag_a = magnitude(a)
    mag_b = magnitude(b)
    if mag_a == 0.0 or mag_b == 0.0:
        return 0.0
    return dot_product(a, b) / (mag_a * mag_b)


# --- Task 4: Simple bag-of-concepts embedding adapter ---
def embed_concepts(text: str) -> list[float]:
    """Count matching words per CONCEPTS group and return a list of floats."""
    words = TOKEN_RE.findall(text.lower())
    vec = [0.0] * len(CONCEPTS)
    for idx, keywords in enumerate(CONCEPTS):
        for word in words:
            if word in keywords:
                vec[idx] += 1.0
    return vec


# ================= CHECKS (do not edit below) =================
def _run_checks() -> None:
    print("=== Lesson 65 Exercise Checks ===")

    mismatch_raised = False
    try:
        dot_product([1.0, 2.0], [1.0])
    except ValueError:
        mismatch_raised = True
    if dot_product([1.0, 2.0, 3.0], [4.0, 5.0, 6.0]) == 32.0 and mismatch_raised:
        print("[PASS] Task 1: dot_product computed 32.0 and raised ValueError on mismatch.")
    elif dot_product([1.0, 2.0, 3.0], [4.0, 5.0, 6.0]) == 0.0 and not mismatch_raised:
        print("[TODO] Task 1: dot_product is not implemented yet.")
    else:
        print(f"[FAIL] Task 1: mismatch_raised={mismatch_raised}.")

    if abs(magnitude([3.0, 4.0]) - 5.0) < 1e-9:
        print("[PASS] Task 2: magnitude([3, 4]) == 5.0.")
    elif magnitude([3.0, 4.0]) == 0.0:
        print("[TODO] Task 2: magnitude is not implemented yet.")
    else:
        print(f"[FAIL] Task 2: got magnitude([3, 4])={magnitude([3.0, 4.0])}.")

    same = cosine_similarity([1.0, 2.0], [2.0, 4.0])
    ortho = cosine_similarity([1.0, 0.0], [0.0, 1.0])
    zero = cosine_similarity([0.0, 0.0], [3.0, 4.0])
    if same == 0.0 and ortho == 0.0 and zero == 0.0:
        print("[TODO] Task 3: cosine_similarity is not implemented yet.")
    elif abs(same - 1.0) < 1e-9 and abs(ortho - 0.0) < 1e-9 and zero == 0.0:
        print("[PASS] Task 3: cosine_similarity handled identical, orthogonal, and zero vectors.")
    else:
        print(f"[FAIL] Task 3: same={same}, ortho={ortho}, zero={zero}.")

    q_vec = embed_concepts("I want my money back")
    refund_vec = embed_concepts("Policy covers customer refund and credit")
    travel_vec = embed_concepts("Submit hotel receipt after travel")
    if q_vec == [0.0] * len(CONCEPTS):
        print("[TODO] Task 4: embed_concepts returned all zeros.")
    elif cosine_similarity(q_vec, refund_vec) > cosine_similarity(q_vec, travel_vec):
        print("[PASS] Task 4: paraphrased query matched refund policy semantically.")
    else:
        print(f"[FAIL] Task 4: q={q_vec}, refund={refund_vec}, travel={travel_vec}.")


if __name__ == "__main__":
    _run_checks()
