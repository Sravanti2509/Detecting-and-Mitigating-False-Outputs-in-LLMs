"""Unit tests for the FeatureExtractor module (FR5)."""
import unittest
from analyzer.preprocessor import TextPreprocessor
from analyzer.feature_extractor import FeatureExtractor


class TestFeatureExtractor(unittest.TestCase):
    def setUp(self):
        self.preprocessor = TextPreprocessor()
        self.extractor = FeatureExtractor()

    def _extract(self, text):
        preprocessed = self.preprocessor.preprocess(text)
        return self.extractor.extract(preprocessed)

    # ── Basic features ──
    def test_word_and_sentence_count(self):
        features = self._extract("Hello World. This is a test.")
        self.assertEqual(features["word_count"], 6)
        self.assertEqual(features["sentence_count"], 2)

    def test_avg_sentence_length(self):
        features = self._extract("One two. Three four five six.")
        self.assertAlmostEqual(features["avg_sentence_length"], 3.0)

    def test_vocabulary_richness(self):
        features = self._extract("the the the the")
        self.assertAlmostEqual(features["vocabulary_richness"], 0.25)

    def test_vocabulary_richness_unique(self):
        features = self._extract("apple banana cherry date")
        self.assertAlmostEqual(features["vocabulary_richness"], 1.0)

    # ── Hedge & certainty words ──
    def test_hedge_word_detection(self):
        features = self._extract("Maybe this is probably true, perhaps not.")
        self.assertGreater(features["hedge_word_count"], 0)
        self.assertGreater(features["hedge_ratio"], 0)

    def test_no_hedge_words(self):
        features = self._extract("The cat sat on the mat.")
        self.assertEqual(features["hedge_word_count"], 0)

    def test_certainty_word_detection(self):
        features = self._extract("This is definitely and absolutely true.")
        self.assertGreater(features["certainty_word_count"], 0)

    # ── Vague words ──
    def test_vague_word_detection(self):
        features = self._extract("Something happened with various things somehow.")
        self.assertGreater(features["vague_word_count"], 0)

    # ── Numeric claims ──
    def test_numeric_claims_detection(self):
        features = self._extract("In 2023, about 50% of users spent $100 million.")
        self.assertGreater(features["numeric_claims"], 0)

    def test_no_numeric_claims(self):
        features = self._extract("The sun is bright and warm.")
        self.assertEqual(features["numeric_claims"], 0)

    # ── Named entities ──
    def test_named_entity_extraction(self):
        features = self._extract("Albert Einstein developed the theory of relativity in Berlin.")
        entities = features["named_entities"]
        self.assertTrue(any("Albert" in e or "Einstein" in e for e in entities))

    # ── Negation & superlatives ──
    def test_negation_count(self):
        features = self._extract("I do not like it. Never say never. Nothing works.")
        self.assertGreater(features["negation_count"], 0)

    def test_superlative_count(self):
        features = self._extract("This is the best and largest system in the world.")
        self.assertGreater(features["superlative_count"], 0)

    # ── Questions ──
    def test_question_count(self):
        features = self._extract("What is Python? Is it popular? Yes, it is.")
        self.assertEqual(features["question_count"], 2)

    # ── Entropy ──
    def test_entropy_positive(self):
        features = self._extract("The quick brown fox jumps over the lazy dog near the river.")
        self.assertGreater(features["entropy"], 0)

    def test_entropy_zero_single_word(self):
        features = self._extract("test")
        self.assertEqual(features["entropy"], 0)

    # ── Edge cases ──
    def test_empty_text(self):
        features = self._extract("")
        self.assertEqual(features["word_count"], 0)

    def test_very_long_text(self):
        text = "This is a sentence. " * 200
        features = self._extract(text)
        self.assertGreater(features["sentence_count"], 100)


if __name__ == "__main__":
    unittest.main()
