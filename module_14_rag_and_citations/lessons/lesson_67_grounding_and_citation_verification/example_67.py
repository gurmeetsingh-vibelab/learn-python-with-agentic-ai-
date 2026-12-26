"""Lesson 67 Example: Grounding & Citation Verification with Regex.

Demonstrates deterministic guardrails that block hallucinated RAG answers:
- `re.findall`, capture groups `(...)`, and raw strings `r"..."`
- Extracting `[doc_id]` and `[chunk_id]` citations (e.g., `[POL-104#c0]`)
- Verifying every citation exists in retrieved context AND supports the claim's words/numbers
- Computing a `faithfulness` score and issuing a safe refusal when ungrounded
"""

from __future__ import annotations

from dataclasses import dataclass
import re

CITATION_RE = re.compile(r"\[([A-Z0-9-]+(?:#c\d+)?)\]")
WORD_RE = re.compile(r"\$?\d+|[a-z]{3,}")
STOP_WORDS: frozenset[str] = frozenset(
    {
        "all", "and", "are", "can", "for", "from", "have", "must", "not",
        "our", "per", "that", "the", "this", "with", "within", "your",
    }
)
SAFE_REFUSAL = (
    "I cannot verify a complete answer from the retrieved policy documents. "
    "Please consult the owning team or broaden your search."
)


@dataclass(frozen=True)
class RetrievedChunk:
    chunk_id: str
    doc_id: str
    text: str


@dataclass(frozen=True)
class VerificationReport:
    faithfulness: float
    grounded: bool
    citations_found: list[str]
    invalid_citations: list[str]
    unsupported_claims: list[str]
    final_answer: str


def extract_citations(text: str) -> list[str]:
    """Extract unique citation IDs in order of appearance."""
    seen: set[str] = set()
    ordered: list[str] = []
    for cid in CITATION_RE.findall(text):
        if cid not in seen:
            seen.add(cid)
            ordered.append(cid)
    return ordered


def _content_terms(text: str) -> set[str]:
    cleaned = CITATION_RE.sub("", text).lower()
    return {tok for tok in WORD_RE.findall(cleaned) if tok not in STOP_WORDS}


def _numbers(text: str) -> set[str]:
    cleaned = CITATION_RE.sub("", text).lower()
    return set(re.findall(r"\$?\d+", cleaned))


def verify_answer(
    draft_answer: str,
    retrieved_chunks: list[RetrievedChunk],
    min_overlap: float = 0.5,
    min_faithfulness: float = 1.0,
) -> VerificationReport:
    """Verify every sentence in `draft_answer` is backed by cited retrieved text."""
    by_chunk_id = {ch.chunk_id: ch.text for ch in retrieved_chunks}
    by_doc_id: dict[str, str] = {}
    for ch in retrieved_chunks:
        by_doc_id[ch.doc_id] = (by_doc_id.get(ch.doc_id, "") + " " + ch.text).strip()

    def lookup(cid: str) -> str | None:
        return by_chunk_id.get(cid) or by_doc_id.get(cid)

    citations_found = extract_citations(draft_answer)
    invalid_citations = [cid for cid in citations_found if lookup(cid) is None]

    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", draft_answer.strip()) if s.strip()]
    unsupported: list[str] = []
    supported_count = 0

    for sentence in sentences:
        sent_cids = CITATION_RE.findall(sentence)
        if not sent_cids:
            unsupported.append(f"Missing citation: {sentence}")
            continue

        valid_texts = [t for cid in sent_cids if (t := lookup(cid)) is not None]
        if len(valid_texts) != len(sent_cids):
            unsupported.append(f"Unknown citation ID in: {sentence}")
            continue

        combined_source = " ".join(valid_texts)
        claim_terms = _content_terms(sentence)
        source_terms = _content_terms(combined_source)
        claim_nums = _numbers(sentence)
        source_nums = _numbers(combined_source)

        nums_ok = claim_nums.issubset(source_nums)
        overlap = (
            len(claim_terms & source_terms) / len(claim_terms) if claim_terms else 0.0
        )

        if nums_ok and overlap >= min_overlap:
            supported_count += 1
        else:
            unsupported.append(
                f"Low support (overlap={overlap:.2f}, nums_ok={nums_ok}): {sentence}"
            )

    faithfulness = supported_count / len(sentences) if sentences else 0.0
    grounded = faithfulness >= min_faithfulness and not invalid_citations
    final_answer = draft_answer if grounded else SAFE_REFUSAL

    return VerificationReport(
        faithfulness=round(faithfulness, 3),
        grounded=grounded,
        citations_found=citations_found,
        invalid_citations=invalid_citations,
        unsupported_claims=unsupported,
        final_answer=final_answer,
    )


def main() -> None:
    retrieved = [
        RetrievedChunk(
            "POL-104#c0",
            "POL-104",
            "Refunds of $500 or more require finance director approval within 2 days.",
        ),
        RetrievedChunk(
            "POL-301#c0",
            "POL-301",
            "Report a stolen laptop to security so tokens can be revoked immediately.",
        ),
    ]

    drafts = [
        (
            "Grounded draft",
            "Refunds of $500 or more require finance director approval [POL-104#c0]. "
            "Report a stolen laptop to security immediately [POL-301].",
        ),
        (
            "Hallucinated number & fake citation",
            "Refunds of $1000 require finance approval [POL-104#c0]. "
            "Employees also get unlimited travel upgrades [POL-999].",
        ),
        (
            "Uncited claim",
            "Refunds of $500 or more require finance director approval.",
        ),
    ]

    for label, draft in drafts:
        report = verify_answer(draft, retrieved)
        print(f"=== {label} ===")
        print(f"  citations_found:   {report.citations_found}")
        print(f"  invalid_citations: {report.invalid_citations}")
        print(f"  faithfulness:      {report.faithfulness}")
        print(f"  grounded:          {report.grounded}")
        if report.unsupported_claims:
            print("  unsupported:")
            for reason in report.unsupported_claims:
                print(f"    - {reason}")
        print(f"  final_answer:      {report.final_answer}\n")


if __name__ == "__main__":
    main()
