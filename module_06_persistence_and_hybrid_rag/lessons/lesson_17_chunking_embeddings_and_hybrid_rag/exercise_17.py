"""Lesson 17 Exercise: Overlapping Word Chunker & Reciprocal Rank Fusion.

THE BIG PICTURE:
- This exercise is Step 2 of 3 in building the Hybrid RAG Copilot
  (`project_hybrid_rag_copilot`).
- You are building `chunk_words` (to split runbooks without losing boundary
  facts) and `reciprocal_rank_fusion` (to merge keyword + vector rankings).

THE PROBLEM WE ARE SOLVING:
- Naive fixed-size chunks cut facts in half at boundaries.
- Keyword (BM25) scores and vector cosine scores live on incompatible scales,
  so summing raw scores breaks; RRF fuses rank positions cleanly instead.

HOW IT WORKS:
1. `chunk_words` validates `0 <= overlap < chunk_size`, splits on whitespace,
   steps by `chunk_size - overlap`, and stops when `start + chunk_size >= len(words)`.
2. `reciprocal_rank_fusion` loops with `enumerate(doc_list, start=1)`, sums
   `1.0 / (k + rank)` via `scores.get(doc_id, 0.0)`, and sorts by `(-score, doc_id)`.

How to solve:
1. Replace `raise NotImplementedError(...)` in `chunk_words` and
   `reciprocal_rank_fusion` with your implementation.
2. Run this file to verify against the built-in checks:
       python module_06_persistence_and_hybrid_rag/lessons/lesson_17_chunking_embeddings_and_hybrid_rag/exercise_17.py
"""

import sys  # Used for `sys.exit(1)`, `sys.stdin.isatty()`, and `sys.argv`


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
      - `"d2"` gets `1/61 + 1/62 = 0.03252` (tie-break alphabetically -> `"d1"` before `"d2"`)
      - `"d3"` and `"d4"` each get `1/63 = 0.01587`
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


def live_scenario_demo() -> None:
    """Demonstrate the learner's chunker and RRF on a copilot runbook snippet."""
    print("\n--- Live Scenario Demo: Chunking & RRF ---")
    note = "ERR_503 happens when checkout worker pool saturates database locks"
    print("Chunks:", chunk_words(note, chunk_size=5, overlap=2))
    print("RRF fused:", reciprocal_rank_fusion([["doc_3", "doc_1"], ["doc_1", "doc_2"]]))


def interactive_playground() -> None:
    """Interactive playground to test chunk_words on custom text."""
    print("\n--- Interactive Chunking Playground (Enter for default, 'q' to quit) ---")
    while True:
        try:
            text = input("Text to chunk [ERR_503 checkout worker pool saturates locks] (or 'q'): ").strip()
            if text.lower() == "q":
                break
            text = text or "ERR_503 checkout worker pool saturates locks"
            size_raw = input("Chunk size [4]: ").strip()
            if size_raw.lower() == "q":
                break
            chunk_size = int(size_raw) if size_raw else 4
            overlap = min(1, chunk_size - 1) if chunk_size > 1 else 0
            print(f"  -> chunk_words(..., {chunk_size}, {overlap}) = {chunk_words(text, chunk_size, overlap)}")
        except ValueError as exc:
            print(f"  -> Invalid input: {exc}")
        except (EOFError, KeyboardInterrupt):
            print("\nExiting playground.")
            break


def run_checks() -> None:
    """Run friendly [PASS]/[FAIL] checks for chunk_words and reciprocal_rank_fusion."""
    def check_overlap_error() -> bool:
        try:
            chunk_words("a b c", 3, 3)
            return False
        except ValueError:
            return True

    try:
        results = [
            ("Empty text returns []", chunk_words("", 4, 1) == []),
            ("Overlapping chunks preserve boundary word 'd'", chunk_words("a b c d e f", 4, 1) == ["a b c d", "d e f"]),
            ("Short text fits in a single chunk", chunk_words("one two", 5, 1) == ["one two"]),
            ("Invalid overlap >= chunk_size raises ValueError", check_overlap_error()),
        ]
        fused = reciprocal_rank_fusion([["d2", "d1", "d3"], ["d1", "d2", "d4"]], k=60)
        results.extend([
            ("RRF places top-2 consensus docs first", set(fused[:2]) == {"d1", "d2"}),
            ("RRF breaks exact tie alphabetically", fused[0] == "d1"),
            ("RRF places rank-3 single-list docs last", set(fused[2:]) == {"d3", "d4"}),
        ])
    except NotImplementedError as exc:
        print(f"[TODO] {exc} — complete the TODO functions in exercise_17.py and re-run.")
        sys.exit(1)

    failed = False
    for label, ok in results:
        print(f"[{'PASS' if ok else 'FAIL'}] {label}")
        if not ok:
            failed = True
    if failed:
        sys.exit(1)

    print("All Lesson 17 checks passed!")
    live_scenario_demo()
    if (sys.stdin.isatty() and "--no-interactive" not in sys.argv) or "--interactive" in sys.argv:
        interactive_playground()


if __name__ == "__main__":
    run_checks()
