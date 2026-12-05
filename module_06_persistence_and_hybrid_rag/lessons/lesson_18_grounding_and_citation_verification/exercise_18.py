r"""Lesson 18 Exercise: Citation Extractor & Fabricated-Citation Guard.

THE BIG PICTURE:
- This exercise is Step 3 of 3 in building the Hybrid RAG Copilot
  (`project_hybrid_rag_copilot`).
- You are building `extract_citations` and `verify_citations`, the
  deterministic citation guard that blocks ungrounded or fabricated answers.

THE PROBLEM WE ARE SOLVING:
- `list(set(matches))` scrambles citation order, and `{}` creates a `dict`
  instead of a `set`.
- Without deterministic set-difference validation (`set(cited) - retrieved_ids`),
  an LLM can cite `[doc_99]` that was never retrieved.

HOW IT WORKS:
1. `extract_citations` uses `re.findall(r"\[([a-zA-Z0-9_]+)\]", text)` (raw string,
   escaped brackets, capture group) and deduplicates via `seen: set[str] = set()`.
2. `verify_citations` calls `extract_citations(answer)`, checks `if not cited:`,
   and computes `unknown = set(cited) - retrieved_ids` to catch fabricated IDs.

How to solve:
1. Replace `raise NotImplementedError(...)` in `extract_citations` and
   `verify_citations` with your implementation.
2. Run this file to verify against the built-in checks:
       python module_06_persistence_and_hybrid_rag/lessons/lesson_18_grounding_and_citation_verification/exercise_18.py
"""

import re   # Built-in regular expression module
import sys  # Used for `sys.exit(1)`, `sys.stdin.isatty()`, and `sys.argv`


def extract_citations(text: str) -> list[str]:
    """Extract unique citation IDs like `[doc_1]` in order of first appearance.

    Worked Examples:
    - `"See [doc_2], [doc_1], and again [doc_2]."` -> `["doc_2", "doc_1"]`
    - `"No tags here."`                            -> `[]`

    Step-by-step hints:
    1. Use `re.findall(r"\\[([a-zA-Z0-9_]+)\\]", text)` (raw string `r"..."` with
       escaped `\\[` / `\\]` and capture group `(...)` for the inner ID).
    2. Initialize `seen: set[str] = set()` (never `{}`!) and `ordered: list[str] = []`.
    3. Loop over matches: if `cid not in seen`, add to `seen` and append to `ordered`.
    4. Return `ordered` (`list(set(matches))` would scramble the order!).
    """
    # TODO: Implement extract_citations
    raise NotImplementedError("Implement extract_citations()")


def verify_citations(answer: str, retrieved_ids: set[str]) -> tuple[bool, str]:
    """Validate that `answer` cites at least one source and NO unknown IDs.

    Worked Examples:
    - `verify_citations("14-day refunds [doc_1].", {"doc_1", "doc_2"})` -> `(True, "OK")`
    - `verify_citations("14-day refunds.", {"doc_1"})`                  -> `(False, "Missing citations")`
    - `verify_citations("See [doc_9] and [doc_1].", {"doc_1"})`        -> `(False, "Fabricated citations: ['doc_9']")`

    Rules & Step-by-step hints:
    1. Call `cited = extract_citations(answer)`.
    2. If `not cited`: return `(False, "Missing citations")`.
    3. Compute `unknown = set(cited) - retrieved_ids`.
    4. If `unknown`: return `(False, f"Fabricated citations: {sorted(unknown)}")`.
    5. Otherwise return `(True, "OK")`.
    """
    # TODO: Implement verify_citations
    raise NotImplementedError("Implement verify_citations()")


def live_scenario_demo() -> None:
    """Demonstrate the learner's citation guard on sample copilot drafts."""
    print("\n--- Live Scenario Demo: Citation Guard ---")
    retrieved = {"doc_1", "doc_2"}
    for draft in ("Scale workers [doc_1] and verify [doc_2].", "Use magic flag [doc_99]."):
        print(f"Draft: {draft!r} -> {verify_citations(draft, retrieved)}")


def interactive_playground() -> None:
    """Interactive playground to test extract_citations and verify_citations."""
    print("\n--- Interactive Citation Playground (Enter for default, 'q' to quit) ---")
    retrieved = {"doc_1", "doc_2"}
    print("Valid retrieved IDs:", sorted(retrieved))
    default_ans = "Refunds up to $100 are auto-approved [doc_1]."
    while True:
        try:
            ans = input(f"Draft answer [{default_ans}] (or 'q'): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting playground.")
            break
        if ans.lower() == "q":
            break
        ans = ans or default_ans
        print("  -> extract_citations:", extract_citations(ans))
        print("  -> verify_citations :", verify_citations(ans, retrieved))


def run_checks() -> None:
    """Run friendly [PASS]/[FAIL] checks for extract_citations and verify_citations."""
    try:
        c1 = extract_citations("See [doc_2], [doc_1], and again [doc_2].")
        c2 = extract_citations("No tags here.")
        ok1, msg1 = verify_citations("Policy allows 14-day refunds [doc_1].", {"doc_1", "doc_2"})
        ok2, msg2 = verify_citations("Policy allows refunds.", {"doc_1"})
        ok3, msg3 = verify_citations("See [doc_9] and [doc_1].", {"doc_1"})
    except NotImplementedError as exc:
        print(f"[TODO] {exc} — complete the TODO functions in exercise_18.py and re-run.")
        sys.exit(1)

    results = [
        ("Deduplicate preserving first-seen order", c1 == ["doc_2", "doc_1"]),
        ("Return [] when no citation tags exist", c2 == []),
        ("Valid cited ID passes verification", (ok1, msg1) == (True, "OK")),
        ("Uncited answer rejected as Missing", ok2 is False and "Missing" in msg2),
        ("Unknown [doc_9] flagged as fabricated", ok3 is False and "doc_9" in msg3),
    ]
    failed = False
    for label, ok in results:
        print(f"[{'PASS' if ok else 'FAIL'}] {label}")
        if not ok:
            failed = True
    if failed:
        sys.exit(1)

    print("All Lesson 18 checks passed!")
    live_scenario_demo()
    if (sys.stdin.isatty() and "--no-interactive" not in sys.argv) or "--interactive" in sys.argv:
        interactive_playground()


if __name__ == "__main__":
    run_checks()
