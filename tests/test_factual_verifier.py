"""Unit tests for the FactualVerifier module (FR8)."""
import unittest
from analyzer.factual_verifier import FactualVerifier


class TestFactualVerifier(unittest.TestCase):
    def setUp(self):
        self.verifier = FactualVerifier()

    def _verify(self, text, prompt="Test prompt"):
        features = {"named_entities": [], "word_count": len(text.split())}
        return self.verifier.verify(text, features, prompt)

    # ── Claim identification ──
    def test_detects_percentage_claims(self):
        result = self._verify("About 50% of developers use Python.")
        self.assertGreater(result["claims_found"], 0)

    def test_detects_year_claims(self):
        result = self._verify("Python was created in 1991.")
        self.assertGreater(result["claims_found"], 0)

    def test_detects_monetary_claims(self):
        result = self._verify("The project cost $5 million.")
        self.assertGreater(result["claims_found"], 0)

    def test_detects_attribution_claims(self):
        result = self._verify("According to research shows that Python is popular.")
        self.assertGreater(result["claims_found"], 0)

    # ── Suspicious claims ──
    def test_future_year_flagged(self):
        result = self._verify("Python 4.0 was released in 2028.")
        self.assertGreater(result["suspicious_claims"], 0)

    def test_invalid_percentage_flagged(self):
        result = self._verify("About 150% of developers prefer Python.")
        self.assertGreater(result["suspicious_claims"], 0)

    def test_absolute_claims_flagged(self):
        result = self._verify("Python has always been the most popular language.")
        self.assertGreater(result["suspicious_claims"], 0)

    # ── Unverifiable claims ──
    def test_vague_attribution_flagged(self):
        result = self._verify("Research shows that Python is growing rapidly.")
        self.assertGreater(result["unverifiable_claims"], 0)

    def test_superlative_claim_unverifiable(self):
        result = self._verify("Python is the largest programming community.")
        self.assertGreater(result["claims_found"], 0)

    # ── Valid claims ──
    def test_normal_year_not_flagged(self):
        result = self._verify("Python was created in 1991.")
        self.assertEqual(result["suspicious_claims"], 0)

    def test_normal_percentage_not_flagged(self):
        result = self._verify("About 30% of developers prefer Python.")
        self.assertEqual(result["suspicious_claims"], 0)

    # ── Score calculation ──
    def test_score_in_valid_range(self):
        result = self._verify("This is a normal text without many claims.")
        self.assertTrue(0 <= result["score"] <= 1)

    def test_suspicious_claims_lower_score(self):
        clean = self._verify("Python was created in 1991 by Guido van Rossum.")
        suspicious = self._verify("Python 5.0 was released in 2030 and 200% of developers use it. Has always been number one.")
        self.assertGreater(clean["score"], suspicious["score"])

    # ── Return structure ──
    def test_result_structure(self):
        result = self._verify("A test sentence with 2023 data.")
        self.assertIn("claims_found", result)
        self.assertIn("verifiable_claims", result)
        self.assertIn("suspicious_claims", result)
        self.assertIn("unverifiable_claims", result)
        self.assertIn("score", result)
        self.assertIn("issues", result)
        self.assertIn("claim_details", result)

    # ── Known facts ──
    def test_known_facts_database_exists(self):
        self.assertGreater(len(self.verifier.KNOWN_FACTS), 5)

    # ── Edge cases ──
    def test_empty_text(self):
        result = self._verify("")
        self.assertEqual(result["claims_found"], 0)
        self.assertEqual(result["score"], 1.0)

    def test_no_claims_text(self):
        result = self._verify("The sun was shining brightly overhead.")
        self.assertEqual(result["suspicious_claims"], 0)


if __name__ == "__main__":
    unittest.main()
