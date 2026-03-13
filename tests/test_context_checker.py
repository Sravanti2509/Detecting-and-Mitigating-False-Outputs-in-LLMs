"""Unit tests for the ContextChecker module (FR7)."""
import unittest
from analyzer.context_checker import ContextChecker


class TestContextChecker(unittest.TestCase):
    def setUp(self):
        self.checker = ContextChecker()

    def _check(self, prompt, response):
        features = {"named_entities": [], "word_count": len(response.split())}
        return self.checker.check(prompt, response, features)

    # ── High relevance ──
    def test_highly_relevant_response(self):
        result = self._check(
            "What is Python programming language?",
            "Python is a high-level programming language created by Guido van Rossum."
        )
        self.assertGreater(result["score"], 0.4)
        self.assertIn("topic_relevance", result["details"])

    # ── Low relevance ──
    def test_off_topic_response(self):
        result = self._check(
            "What is Python programming language?",
            "The weather today is sunny and warm with clear blue skies and gentle breezes."
        )
        self.assertLess(result["score"], 0.5)

    # ── Issues detection ──
    def test_issues_reported_for_divergence(self):
        result = self._check(
            "Explain quantum computing",
            "Bananas are a great source of potassium and vitamins."
        )
        self.assertGreater(len(result["issues"]), 0)

    # ── Perfect match ──
    def test_exact_prompt_in_response(self):
        result = self._check(
            "What is AI?",
            "What is AI? AI stands for Artificial Intelligence."
        )
        self.assertGreater(result["score"], 0.5)

    # ── Return structure ──
    def test_result_structure(self):
        result = self._check("Test prompt", "Test response")
        self.assertIn("score", result)
        self.assertIn("details", result)
        self.assertIn("issues", result)
        self.assertIsInstance(result["score"], float)
        self.assertTrue(0 <= result["score"] <= 1)

    # ── Edge cases ──
    def test_empty_prompt(self):
        result = self._check("", "Some response text here.")
        self.assertIn("score", result)

    def test_empty_response(self):
        result = self._check("Test prompt", "")
        self.assertIn("score", result)

    def test_single_word_inputs(self):
        result = self._check("Python", "Python")
        self.assertGreater(result["score"], 0.3)


if __name__ == "__main__":
    unittest.main()
