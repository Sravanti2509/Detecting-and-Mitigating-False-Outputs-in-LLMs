"""Unit tests for the ReportGenerator module (FR16)."""
import unittest
from analyzer.report_generator import ReportGenerator


class TestReportGenerator(unittest.TestCase):
    def setUp(self):
        self.generator = ReportGenerator()

    def _make_report(self):
        prompt = "What is Python?"
        response = "Python is a programming language."
        preprocessed = {"original": response, "cleaned": response, "normalized": response,
                        "sentences": [response], "word_count": 5, "sentence_count": 1}
        features = {
            "word_count": 5, "sentence_count": 1, "avg_sentence_length": 5,
            "vocabulary_richness": 1.0, "hedge_word_count": 0, "certainty_word_count": 0,
            "vague_word_count": 0, "hedge_ratio": 0, "certainty_ratio": 0,
            "numeric_claims": 0, "named_entities": ["Python"], "factual_claim_count": 1,
            "question_count": 0, "negation_count": 0, "superlative_count": 0,
            "sentence_lengths": [5], "word_frequencies": {}, "entropy": 2.3,
        }
        context_result = {"score": 0.8, "details": {"topic_relevance": 0.9}, "issues": []}
        factual_result = {"score": 0.9, "claims_found": 1, "verified_claims": 1,
                          "suspicious_claims": 0, "unverifiable_claims": 0,
                          "issues": [], "claim_details": [], "knowledge_sources_used": ["Wikipedia"]}
        logical_result = {"score": 0.95, "details": {"contradiction_score": 1.0}, "issues": []}
        repetition_result = {"score": 1.0, "details": {"ngram_repetition": 1.0},
                             "repeated_elements": {}, "issues": []}
        confidence_result = {"score": 0.7, "details": {"language_confidence": 0.8}}
        hallucination_result = {
            "hallucination_score": 0.15, "reliability_score": 0.85,
            "severity": "LOW", "summary": "Response appears reliable.",
            "component_scores": {}, "weights": {}, "all_issues": [], "issue_count": 0,
        }
        return self.generator.generate(
            prompt, response, preprocessed, features,
            context_result, factual_result, logical_result,
            repetition_result, confidence_result, hallucination_result
        )

    # ── Report structure ──
    def test_report_has_all_sections(self):
        report = self._make_report()
        self.assertIn("metadata", report)
        self.assertIn("prompt", report)
        self.assertIn("response", report)
        self.assertIn("scores", report)
        self.assertIn("summary", report)
        self.assertIn("analysis_details", report)
        self.assertIn("all_issues", report)
        self.assertIn("issue_count", report)
        self.assertIn("features", report)
        self.assertIn("recommendations", report)

    def test_scores_section(self):
        report = self._make_report()
        scores = report["scores"]
        self.assertIn("reliability_score", scores)
        self.assertIn("hallucination_score", scores)
        self.assertIn("confidence_score", scores)
        self.assertIn("severity", scores)

    def test_analysis_details_section(self):
        report = self._make_report()
        details = report["analysis_details"]
        self.assertIn("context_consistency", details)
        self.assertIn("factual_verification", details)
        self.assertIn("logical_consistency", details)
        self.assertIn("repetition_analysis", details)
        self.assertIn("confidence_analysis", details)

    def test_factual_details_include_wiki_sources(self):
        report = self._make_report()
        factual = report["analysis_details"]["factual_verification"]
        self.assertIn("knowledge_sources_used", factual)
        self.assertIn("Wikipedia", factual["knowledge_sources_used"])

    def test_metadata_section(self):
        report = self._make_report()
        meta = report["metadata"]
        self.assertIn("timestamp", meta)
        self.assertIn("prompt_length", meta)
        self.assertIn("response_length", meta)
        self.assertIn("word_count", meta)

    # ── Recommendations ──
    def test_recommendations_always_present(self):
        report = self._make_report()
        self.assertIsInstance(report["recommendations"], list)
        self.assertGreater(len(report["recommendations"]), 0)

    def test_recommendation_structure(self):
        report = self._make_report()
        for rec in report["recommendations"]:
            self.assertIn("priority", rec)
            self.assertIn("message", rec)
            self.assertIn(rec["priority"], ("LOW", "MEDIUM", "HIGH"))


if __name__ == "__main__":
    unittest.main()
