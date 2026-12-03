"""Unit tests for Module 06 Enterprise Policy & Runbook Copilot."""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rag_copilot


class TestHybridRagCopilot(unittest.TestCase):
    def setUp(self) -> None:
        docs = {
            "refund_policy": "Refunds under $100 are auto-approved within 14 days. Larger refunds require finance approval.",
            "outage_runbook": "For ERR_503 checkout-api failures, check connection pool limits and restart edge workers.",
        }
        self.chunks = [
            c
            for doc_id, txt in docs.items()
            for c in rag_copilot.chunk_document(doc_id, txt, chunk_size=14, overlap=3)
        ]
        self.retriever = rag_copilot.HybridRetriever(self.chunks)

    def test_hybrid_search_finds_exact_error_code(self) -> None:
        results = self.retriever.search("ERR_503 checkout-api", top_k=1)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].source, "outage_runbook")

    def test_citation_verifier_blocks_fabricated_citations(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            store = rag_copilot.SQLiteSessionStore(Path(tmp) / "test.db")
            bad_copilot = rag_copilot.PolicyCopilot(
                self.retriever,
                store,
                answer_generator=lambda q, chunks: "Always restart everything [doc_999].",
            )
            res = bad_copilot.ask("t1", "ERR_503")
            self.assertFalse(res["verified"])
            self.assertIn("Fabricated", str(res["reason"]))
            self.assertEqual(store.load_turns("t1"), [])
            store.close()

    def test_valid_answer_verified_and_persisted_across_reopen(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "copilot.db"
            s1 = rag_copilot.SQLiteSessionStore(db_path)
            copilot = rag_copilot.PolicyCopilot(self.retriever, s1)
            res = copilot.ask("thread-42", "How does ERR_503 get fixed?")
            self.assertTrue(res["verified"])
            self.assertTrue(len(res["citations"]) >= 1)  # type: ignore[arg-type]
            s1.close()

            s2 = rag_copilot.SQLiteSessionStore(db_path)
            turns = s2.load_turns("thread-42")
            s2.close()
            self.assertEqual(len(turns), 1)
            self.assertEqual(turns[0]["citations"], res["citations"])


if __name__ == "__main__":
    unittest.main()
