# Lesson 66 Solution: Hybrid Retrieval & Reciprocal Rank Fusion (RRF)

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class FusedResult:
    chunk_id: str
    rrf_score: float
    ranks: dict[str, int]


# --- Task 1: Single-list RRF contribution ---
def rrf_term(rank: int, k: int = 60) -> float:
    """Return 1 / (k + rank) for 1-based rank. Raise ValueError if rank < 1 or k < 0."""
    if rank < 1:
        raise ValueError(f"rank must be >= 1, got {rank}")
    if k < 0:
        raise ValueError(f"k must be >= 0, got {k}")
    return 1.0 / (k + rank)


# --- Task 2: Fuse multiple named ranked lists with deduplication ---
def fuse_rankings(
    ranked_lists: dict[str, list[str]],
    k: int = 60,
    top_k: int = 3,
) -> list[FusedResult]:
    """Combine {source_name: [chunk_id, ...]} via RRF and return top_k FusedResult items."""
    if top_k <= 0:
        return []

    scores: dict[str, float] = {}
    ranks_by_id: dict[str, dict[str, int]] = {}

    for source_name, chunk_ids in ranked_lists.items():
        seen_in_source: set[str] = set()
        for rank, chunk_id in enumerate(chunk_ids, start=1):
            if chunk_id in seen_in_source:
                continue
            seen_in_source.add(chunk_id)
            scores[chunk_id] = scores.get(chunk_id, 0.0) + rrf_term(rank, k=k)
            ranks_by_id.setdefault(chunk_id, {})[source_name] = rank

    fused = [
        FusedResult(
            chunk_id=chunk_id,
            rrf_score=score,
            ranks=ranks_by_id[chunk_id],
        )
        for chunk_id, score in scores.items()
    ]
    fused.sort(key=lambda item: (-item.rrf_score, item.chunk_id))
    return fused[:top_k]


# ================= CHECKS (do not edit below) =================
def _run_checks() -> None:
    print("=== Lesson 66 Exercise Checks ===")

    bad_raised = False
    try:
        rrf_term(0)
    except ValueError:
        bad_raised = True
    if abs(rrf_term(1, k=60) - (1.0 / 61.0)) < 1e-12 and bad_raised:
        print("[PASS] Task 1: rrf_term computed 1/(k+rank) and guarded rank < 1.")
    elif rrf_term(1, k=60) == 0.0 and not bad_raised:
        print("[TODO] Task 1: rrf_term is not implemented yet.")
    else:
        print(f"[FAIL] Task 1: rrf_term(1, 60)={rrf_term(1, 60)}, bad_raised={bad_raised}.")

    lists = {
        "bm25": ["RB-AUTH#c0", "POL-104#c0", "RB-AUTH#c0"],  # duplicate inside one list
        "vector": ["POL-104#c0", "POL-301#c0"],
    }
    fused = fuse_rankings(lists, k=60, top_k=3)
    if not fused:
        print("[TODO] Task 2: fuse_rankings returned an empty list.")
    elif (
        fused[0].chunk_id == "POL-104#c0"
        and abs(fused[0].rrf_score - (1.0 / 62.0 + 1.0 / 61.0)) < 1e-12
        and fused[0].ranks == {"bm25": 2, "vector": 1}
        and fused[1].chunk_id == "RB-AUTH#c0"
        and fused[1].ranks == {"bm25": 1}
        and fused[2].chunk_id == "POL-301#c0"
    ):
        print("[PASS] Task 2: fuse_rankings merged, deduplicated, and ranked hybrid hits accurately.")
    else:
        print(f"[FAIL] Task 2: got fused={fused!r}.")


if __name__ == "__main__":
    _run_checks()
