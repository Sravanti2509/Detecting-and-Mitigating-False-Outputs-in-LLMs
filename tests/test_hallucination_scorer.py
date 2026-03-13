"""Unit tests for the HallucinationScorer module (FR13)."""
import unittest
from analyzer.hallucination_scorer import HallucinationScorer


class TestHallucinationScorer(unittest.TestCase):
    def setUp(self):
        self.scorer = HallucinationScorer()

    def _make_result(self, score, issues=None):
        return {"score": score, "issues": issues or []}

    # ── Basic scoring ──
    def test_high_reliability_low_hallucination(self):
        result = self.scorer.score(
            self._make_result(0.9),  # context
            self._make_result(0.9),  # factual
            self._make_result(0.9),  # logical
            self._make_result(0.9),  # repetition
            self._make_result(0.9),  # confidence
        )
        self.assertLess(result["hallucination_score"], 0.2)
        self.assertGreater(result["reliability_score"], 0.8)
        self.assertEqual(result["severity"], "LOW")

    def test_low_reliability_high_hallucination(self):
        result = self.scorer.score(
            self._make_result(0.2),
            self._make_result(0.1),
            self._make_result(0.2),
            self._make_result(0.3),
            self._make_result(0.2),
        )
        self.assertGreater(result["hallucination_score"], 0.7)
        self.assertLess(result["reliability_score"], 0.3)
        self.assertIn(result["severity"], ("HIGH", "CRITICAL"))

    def test_moderate_scores(self):
        result = self.scorer.score(
            self._make_result(0.6),
            self._make_result(0.5),
            self._make_result(0.6),
            self._make_result(0.7),
            self._make_result(0.6),
        )
        self.assertIn(result["severity"], ("MODERATE", "ELEVATED"))

    # ── Weights ──
    def test_weights_sum_to_one(self):
        total = sum(self.scorer.WEIGHTS.values())
        self.assertAlmostEqual(total, 1.0)

    def test_factual_weight_is_highest(self):
        self.assertEqual(
            max(self.scorer.WEIGHTS, key=self.scorer.WEIGHTS.get),
            "factual_verification"
        )

    # ── Issue aggregation ──
    def test_issues_aggregated(self):
        result = self.scorer.score(
            self._make_result(0.8, ["context issue"]),
            self._make_result(0.7, ["factual issue 1", "factual issue 2"]),
            self._make_result(0.9, []),
            self._make_result(0.8, ["repetition issue"]),
            self._make_result(0.7),
        )
        self.assertEqual(result["issue_count"], 4)
        self.assertEqual(len(result["all_issues"]), 4)

    # ── Score range ──
    def test_scores_in_valid_range(self):
        result = self.scorer.score(
            self._make_result(0.5),
            self._make_result(0.5),
            self._make_result(0.5),
            self._make_result(0.5),
            self._make_result(0.5),
        )
        self.assertTrue(0 <= result["hallucination_score"] <= 1)
        self.assertTrue(0 <= result["reliability_score"] <= 1)

    # ── Return structure ──
    def test_result_structure(self):
        result = self.scorer.score(
            self._make_result(0.8),
            self._make_result(0.8),
            self._make_result(0.8),
            self._make_result(0.8),
            self._make_result(0.8),
        )
        self.assertIn("hallucination_score", result)
        self.assertIn("reliability_score", result)
        self.assertIn("severity", result)
        self.assertIn("summary", result)
        self.assertIn("component_scores", result)
        self.assertIn("weights", result)
        self.assertIn("all_issues", result)
        self.assertIn("issue_count", result)

    # ── Severity levels ──
    def test_all_severity_levels(self):
        test_cases = [
            (0.95, "LOW"),
            (0.7, "MODERATE"),
            (0.5, "ELEVATED"),
            (0.3, "HIGH"),
            (0.1, "CRITICAL"),
        ]
        for score, expected_severity in test_cases:
            result = self.scorer.score(
                self._make_result(score),
                self._make_result(score),
                self._make_result(score),
                self._make_result(score),
                self._make_result(score),
            )
            self.assertEqual(result["severity"], expected_severity,
                             f"Score {score} expected {expected_severity}, got {result['severity']}")


if __name__ == "__main__":
    unittest.main()
