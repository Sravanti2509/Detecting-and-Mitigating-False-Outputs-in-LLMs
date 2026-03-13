"""Unit tests for the ConfidenceScorer module (FR11)."""
import unittest
from analyzer.confidence_scorer import ConfidenceScorer


class TestConfidenceScorer(unittest.TestCase):
    def setUp(self):
        self.scorer = ConfidenceScorer()

    def _score(self, text, **extra_features):
        features = {
            "hedge_ratio": 0,
            "certainty_ratio": 0,
            "numeric_claims": 0,
            "named_entities": [],
            "word_count": len(text.split()),
            "sentence_count": max(text.count(".") + text.count("!") + text.count("?"), 1),
            "vague_word_count": 0,
            "vocabulary_richness": 0.5,
            "entropy": 5.0,
        }
        features.update(extra_features)
        return self.scorer.score(text, features)

    # ── Language confidence ──
    def test_hedged_language_lower_confidence(self):
        hedged = self._score("I think maybe this is probably true perhaps.", hedge_ratio=0.1)
        confident = self._score("This is definitively a verified and confirmed fact.", hedge_ratio=0)
        self.assertLess(hedged["score"], confident["score"])

    def test_overconfident_language_flagged(self):
        result = self._score("This is definitely absolutely certainly true.", certainty_ratio=0.1)
        self.assertIn("language_confidence", result["details"])

    # ── Specificity ──
    def test_specific_text_higher_score(self):
        vague = self._score("Something happened somehow.", vague_word_count=2, numeric_claims=0, named_entities=[])
        specific = self._score("In 2023, Google reported $307 billion revenue.", numeric_claims=3, named_entities=["Google"])
        self.assertGreater(specific["score"], vague["score"])

    # ── Completeness ──
    def test_complete_response_higher_score(self):
        short = self._score("Yes.", sentence_count=1, word_count=1)
        complete = self._score(
            "Python is a programming language. It was created by Guido van Rossum. "
            "It is widely used in data science and web development. "
            "Python supports multiple programming paradigms. It has a large standard library.",
            sentence_count=5, word_count=35
        )
        self.assertGreater(complete["score"], short["score"])

    # ── Score range ──
    def test_score_in_valid_range(self):
        result = self._score("A normal sentence.")
        self.assertTrue(0 <= result["score"] <= 1)

    # ── Return structure ──
    def test_result_structure(self):
        result = self._score("Test sentence.")
        self.assertIn("score", result)
        self.assertIn("details", result)
        self.assertIn("language_confidence", result["details"])
        self.assertIn("specificity", result["details"])
        self.assertIn("consistency", result["details"])
        self.assertIn("completeness", result["details"])

    # ── All detail scores in range ──
    def test_detail_scores_in_range(self):
        result = self._score("A test with some numbers 2023 and entities Python.")
        for key, value in result["details"].items():
            self.assertTrue(0 <= value <= 1, f"{key} = {value} out of range")


if __name__ == "__main__":
    unittest.main()
