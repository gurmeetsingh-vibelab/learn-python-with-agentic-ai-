"""Lesson 17 Exercise: Overlapping Word Chunker & Reciprocal Rank Fusion.

WHAT WE ARE BUILDING:
- `chunk_words`: A sliding-window word chunker with overlap validation.
- `reciprocal_rank_fusion`: A rank-fusion function that merges multiple
  ranked document-ID lists into a single ordered `list[str]`.

WHY IT MATTERS:
- Overlapping chunks keep facts intact across window boundaries before indexing.
- RRF is the standard, scale-free way to merge keyword (BM25) and vector
  retrievers in Hybrid RAG pipelines.

HOW IT WORKS:
1. `chunk_words` validates `0 <= overlap < chunk_size`, splits on whitespace,
   steps by `chunk_size - overlap`, and stops when `start + chunk_size >= len(words)`.
2. `reciprocal_rank_fusion` loops with `enumerate(doc_list, start=1)`, sums
   `1.0 / (k + rank)` via `scores.get(doc_id, 0.0)`, and sorts by `(-score, doc_id)`.

How to solve:
1. Replace `raise NotImplementedError(...)` in `chunk_words` and
   `reciprocal_rank_fusion` with your implementation.
2. Run this file to verify against the built-in `assert` checks:
       python module_06_persistence_and_hybrid_rag/lessons/lesson_17_chunking_embeddings_and_hybrid_rag/exercise_17.py
"""


def chunk_words(text: str, chunk_size: int, overlap: int) -> list[str]:
    """Split `text` into overlapping chunks of up to `chunk_size` words (`-> list[str]`).

    Worked Examples:
    - `chunk_words("", 4, 1)`             -> `[]`
    - `chunk_words("a b c d e f", 4, 1)`  -> `["a b c d", "d e f"]` (`step = 4 - 1 = 3`)
    - `chunk_words("one two", 5, 1)`      -> `["one two"]` (`0 + 5 >= 2`, breaks after 1st chunk)
    - `chunk_words("a b c", 3, 3)`        -> raises `ValueError` (`overlap >= chunk_size`)

    Step-by-step hints:
    1. Validate `if overlap < 0 or overlap >= chunk_size: raise ValueError(...)`.
    2. Split `words = text.split()`. If `not words`, return `[]`.
    3. Loop `start` in `range(0, len(words), chunk_size - overlap)`.
    4. Slice `piece = words[start : start + chunk_size]`, append `" ".join(piece)`,
       and `break` if `start + chunk_size >= len(words)`.
    """
    # TODO: Implement chunk_words
    raise NotImplementedError("Implement chunk_words()")


def reciprocal_rank_fusion(ranked_lists: list[list[str]], k: int = 60) -> list[str]:
    """Fuse ranked doc-ID lists using RRF and return doc IDs sorted highest-score first.

    Worked Example:
    - `ranked_lists = [["d2", "d1", "d3"], ["d1", "d2", "d4"]]`, `k = 60`:
      - `"d1"` gets `1/62 + 1/61 = 0.03252`
      - `"d2"` gets `1/61 + 1/62 = 0.03252` (tied with `"d1"`, so tie-break alphabetically -> `"d1"` before `"d2"`)
      - `"d3"` gets `1/63 = 0.01587`
      - `"d4"` gets `1/63 = 0.01587`
    - Note: Unlike `example_17.py`, this exercise returns ONLY the sorted `list[str]` of IDs!

    Step-by-step hints:
    1. Maintain `scores: dict[str, float] = {}`.
    2. For each `doc_list` in `ranked_lists`, `enumerate(doc_list, start=1)` to get `(rank, doc_id)`.
    3. Update `scores[doc_id] = scores.get(doc_id, 0.0) + (1.0 / (k + rank))`.
    4. Sort `scores.items()` by `key=lambda pair: (-pair[1], pair[0])` (highest score first,
       alphabetical ID on ties) and return `[doc_id for doc_id, _ in ...]`.
    """
    # TODO: Implement reciprocal_rank_fusion
    raise NotImplementedError("Implement reciprocal_rank_fusion()")


def run_checks() -> None:
    """Self-test checks: `assert cond` verifies each requirement."""
    assert chunk_words("", 4, 1) == [], "Empty text must return an empty list"
    assert chunk_words("a b c d e f", 4, 1) == ["a b c d", "d e f"], "Expected overlap on word 'd'"
    assert chunk_words("one two", 5, 1) == ["one two"], "Short text fits in a single chunk"

    # Confirm invalid `overlap >= chunk_size` raises ValueError instead of looping or failing silently
    try:
        chunk_words("a b c", 3, 3)
        raise AssertionError("Expected ValueError when overlap >= chunk_size")
    except ValueError:
        pass

    fused = reciprocal_rank_fusion([["d2", "d1", "d3"], ["d1", "d2", "d4"]], k=60)
    assert fused[0] in {"d1", "d2"}, "Top result must be one of the two docs ranked top-2 in both lists"
    assert set(fused[:2]) == {"d1", "d2"}, "Both d1 and d2 must beat d3 and d4"
    assert fused[-1] in {"d3", "d4"}, "Single-list rank-3 docs must appear last"
    print("All Lesson 17 checks passed!")


if __name__ == "__main__":
    run_checks()
