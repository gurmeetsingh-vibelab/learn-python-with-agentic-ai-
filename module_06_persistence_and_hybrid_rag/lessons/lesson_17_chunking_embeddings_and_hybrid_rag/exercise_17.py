"""Lesson 17 Exercise: Overlapping Word Chunker & Reciprocal Rank Fusion.

Goal:
Practice sliding-window slicing with overlap validation and implementing RRF
rank fusion across multiple retriever outputs.

How to solve:
1. Complete `chunk_words` and `reciprocal_rank_fusion`.
2. Run this file to verify:
       python module_06_persistence_and_hybrid_rag/lessons/lesson_17_chunking_embeddings_and_hybrid_rag/exercise_17.py
"""


def chunk_words(text: str, chunk_size: int, overlap: int) -> list[str]:
    """Split `text` into overlapping chunks of up to `chunk_size` words.

    Step-by-step hints:
    1. Validate `0 <= overlap < chunk_size` (raise `ValueError` otherwise).
    2. Split `words = text.split()`. If empty, return `[]`.
    3. Loop `start` from `0` to `len(words)` in steps of `chunk_size - overlap`.
    4. Append `" ".join(words[start : start + chunk_size])` and break if `start + chunk_size >= len(words)`.
    """
    # TODO: Implement chunk_words
    raise NotImplementedError("Implement chunk_words()")


def reciprocal_rank_fusion(ranked_lists: list[list[str]], k: int = 60) -> list[str]:
    """Fuse multiple ranked lists of doc IDs using RRF and return doc IDs sorted highest-score first.

    Step-by-step hints:
    1. Maintain `scores: dict[str, float] = {}`.
    2. For each `doc_list` in `ranked_lists`, enumerate `doc_id` starting at `rank = 1`.
    3. Add `1.0 / (k + rank)` to `scores[doc_id]`.
    4. Sort keys descending by score (tie-break alphabetically if needed) and return the list of doc IDs.
    """
    # TODO: Implement reciprocal_rank_fusion
    raise NotImplementedError("Implement reciprocal_rank_fusion()")


def run_checks() -> None:
    """Self-test checks: do not modify these assertions."""
    assert chunk_words("", 4, 1) == []
    assert chunk_words("a b c d e f", 4, 1) == ["a b c d", "d e f"]
    assert chunk_words("one two", 5, 1) == ["one two"]

    try:
        chunk_words("a b c", 3, 3)
        raise AssertionError("Expected ValueError when overlap >= chunk_size")
    except ValueError:
        pass

    fused = reciprocal_rank_fusion([["d2", "d1", "d3"], ["d1", "d2", "d4"]], k=60)
    assert fused[0] in {"d1", "d2"}
    assert set(fused[:2]) == {"d1", "d2"}
    assert fused[-1] in {"d3", "d4"}
    print("All Lesson 17 checks passed!")


if __name__ == "__main__":
    run_checks()
