"""Unit tests for the Enterprise Policy & Runbook Copilot (Module 14 Project)."""

from __future__ import annotations

import pathlib
import sys
import unittest

PROJECT_DIR = pathlib.Path(__file__).resolve().parent
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

from rag_copilot import (  # noqa: E402
    BM25Index,
    CitationVerifier,
    ConceptEmbeddingAdapter,
    Document,
    HybridRAGRetriever,
    PolicyCopilot,
    SAFE_REFUSAL,
    build_enterprise_knowledge_base,
    chunk_corpus,
    chunk_document,
    cosine_similarity,
    extract_citations,
    tokenize,
)


class TestHybridRAGCopilot(unittest.TestCase):
    def setUp(self) -> None:
        self.kb = build_enterprise_knowledge_base()
        self.chunks = chunk_corpus(self.kb, chunk_size=20, overlap=5)

    def test_chunk_document_preserves_metadata_and_overlap(self) -> None:
        doc = Document(
            doc_id="POL-TEST",
            title="Test Policy",
            section="ops",
            text=" ".join(f"word{i}" for i in range(1, 21)),
        )
        chunks = chunk_document(doc, chunk_size=8, overlap=3)
        self.assertEqual(len(chunks), 4)
        self.assertEqual(chunks[0].chunk_id, "POL-TEST#c0")
        self.assertEqual(chunks[1].chunk_id, "POL-TEST#c1")
        self.assertEqual(chunks[1].section, "ops")
        self.assertEqual(chunks[1].chunk_index, 1)
        # Last 3 words of chunk 0 must overlap with first 3 words of chunk 1.
        self.assertEqual(chunks[0].text.split()[-3:], chunks[1].text.split()[:3])

    def test_chunk_document_rejects_invalid_window(self) -> None:
        doc = Document("D1", "Title", "s", "hello world")
        with self.assertRaises(ValueError):
            chunk_document(doc, chunk_size=0, overlap=0)
        with self.assertRaises(ValueError):
            chunk_document(doc, chunk_size=5, overlap=5)
        with self.assertRaises(ValueError):
            chunk_document(doc, chunk_size=5, overlap=-1)

    def test_tokenize_preserves_error_codes_and_drops_stop_words(self) -> None:
        toks = tokenize("The error E503-AUTH is documented in POL-104.")
        self.assertIn("e503-auth", toks)
        self.assertIn("pol-104", toks)
        self.assertNotIn("the", toks)
        self.assertNotIn("in", toks)

    def test_bm25_surfaces_exact_error_code_first(self) -> None:
        index = BM25Index(self.chunks)
        hits = index.search("E503-AUTH", top_k=2)
        self.assertTrue(hits)
        self.assertEqual(hits[0][0].doc_id, "RB-AUTH")

        bill_hits = index.search("E504-BILL", top_k=2)
        self.assertTrue(bill_hits)
        self.assertEqual(bill_hits[0][0].doc_id, "RB-BILL")

    def test_cosine_similarity_handles_zero_and_mismatch(self) -> None:
        self.assertEqual(cosine_similarity([0.0, 0.0], [1.0, 2.0]), 0.0)
        self.assertAlmostEqual(cosine_similarity([1.0, 2.0], [2.0, 4.0]), 1.0, places=9)
        self.assertAlmostEqual(cosine_similarity([1.0, 0.0], [0.0, 1.0]), 0.0, places=9)
        with self.assertRaises(ValueError):
            cosine_similarity([1.0, 2.0], [1.0])

    def test_embedding_adapter_matches_paraphrase_deterministically(self) -> None:
        embedder = ConceptEmbeddingAdapter()
        v1 = embedder.embed("Someone took my work computer!")
        v2 = embedder.embed("Someone took my work computer!")
        self.assertEqual(v1, v2)
        stolen_doc = embedder.embed("Report a lost or stolen laptop to security.")
        travel_doc = embedder.embed("Submit hotel and meal receipts after travel.")
        self.assertGreater(
            cosine_similarity(v1, stolen_doc),
            cosine_similarity(v1, travel_doc),
        )

    def test_hybrid_rrf_combines_exact_and_semantic_and_filters_section(self) -> None:
        retriever = HybridRAGRetriever(self.chunks, rrf_k=60)

        exact_hits = retriever.retrieve("E503-AUTH timeout", top_k=2)
        self.assertEqual(exact_hits[0].chunk.doc_id, "RB-AUTH")
        self.assertIsNotNone(exact_hits[0].bm25_rank)
        self.assertIsNotNone(exact_hits[0].vector_rank)

        paraphrase_hits = retriever.retrieve("How do I get my money back?", top_k=2)
        self.assertEqual(paraphrase_hits[0].chunk.doc_id, "POL-104")
        self.assertIsNotNone(paraphrase_hits[0].vector_rank)

        # Deduplication: all chunk IDs in results are unique.
        ids = [h.chunk.chunk_id for h in exact_hits]
        self.assertEqual(len(ids), len(set(ids)))

        # Section filter strictly limits results to requested section.
        sec_hits = retriever.retrieve("token rotate revoke", top_k=3, section="security")
        self.assertTrue(sec_hits)
        self.assertTrue(all(h.chunk.section == "security" for h in sec_hits))

    def test_citation_verifier_allows_grounded_and_blocks_hallucinations(self) -> None:
        retriever = HybridRAGRetriever(self.chunks)
        hits = retriever.retrieve("POL-104 refund $500", top_k=2)
        verifier = CitationVerifier()

        # Ensure we cite whichever chunk actually contains "$500 or more".
        target_chunk = next(h.chunk for h in hits if "finance director" in h.chunk.text)
        good_grounded = (
            f"Refunds of $500 or more require finance director approval [{target_chunk.chunk_id}]."
        )
        rep_good = verifier.verify(good_grounded, hits)
        self.assertTrue(rep_good.grounded)
        self.assertEqual(rep_good.faithfulness, 1.0)
        self.assertEqual(rep_good.final_answer, good_grounded)

        # Altered dollar amount must fail numeric consistency guard.
        bad_num = f"Refunds of $9999 require finance director approval [{target_chunk.chunk_id}]."
        rep_num = verifier.verify(bad_num, hits)
        self.assertFalse(rep_num.grounded)
        self.assertEqual(rep_num.final_answer, SAFE_REFUSAL)

        # Fake citation ID must be flagged and blocked.
        bad_cid = "Refunds of $500 require finance director approval [POL-999]."
        rep_cid = verifier.verify(bad_cid, hits)
        self.assertFalse(rep_cid.grounded)
        self.assertEqual(rep_cid.invalid_citations, ["POL-999"])
        self.assertEqual(rep_cid.final_answer, SAFE_REFUSAL)

        # Uncited sentence must be blocked.
        uncited = "Refunds of $500 require finance director approval."
        rep_uncited = verifier.verify(uncited, hits)
        self.assertFalse(rep_uncited.grounded)
        self.assertEqual(rep_uncited.final_answer, SAFE_REFUSAL)

    def test_extract_citations_preserves_order_and_deduplicates(self) -> None:
        text = "Check [POL-104#c0], then [RB-AUTH], and verify [POL-104#c0]."
        self.assertEqual(extract_citations(text), ["POL-104#c0", "RB-AUTH"])

    def test_copilot_end_to_end_grounded_refusal_and_hallucination_block(self) -> None:
        copilot = PolicyCopilot(self.kb, chunk_size=24, overlap=6)

        ok = copilot.answer("How do I handle error E503-AUTH?")
        self.assertTrue(ok.verification.grounded)
        self.assertEqual(ok.verification.faithfulness, 1.0)
        self.assertTrue(any(c.startswith("RB-AUTH") for c in ok.verification.citations_found))

        out_of_scope = copilot.answer("What is the office cafeteria menu on Fridays?")
        self.assertFalse(out_of_scope.verification.grounded)
        self.assertEqual(out_of_scope.verification.final_answer, SAFE_REFUSAL)

        bad_copilot = PolicyCopilot(
            self.kb,
            synthesizer=lambda _q, _hits: "Policy guarantees free jets [POL-999].",
        )
        blocked = bad_copilot.answer("What is the refund policy?")
        self.assertFalse(blocked.verification.grounded)
        self.assertEqual(blocked.verification.final_answer, SAFE_REFUSAL)


if __name__ == "__main__":
    unittest.main()
