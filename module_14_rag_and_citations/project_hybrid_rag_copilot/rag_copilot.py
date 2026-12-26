"""Module 14 Project: Enterprise Policy & Runbook Copilot (Hybrid RAG + Citations).

100% Python standard library implementation combining every concept from Lessons 63–67:
- Document loading & overlapping sliding-window chunking with metadata
- BM25 keyword retrieval (preserving error codes & policy IDs like E503-AUTH, POL-104)
- Pure-Python deterministic embeddings & cosine similarity with zero-vector safety
- Hybrid retrieval via Reciprocal Rank Fusion (RRF) with optional section filters
- Regex citation extraction, grounding & numeric consistency verification, and safe refusal
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass
import hashlib
import math
import re

TOKEN_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
CITATION_RE = re.compile(r"\[([A-Z0-9-]+(?:#c\d+)?)\]")
WORD_RE = re.compile(r"\$?\d+|[a-z]{3,}")
NUMBER_RE = re.compile(r"\$?\d+")

STOP_WORDS: frozenset[str] = frozenset(
    {
        "a", "all", "an", "and", "are", "as", "at", "be", "by", "can", "do",
        "for", "from", "have", "how", "in", "is", "it", "must", "my", "not",
        "of", "on", "or", "our", "per", "that", "the", "this", "to", "what",
        "when", "with", "within", "your",
    }
)

SAFE_REFUSAL = (
    "I cannot verify a grounded answer from the retrieved policy and runbook "
    "documents. Please consult the owning team or refine your query."
)

DEFAULT_CONCEPTS: dict[str, tuple[str, ...]] = {
    "billing_refund": ("refund", "refunds", "reimburse", "money", "back", "credit", "charge"),
    "approval": ("approve", "approved", "approval", "signoff", "director", "manager", "permission"),
    "auth_login": ("auth", "login", "signin", "password", "token", "tokens", "credential", "rotate", "sso"),
    "security_incident": ("stolen", "lost", "took", "missing", "laptop", "computer", "breach", "security", "revoke", "wipe"),
    "latency_outage": ("slow", "latency", "timeout", "timed", "down", "outage", "retry", "backoff", "lag", "failover"),
    "expense_travel": ("hotel", "flight", "meal", "meals", "receipt", "receipts", "travel", "expense", "invoice"),
    "database_ops": ("database", "postgres", "replica", "replication", "backup", "batch", "imports", "primary"),
}


@dataclass(frozen=True)
class Document:
    """Source policy or incident runbook document."""

    doc_id: str
    title: str
    section: str
    text: str


@dataclass(frozen=True)
class Chunk:
    """Retrieval-sized slice of a Document with traceable provenance metadata."""

    chunk_id: str
    doc_id: str
    title: str
    section: str
    chunk_index: int
    text: str


@dataclass(frozen=True)
class SearchHit:
    """Hybrid retrieval result with per-retriever score and rank breakdown."""

    chunk: Chunk
    rrf_score: float
    bm25_rank: int | None
    bm25_score: float
    vector_rank: int | None
    vector_score: float


@dataclass(frozen=True)
class VerificationReport:
    """Audit result produced by CitationVerifier for one draft answer."""

    grounded: bool
    faithfulness: float
    citations_found: list[str]
    invalid_citations: list[str]
    unsupported_claims: list[str]
    final_answer: str


@dataclass(frozen=True)
class CopilotResponse:
    """Complete auditable response returned by PolicyCopilot.answer()."""

    question: str
    retrieved_hits: list[SearchHit]
    draft_answer: str
    verification: VerificationReport


def tokenize(text: str, drop_stop_words: bool = True) -> list[str]:
    """Lowercase text while keeping hyphenated IDs like `e503-auth` and `pol-104` intact."""
    tokens = TOKEN_RE.findall(text.lower())
    if drop_stop_words:
        return [tok for tok in tokens if tok not in STOP_WORDS]
    return tokens


def chunk_document(doc: Document, chunk_size: int = 24, overlap: int = 6) -> list[Chunk]:
    """Split a Document into overlapping word chunks with full source metadata."""
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")
    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must satisfy 0 <= overlap < chunk_size")

    words = doc.text.split()
    if not words:
        return []

    step = chunk_size - overlap
    chunks: list[Chunk] = []
    start = 0
    chunk_index = 0

    while start < len(words):
        window = words[start : start + chunk_size]
        chunks.append(
            Chunk(
                chunk_id=f"{doc.doc_id}#c{chunk_index}",
                doc_id=doc.doc_id,
                title=doc.title,
                section=doc.section,
                chunk_index=chunk_index,
                text=" ".join(window),
            )
        )
        if start + chunk_size >= len(words):
            break
        start += step
        chunk_index += 1

    return chunks


def chunk_corpus(
    docs: list[Document], chunk_size: int = 24, overlap: int = 6
) -> list[Chunk]:
    """Chunk every document in order into one flat list."""
    corpus: list[Chunk] = []
    for doc in docs:
        corpus.extend(chunk_document(doc, chunk_size=chunk_size, overlap=overlap))
    return corpus


class BM25Index:
    """Pure-Python BM25 lexical index tuned for exact IDs and domain keywords."""

    def __init__(self, chunks: list[Chunk], k1: float = 1.5, b: float = 0.75) -> None:
        self.chunks = list(chunks)
        self.k1 = k1
        self.b = b
        self._tokenized = [tokenize(ch.text) for ch in self.chunks]
        self._term_freqs = [Counter(toks) for toks in self._tokenized]
        self._doc_lengths = [len(toks) for toks in self._tokenized]
        self._avg_dl = (
            sum(self._doc_lengths) / len(self._doc_lengths) if self._doc_lengths else 0.0
        )

        df: Counter[str] = Counter()
        for toks in self._tokenized:
            for term in set(toks):
                df[term] += 1
        num_docs = len(self.chunks)
        self._idf = {
            term: math.log(1.0 + (num_docs - freq + 0.5) / (freq + 0.5))
            for term, freq in df.items()
        }

    def search(
        self,
        query: str,
        top_k: int = 5,
        section: str | None = None,
    ) -> list[tuple[Chunk, float]]:
        """Return top-k `(Chunk, bm25_score)` hits with score > 0."""
        if top_k <= 0 or self._avg_dl == 0.0:
            return []
        query_terms = tokenize(query)
        if not query_terms:
            return []

        scored: list[tuple[Chunk, float]] = []
        for idx, chunk in enumerate(self.chunks):
            if section is not None and chunk.section != section:
                continue
            tf_map = self._term_freqs[idx]
            dl = self._doc_lengths[idx]
            total = 0.0
            for term in query_terms:
                tf = tf_map.get(term, 0)
                if tf == 0:
                    continue
                denom = tf + self.k1 * (1.0 - self.b + self.b * (dl / self._avg_dl))
                total += self._idf.get(term, 0.0) * ((tf * (self.k1 + 1.0)) / denom)
            if total > 0.0:
                scored.append((chunk, total))

        scored.sort(key=lambda pair: (-pair[1], pair[0].chunk_id))
        return scored[:top_k]


def dot_product(a: list[float], b: list[float]) -> float:
    """Compute dot product of equal-length vectors."""
    if len(a) != len(b):
        raise ValueError(f"vector lengths must match: {len(a)} != {len(b)}")
    return sum(x * y for x, y in zip(a, b, strict=True))


def magnitude(vec: list[float]) -> float:
    """Compute Euclidean (L2) norm of `vec`."""
    return math.sqrt(sum(x * x for x in vec))


def cosine_similarity(a: list[float], b: list[float]) -> float:
    """Compute cosine similarity in [-1, 1], returning 0.0 on zero vectors."""
    if len(a) != len(b):
        raise ValueError(f"vector lengths must match: {len(a)} != {len(b)}")
    mag_a = magnitude(a)
    mag_b = magnitude(b)
    if mag_a == 0.0 or mag_b == 0.0:
        return 0.0
    return dot_product(a, b) / (mag_a * mag_b)


class ConceptEmbeddingAdapter:
    """Deterministic pure-Python embedding adapter (concept groups + char 3-grams).

    Its `.embed(text)` interface mirrors live embedding APIs so you can swap in
    a neural embedding model later without changing the retriever.
    """

    def __init__(
        self,
        concepts: dict[str, tuple[str, ...]] | None = None,
        ngram_buckets: int = 16,
    ) -> None:
        self._concepts = tuple((concepts or DEFAULT_CONCEPTS).values())
        self._ngram_buckets = ngram_buckets

    @staticmethod
    def _signed_bucket(piece: str, num_buckets: int) -> tuple[int, float]:
        digest = hashlib.blake2b(piece.encode("utf-8"), digest_size=4).digest()
        val = int.from_bytes(digest, "big")
        bucket = val % num_buckets
        sign = 1.0 if ((val >> 8) & 1) else -1.0
        return bucket, sign

    def embed(self, text: str) -> list[float]:
        """Convert text into a fixed-length deterministic float vector."""
        vec = [0.0] * (len(self._concepts) + self._ngram_buckets)
        lowered = text.lower()
        words = [w for w in re.findall(r"[a-z0-9]+", lowered) if w not in STOP_WORDS]

        for idx, keywords in enumerate(self._concepts):
            for word in words:
                if word in keywords:
                    vec[idx] += 3.0

        offset = len(self._concepts)
        if self._ngram_buckets > 0:
            for word in words:
                for i in range(max(0, len(word) - 2)):
                    trigram = word[i : i + 3]
                    bucket, sign = self._signed_bucket(trigram, self._ngram_buckets)
                    vec[offset + bucket] += 0.2 * sign

        return vec


class HybridRAGRetriever:
    """Combines BM25 lexical search and vector cosine similarity using RRF."""

    def __init__(
        self,
        chunks: list[Chunk],
        embedder: ConceptEmbeddingAdapter | None = None,
        rrf_k: int = 60,
        min_vector_score: float = 0.4,
    ) -> None:
        if rrf_k < 0:
            raise ValueError("rrf_k must be >= 0")
        self.chunks = list(chunks)
        self.embedder = embedder or ConceptEmbeddingAdapter()
        self.rrf_k = rrf_k
        self.min_vector_score = min_vector_score
        self._bm25 = BM25Index(self.chunks)
        self._vectors = [self.embedder.embed(ch.text) for ch in self.chunks]

    def _vector_search(
        self,
        query: str,
        top_k: int,
        section: str | None = None,
    ) -> list[tuple[Chunk, float]]:
        q_vec = self.embedder.embed(query)
        scored: list[tuple[Chunk, float]] = []
        for chunk, vec in zip(self.chunks, self._vectors, strict=True):
            if section is not None and chunk.section != section:
                continue
            sim = cosine_similarity(q_vec, vec)
            if sim >= self.min_vector_score:
                scored.append((chunk, sim))
        scored.sort(key=lambda pair: (-pair[1], pair[0].chunk_id))
        return scored[:top_k]

    def retrieve(
        self,
        query: str,
        top_k: int = 3,
        candidate_k: int = 8,
        section: str | None = None,
    ) -> list[SearchHit]:
        """Fuse BM25 and cosine rankings with Reciprocal Rank Fusion (`1 / (k + rank)`)."""
        if top_k <= 0 or not query.strip():
            return []

        bm25_hits = self._bm25.search(query, top_k=candidate_k, section=section)
        vector_hits = self._vector_search(query, top_k=candidate_k, section=section)

        fused: dict[str, dict[str, object]] = {}

        def _ensure(chunk: Chunk) -> dict[str, object]:
            return fused.setdefault(
                chunk.chunk_id,
                {
                    "chunk": chunk,
                    "rrf": 0.0,
                    "bm25_rank": None,
                    "bm25_score": 0.0,
                    "vector_rank": None,
                    "vector_score": 0.0,
                },
            )

        for rank, (chunk, score) in enumerate(bm25_hits, start=1):
            entry = _ensure(chunk)
            if entry["bm25_rank"] is None:
                entry["rrf"] = float(entry["rrf"]) + (1.0 / (self.rrf_k + rank))
                entry["bm25_rank"] = rank
                entry["bm25_score"] = score

        for rank, (chunk, score) in enumerate(vector_hits, start=1):
            entry = _ensure(chunk)
            if entry["vector_rank"] is None:
                entry["rrf"] = float(entry["rrf"]) + (1.0 / (self.rrf_k + rank))
                entry["vector_rank"] = rank
                entry["vector_score"] = score

        results = [
            SearchHit(
                chunk=entry["chunk"],  # type: ignore[arg-type]
                rrf_score=float(entry["rrf"]),
                bm25_rank=entry["bm25_rank"],  # type: ignore[arg-type]
                bm25_score=float(entry["bm25_score"]),
                vector_rank=entry["vector_rank"],  # type: ignore[arg-type]
                vector_score=float(entry["vector_score"]),
            )
            for entry in fused.values()
        ]
        results.sort(key=lambda hit: (-hit.rrf_score, hit.chunk.chunk_id))
        return results[:top_k]


def extract_citations(text: str) -> list[str]:
    """Extract unique `[doc_id]` / `[chunk_id]` citations preserving first-seen order."""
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
    return set(NUMBER_RE.findall(cleaned))


class CitationVerifier:
    """Deterministic grounding guard verifying citations, word overlap, and numbers."""

    def __init__(
        self,
        min_overlap: float = 0.5,
        min_faithfulness: float = 1.0,
        refusal_message: str = SAFE_REFUSAL,
    ) -> None:
        self.min_overlap = min_overlap
        self.min_faithfulness = min_faithfulness
        self.refusal_message = refusal_message

    def verify(self, draft_answer: str, retrieved_hits: list[SearchHit]) -> VerificationReport:
        """Verify every sentence of `draft_answer` against the retrieved chunks."""
        if not draft_answer.strip() or not retrieved_hits:
            return VerificationReport(
                grounded=False,
                faithfulness=0.0,
                citations_found=extract_citations(draft_answer),
                invalid_citations=extract_citations(draft_answer),
                unsupported_claims=["No retrieved context available."] if not retrieved_hits else ["Empty draft answer."],
                final_answer=self.refusal_message,
            )

        by_chunk_id: dict[str, str] = {}
        by_doc_id: dict[str, str] = {}
        for hit in retrieved_hits:
            by_chunk_id[hit.chunk.chunk_id] = hit.chunk.text
            by_doc_id[hit.chunk.doc_id] = (
                by_doc_id.get(hit.chunk.doc_id, "") + " " + hit.chunk.text
            ).strip()

        def _lookup(cid: str) -> str | None:
            return by_chunk_id.get(cid) or by_doc_id.get(cid)

        citations_found = extract_citations(draft_answer)
        invalid_citations = [cid for cid in citations_found if _lookup(cid) is None]

        sentences = [
            s.strip()
            for s in re.split(r"(?<=[.!?])\s+", draft_answer.strip())
            if s.strip()
        ]
        unsupported: list[str] = []
        supported_count = 0

        for sentence in sentences:
            sent_cids = CITATION_RE.findall(sentence)
            if not sent_cids:
                unsupported.append(f"Missing citation: {sentence}")
                continue
            valid_texts = [t for cid in sent_cids if (t := _lookup(cid)) is not None]
            if len(valid_texts) != len(sent_cids):
                unsupported.append(f"Unknown citation ID in: {sentence}")
                continue

            combined_source = " ".join(valid_texts)
            claim_nums = _numbers(sentence)
            source_nums = _numbers(combined_source)
            nums_ok = claim_nums.issubset(source_nums)

            claim_terms = _content_terms(sentence)
            source_terms = _content_terms(combined_source)
            overlap = (
                len(claim_terms & source_terms) / len(claim_terms)
                if claim_terms
                else 0.0
            )
            if nums_ok and overlap >= self.min_overlap:
                supported_count += 1
            else:
                unsupported.append(
                    f"Low support (overlap={overlap:.2f}, nums_ok={nums_ok}): {sentence}"
                )

        faithfulness = round(supported_count / len(sentences), 3) if sentences else 0.0
        grounded = faithfulness >= self.min_faithfulness and not invalid_citations
        final_answer = draft_answer if grounded else self.refusal_message

        return VerificationReport(
            grounded=grounded,
            faithfulness=faithfulness,
            citations_found=citations_found,
            invalid_citations=invalid_citations,
            unsupported_claims=unsupported,
            final_answer=final_answer,
        )


Synthesizer = Callable[[str, list[SearchHit]], str]


def default_synthesizer(question: str, hits: list[SearchHit]) -> str:
    """Extractive zero-LLM synthesizer citing `[chunk_id]` on every sentence."""
    if not hits:
        return ""
    cited_sentences: list[str] = []
    for hit in hits[:2]:
        for sent in re.split(r"(?<=[.!?])\s+", hit.chunk.text.strip()):
            clean = sent.strip().rstrip(".")
            if clean:
                cited_sentences.append(f"{clean} [{hit.chunk.chunk_id}].")
    return " ".join(cited_sentences)


class PolicyCopilot:
    """End-to-end Enterprise Policy & Runbook Copilot with Hybrid RAG + Citation Guard."""

    def __init__(
        self,
        documents: list[Document],
        chunk_size: int = 24,
        overlap: int = 6,
        rrf_k: int = 60,
        synthesizer: Synthesizer | None = None,
        verifier: CitationVerifier | None = None,
    ) -> None:
        self.documents = list(documents)
        self.chunks = chunk_corpus(self.documents, chunk_size=chunk_size, overlap=overlap)
        self.retriever = HybridRAGRetriever(self.chunks, rrf_k=rrf_k)
        self.synthesizer: Synthesizer = synthesizer or default_synthesizer
        self.verifier = verifier or CitationVerifier()

    def answer(
        self,
        question: str,
        top_k: int = 3,
        section: str | None = None,
    ) -> CopilotResponse:
        """Retrieve context, synthesize a cited draft, verify grounding, and return audit record."""
        hits = self.retriever.retrieve(question, top_k=top_k, section=section)
        if not hits:
            report = self.verifier.verify("", [])
            return CopilotResponse(
                question=question,
                retrieved_hits=[],
                draft_answer="",
                verification=report,
            )

        draft = self.synthesizer(question, hits)
        report = self.verifier.verify(draft, hits)
        return CopilotResponse(
            question=question,
            retrieved_hits=hits,
            draft_answer=draft,
            verification=report,
        )


def build_enterprise_knowledge_base() -> list[Document]:
    """Sample policy & runbook corpus demonstrating exact IDs, rules, and incident steps."""
    return [
        Document(
            doc_id="POL-101",
            title="Travel & Expense Policy",
            section="expenses",
            text=(
                "Employees must submit hotel and flight receipts within 7 days after "
                "returning from business travel. Meals over $75 require manager approval "
                "and an itemized invoice attached to the expense report."
            ),
        ),
        Document(
            doc_id="POL-104",
            title="Refund Approval Policy",
            section="billing",
            text=(
                "Standard refunds under $500 are approved automatically by support agents. "
                "Refunds of $500 or more require finance director approval within 2 business "
                "days. Original payment methods are credited within 5 business days."
            ),
        ),
        Document(
            doc_id="POL-202",
            title="Token Rotation Standard",
            section="security",
            text=(
                "All production service tokens must be rotated every 90 days. "
                "Emergency rotation is mandatory within 1 hour whenever credentials "
                "are exposed in logs or repositories."
            ),
        ),
        Document(
            doc_id="POL-301",
            title="Lost Device Response Policy",
            section="security",
            text=(
                "Employees must report a lost or stolen laptop to security immediately "
                "so SSO tokens can be revoked and remote device wipe initiated within "
                "30 minutes."
            ),
        ),
        Document(
            doc_id="RB-AUTH",
            title="Auth Gateway Runbook",
            section="runbooks",
            text=(
                "Error E503-AUTH indicates the auth-gateway signing service timed out. "
                "Check Redis latency first, then rotate stale gateway pods. "
                "Escalate to the Identity on-call engineer if errors persist past 10 minutes."
            ),
        ),
        Document(
            doc_id="RB-BILL",
            title="Billing Retry Runbook",
            section="runbooks",
            text=(
                "Billing webhook timeouts emit error E504-BILL. Retry failed charges "
                "with exponential backoff up to 5 attempts before routing to manual review."
            ),
        ),
        Document(
            doc_id="RB-DB",
            title="Database Failover Runbook",
            section="runbooks",
            text=(
                "If primary database replica lag exceeds 30 seconds, pause batch imports "
                "immediately. Promote the standby replica only after confirming zero "
                "uncommitted payment transactions."
            ),
        ),
    ]


def main() -> None:
    kb = build_enterprise_knowledge_base()
    copilot = PolicyCopilot(kb, chunk_size=24, overlap=6)

    demo_queries: list[tuple[str, str | None]] = [
        ("How do I handle error E503-AUTH?", None),
        ("How do I get my money back for a large charge?", None),
        ("Someone took my work computer!", "security"),
        ("What is the office cafeteria menu on Fridays?", None),
    ]

    for question, section in demo_queries:
        resp = copilot.answer(question, top_k=2, section=section)
        print(f"Q: {question!r} (section={section or 'all'})")
        if resp.retrieved_hits:
            for hit in resp.retrieved_hits:
                print(
                    f"  hit [{hit.chunk.chunk_id}] rrf={hit.rrf_score:.4f} "
                    f"(bm25={hit.bm25_rank}, vec={hit.vector_rank}/{hit.vector_score:.2f})"
                )
        else:
            print("  hit: (none)")
        print(
            f"  grounded={resp.verification.grounded} "
            f"faithfulness={resp.verification.faithfulness}"
        )
        print(f"  answer: {resp.verification.final_answer}\n")

    # Demonstrate blocking a hallucinated draft before it reaches the user.
    hallucinating_copilot = PolicyCopilot(
        kb,
        synthesizer=lambda _q, _hits: (
            "Refunds of $5000 require CEO approval [POL-104#c0]. "
            "Free upgrades are guaranteed [POL-999]."
        ),
    )
    blocked = hallucinating_copilot.answer("What is the refund approval limit?")
    print("Q: 'What is the refund approval limit?' (simulated hallucinating LLM)")
    print(f"  draft:             {blocked.draft_answer}")
    print(f"  invalid_citations: {blocked.verification.invalid_citations}")
    print(f"  faithfulness:      {blocked.verification.faithfulness}")
    print(f"  grounded:          {blocked.verification.grounded}")
    print(f"  safe_answer:       {blocked.verification.final_answer}")


if __name__ == "__main__":
    main()
