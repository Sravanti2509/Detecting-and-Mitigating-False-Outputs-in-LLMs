"""
Text Preprocessor Module (FR4)
Cleans, normalizes, and structures LLM responses before analysis.
"""

import re
import unicodedata


class TextPreprocessor:
    """Preprocesses text for hallucination analysis."""

    def preprocess(self, text):
        """Full preprocessing pipeline."""
        cleaned = self.clean_text(text)
        normalized = self.normalize_text(cleaned)
        sentences = self.split_sentences(normalized)
        return {
            "original": text,
            "cleaned": cleaned,
            "normalized": normalized,
            "sentences": sentences,
            "word_count": len(normalized.split()),
            "sentence_count": len(sentences),
        }

    def clean_text(self, text):
        """Remove noise characters, extra whitespace, control chars."""
        text = unicodedata.normalize("NFKD", text)
        text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]", "", text)
        text = re.sub(r"\s+", " ", text)
        text = text.strip()
        return text

    def normalize_text(self, text):
        """Normalize quotes, dashes, and unicode characters."""
        replacements = {
            "\u2018": "'", "\u2019": "'",
            "\u201c": '"', "\u201d": '"',
            "\u2013": "-", "\u2014": "-",
            "\u2026": "...",
        }
        for old, new in replacements.items():
            text = text.replace(old, new)
        return text

    def split_sentences(self, text):
        """Split text into sentences using regex-based approach."""
        # Simple sentence splitting on period/question/exclamation followed by space + uppercase
        pattern = r"(?<=[.!?])\s+(?=[A-Z\"'])"
        sentences = re.split(pattern, text)
        sentences = [s.strip() for s in sentences if s.strip()]
        return sentences
