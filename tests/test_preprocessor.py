"""Unit tests for the TextPreprocessor module (FR4)."""
import unittest
from analyzer.preprocessor import TextPreprocessor


class TestTextPreprocessor(unittest.TestCase):
    def setUp(self):
        self.preprocessor = TextPreprocessor()

    # ── clean_text ──
    def test_clean_removes_control_characters(self):
        text = "Hello\x00World\x0bTest"
        result = self.preprocessor.clean_text(text)
        self.assertNotIn("\x00", result)
        self.assertNotIn("\x0b", result)

    def test_clean_normalizes_whitespace(self):
        text = "Hello    World\n\nTest"
        result = self.preprocessor.clean_text(text)
        self.assertEqual(result, "Hello World Test")

    def test_clean_strips_leading_trailing(self):
        result = self.preprocessor.clean_text("   Hello World   ")
        self.assertEqual(result, "Hello World")

    # ── normalize_text ──
    def test_normalize_smart_quotes(self):
        text = "\u201cHello\u201d \u2018World\u2019"
        result = self.preprocessor.normalize_text(text)
        self.assertIn('"', result)
        self.assertIn("'", result)

    def test_normalize_dashes(self):
        text = "one\u2013two\u2014three"
        result = self.preprocessor.normalize_text(text)
        self.assertEqual(result, "one-two-three")

    def test_normalize_ellipsis(self):
        text = "Wait\u2026"
        result = self.preprocessor.normalize_text(text)
        self.assertIn("...", result)

    # ── split_sentences ──
    def test_split_basic_sentences(self):
        text = "Hello World. This is a test. Another one here."
        sentences = self.preprocessor.split_sentences(text)
        self.assertEqual(len(sentences), 3)

    def test_split_question_and_exclamation(self):
        text = "Is this a test? Yes it is! Great."
        sentences = self.preprocessor.split_sentences(text)
        self.assertEqual(len(sentences), 3)

    def test_split_single_sentence(self):
        sentences = self.preprocessor.split_sentences("Just one sentence.")
        self.assertEqual(len(sentences), 1)

    def test_split_empty_string(self):
        sentences = self.preprocessor.split_sentences("")
        self.assertEqual(len(sentences), 0)

    # ── preprocess (full pipeline) ──
    def test_preprocess_returns_all_keys(self):
        result = self.preprocessor.preprocess("Hello World. Test sentence.")
        self.assertIn("original", result)
        self.assertIn("cleaned", result)
        self.assertIn("normalized", result)
        self.assertIn("sentences", result)
        self.assertIn("word_count", result)
        self.assertIn("sentence_count", result)

    def test_preprocess_word_count(self):
        result = self.preprocessor.preprocess("One two three four five.")
        self.assertEqual(result["word_count"], 5)

    def test_preprocess_preserves_original(self):
        original = "  Hello  World  "
        result = self.preprocessor.preprocess(original)
        self.assertEqual(result["original"], original)

    def test_preprocess_empty_input(self):
        result = self.preprocessor.preprocess("")
        self.assertEqual(result["word_count"], 0)
        self.assertEqual(result["sentence_count"], 0)


if __name__ == "__main__":
    unittest.main()
