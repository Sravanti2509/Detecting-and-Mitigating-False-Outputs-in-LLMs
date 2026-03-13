"""Integration tests for the complete HallucinationDetectionPipeline (FR6)."""
import unittest
from analyzer import HallucinationDetectionPipeline


class TestPipelineIntegration(unittest.TestCase):
    def setUp(self):
        self.pipeline = HallucinationDetectionPipeline()

    # ── End-to-end analysis ──
    def test_full_pipeline_returns_report(self):
        report = self.pipeline.analyze(
            "What is Python?",
            "Python is a high-level programming language created by Guido van Rossum in 1991."
        )
        self.assertIn("scores", report)
        self.assertIn("analysis_details", report)
        self.assertIn("recommendations", report)

    def test_hallucinated_response_flags_issues(self):
        hallucinated_report = self.pipeline.analyze(
            "What is Python?",
            "Python was created in 2030 by a team of robots. According to research, "
            "150% of all developers use Python. Python has always been the most popular "
            "language since the beginning of time. Python runs on quantum DNA computers. "
            "Studies show Python is the largest and the smallest language simultaneously."
        )
        scores = hallucinated_report["scores"]
        # Should return valid scores in [0, 1]
        self.assertGreaterEqual(scores["reliability_score"], 0)
        self.assertLessEqual(scores["reliability_score"], 1)
        # Logical consistency should be penalized for contradictions
        details = hallucinated_report["analysis_details"]
        self.assertLess(details["logical_consistency"]["score"], 1.0)

    def test_empty_but_valid_response(self):
        report = self.pipeline.analyze("What is Python?", "I am not sure.")
        self.assertIn("scores", report)

    def test_long_response(self):
        response = "Python is a versatile language. " * 100
        report = self.pipeline.analyze("What is Python?", response)
        self.assertIn("scores", report)

    # ── All components run ──
    def test_all_analysis_components_present(self):
        report = self.pipeline.analyze(
            "What is AI?",
            "Artificial Intelligence is the simulation of human intelligence by machines."
        )
        details = report["analysis_details"]
        self.assertIn("context_consistency", details)
        self.assertIn("factual_verification", details)
        self.assertIn("logical_consistency", details)
        self.assertIn("repetition_analysis", details)
        self.assertIn("confidence_analysis", details)

    def test_all_scores_in_valid_range(self):
        report = self.pipeline.analyze(
            "Explain machine learning",
            "Machine learning is a subset of AI that enables systems to learn from data."
        )
        scores = report["scores"]
        self.assertTrue(0 <= scores["reliability_score"] <= 1)
        self.assertTrue(0 <= scores["hallucination_score"] <= 1)
        self.assertTrue(0 <= scores["confidence_score"] <= 1)

    # ── Off-topic detection ──
    def test_off_topic_response(self):
        report = self.pipeline.analyze(
            "What is quantum computing?",
            "The weather is nice today. I enjoy pizza and ice cream."
        )
        self.assertLess(report["scores"]["reliability_score"], 0.75)


if __name__ == "__main__":
    unittest.main()
