import unittest
from eval import score_response


class EvaluationTests(unittest.TestCase):
    def test_api_failure_cannot_pass_a_refusal_case(self):
        result = score_response({"error": "HTTP 429"}, {"should_answer": False, "expected_keywords": []})
        self.assertFalse(result["passed"])

    def test_keyword_match_and_citation_presence_are_separate(self):
        case = {"should_answer": True, "expected_keywords": ["atomicity"]}
        result = score_response({"answer": "Atomicity", "citations": []}, case)
        self.assertTrue(result["passed"])
        self.assertFalse(result["has_citation"])
