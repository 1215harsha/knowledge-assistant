import unittest
from types import SimpleNamespace
from unittest.mock import Mock
from fastapi.testclient import TestClient
from app import app, limiter
from rag import REFUSAL


class ApiTests(unittest.TestCase):
    def setUp(self):
        limiter.reset()
        self.client = TestClient(app)
        self.doc = SimpleNamespace(page_content="ACID includes atomicity.", metadata={"source": r"D:\notes\ACID.txt"})
        app.state.db = Mock()
        app.state.db.similarity_search_with_score.return_value = [(self.doc, 0.4)]
        app.state.llm = Mock()
        app.state.llm.invoke.return_value = SimpleNamespace(content="ACID includes atomicity [1].")

    def tearDown(self):
        app.state.db = app.state.llm = None

    def test_answer_exposes_cited_excerpt_without_absolute_path(self):
        response = self.client.post("/ask", json={"question": "What is ACID?"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["sources"], ["ACID.txt"])
        self.assertEqual(response.json()["citations"][0]["excerpt"], self.doc.page_content)

    def test_distant_chunks_are_excluded(self):
        app.state.db.similarity_search_with_score.return_value = [(self.doc, 9.0)]
        result = self.client.post("/ask", json={"question": "Bake a cake?"}).json()
        self.assertEqual(result["answer"], REFUSAL)
        self.assertEqual(result["sources"], [])
        app.state.llm.invoke.assert_not_called()

    def test_model_refusal_has_no_citations(self):
        app.state.llm.invoke.return_value.content = REFUSAL
        result = self.client.post("/ask", json={"question": "Unknown?"}).json()
        self.assertEqual(result["citations"], [])
        self.assertEqual(len(result["retrieved_context"]), 1)

    def test_uncited_passages_are_not_claimed_as_sources(self):
        app.state.llm.invoke.return_value.content = "An answer without citation."
        result = self.client.post("/ask", json={"question": "What is ACID?"}).json()
        self.assertEqual(result["sources"], [])
        self.assertEqual(len(result["retrieved_context"]), 1)

    def test_blank_and_long_questions_are_rejected(self):
        for question in ["   ", "x" * 1001]:
            self.assertEqual(self.client.post("/ask", json={"question": question}).status_code, 422)

    def test_provider_error_does_not_expose_details(self):
        app.state.llm.invoke.side_effect = RuntimeError("private-provider-details")
        response = self.client.post("/ask", json={"question": "What is ACID?"})
        self.assertEqual(response.status_code, 502)
        self.assertNotIn("private-provider-details", response.text)

    def test_readiness_returns_503(self):
        app.state.db = None
        self.assertEqual(self.client.get("/health").status_code, 503)
        self.assertEqual(self.client.post("/ask", json={"question": "Hello"}).status_code, 503)

    def test_rate_limit_is_enforced(self):
        for _ in range(10):
            self.assertEqual(self.client.post("/ask", json={"question": "What is ACID?"}).status_code, 200)
        self.assertEqual(self.client.post("/ask", json={"question": "What is ACID?"}).status_code, 429)


if __name__ == "__main__":
    unittest.main()
