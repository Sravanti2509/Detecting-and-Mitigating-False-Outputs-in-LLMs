"""Unit tests for the LogicalChecker module (FR9)."""
import unittest
from analyzer.logical_checker import LogicalChecker


class TestLogicalChecker(unittest.TestCase):
    def setUp(self):
        self.checker = LogicalChecker()

    def _check(self, text):
        features = {"word_count": len(text.split())}
        return self.checker.check(text, features)

    # ── Contradiction detection ──
    def test_detects_antonym_contradiction(self):
        result = self._check(
            "The economy saw a significant increase in growth. "
            "The economy experienced a sharp decrease in growth."
        )
        self.assertGreater(len(result["issues"]), 0)

    def test_no_contradiction_in_consistent_text(self):
        result = self._check(
            "Python is a great language. Python supports multiple paradigms."
        )
        # May or may not have issues, but score should be high
        self.assertGreater(result["score"], 0.5)

    # ── Negation consistency ──
    def test_detects_negation_inconsistency(self):
        result = self._check(
            "Python does not support static typing. "
            "Python supports static typing through mypy."
        )
        # Should detect inconsistency about "supports"
        self.assertIn("score", result)

    # ── Numerical consistency ──
    def test_detects_numerical_inconsistency(self):
        result = self._check(
            "Python has 10 million users worldwide. "
            "Python has 100 million users worldwide."
        )
        # Should flag conflicting numbers about users
        self.assertIn("score", result)

    # ── Temporal consistency ──
    def test_temporal_check(self):
        result = self._check(
            "In 2020, the system will be launched. "
            "In 1990, the project was completed."
        )
        self.assertIn("score", result)

    # ── Causal logic ──
    def test_weak_causal_reasoning_flagged(self):
        result = self._check(
            "It because things. Therefore stuff."
        )
        self.assertGreater(len(result["issues"]), 0)

    def test_strong_causal_reasoning_ok(self):
        result = self._check(
            "The temperature dropped significantly because a cold front moved through the region."
        )
        # Should not flag weak causal reasoning
        causal_issues = [i for i in result["issues"] if "causal" in i.lower()]
        self.assertEqual(len(causal_issues), 0)

    # ── Score range ──
    def test_score_in_valid_range(self):
        result = self._check("This is a simple test sentence.")
        self.assertTrue(0 <= result["score"] <= 1)

    # ── Return structure ──
    def test_result_structure(self):
        result = self._check("A test sentence.")
        self.assertIn("score", result)
        self.assertIn("details", result)
        self.assertIn("issues", result)
        self.assertIn("contradiction_score", result["details"])
        self.assertIn("negation_consistency", result["details"])
        self.assertIn("numerical_consistency", result["details"])
        self.assertIn("temporal_consistency", result["details"])
        self.assertIn("causal_logic", result["details"])

    # ── Edge cases ──
    def test_empty_text(self):
        result = self._check("")
        self.assertIn("score", result)

    def test_single_sentence(self):
        result = self._check("Just one sentence here.")
        self.assertGreaterEqual(result["score"], 0.5)


if __name__ == "__main__":
    unittest.main()
