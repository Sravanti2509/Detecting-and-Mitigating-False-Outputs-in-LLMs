"""Unit tests for the RepetitionDetector module (FR10)."""
import unittest
from analyzer.preprocessor import TextPreprocessor
from analyzer.repetition_detector import RepetitionDetector


class TestRepetitionDetector(unittest.TestCase):
    def setUp(self):
        self.detector = RepetitionDetector()
        self.preprocessor = TextPreprocessor()

    def _detect(self, text):
        preprocessed = self.preprocessor.preprocess(text)
        return self.detector.detect(text, preprocessed)

    # ── N-gram repetition ──
    def test_detects_ngram_repetition(self):
        text = "The quick brown fox. The quick brown fox. The quick brown fox. The quick brown fox."
        result = self._detect(text)
        self.assertGreater(len(result["issues"]), 0)

    def test_no_repetition_in_unique_text(self):
        text = "Python is versatile. JavaScript powers the web. Rust ensures memory safety."
        result = self._detect(text)
        ngram_issues = [i for i in result["issues"] if "repeated" in i.lower() or "repetit" in i.lower()]
        self.assertEqual(len(ngram_issues), 0)

    # ── Sentence repetition ──
    def test_detects_near_duplicate_sentences(self):
        text = (
            "Python is a popular programming language used worldwide. "
            "Python is a popular programming language used globally."
        )
        result = self._detect(text)
        self.assertIn("score", result)

    # ── Structural repetition ──
    def test_detects_structural_repetition(self):
        text = (
            "The system provides fast performance. "
            "The system provides reliable output. "
            "The system provides easy access. "
            "The system provides great results."
        )
        result = self._detect(text)
        self.assertGreater(len(result["issues"]), 0)

    # ── Score range ──
    def test_score_in_valid_range(self):
        result = self._detect("A simple unique sentence.")
        self.assertTrue(0 <= result["score"] <= 1)

    def test_repetitive_text_lower_score(self):
        unique = self._detect("Dogs are loyal. Cats are independent. Birds can fly.")
        repetitive = self._detect(
            "This is great. This is great. This is great. "
            "This is great. This is great. This is great."
        )
        self.assertGreater(unique["score"], repetitive["score"])

    # ── Return structure ──
    def test_result_structure(self):
        result = self._detect("Test sentence here.")
        self.assertIn("score", result)
        self.assertIn("details", result)
        self.assertIn("issues", result)
        self.assertIn("repeated_elements", result)
        self.assertIn("ngram_repetition", result["details"])
        self.assertIn("sentence_repetition", result["details"])
        self.assertIn("phrase_repetition", result["details"])
        self.assertIn("structural_repetition", result["details"])

    # ── Edge cases ──
    def test_empty_text(self):
        result = self._detect("")
        self.assertIn("score", result)

    def test_single_word(self):
        result = self._detect("Hello")
        self.assertIn("score", result)


if __name__ == "__main__":
    unittest.main()
