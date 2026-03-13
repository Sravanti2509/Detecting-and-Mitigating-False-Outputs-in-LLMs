"""
Feature Extractor Module (FR5)
Extracts linguistic and semantic features from LLM responses.
"""

import re
import math
from collections import Counter


class FeatureExtractor:
    """Extracts features for hallucination detection."""

    HEDGE_WORDS = {
        "maybe", "perhaps", "possibly", "might", "could", "seems",
        "appears", "likely", "unlikely", "probably", "arguably",
        "supposedly", "allegedly", "reportedly", "generally",
        "typically", "usually", "often", "sometimes", "rarely",
        "approximately", "roughly", "about", "around", "nearly",
    }

    CERTAINTY_WORDS = {
        "definitely", "certainly", "absolutely", "undoubtedly",
        "clearly", "obviously", "always", "never", "must",
        "exactly", "precisely", "proven", "confirmed", "established",
        "guaranteed", "without doubt", "unquestionably", "invariably",
    }

    VAGUE_WORDS = {
        "thing", "stuff", "something", "somehow", "somewhat",
        "various", "several", "many", "some", "certain",
        "kind of", "sort of", "type of", "a lot", "a bit",
    }

    def extract(self, preprocessed_data):
        """Extract all features from preprocessed text."""
        text = preprocessed_data["normalized"]
        sentences = preprocessed_data["sentences"]
        words = text.lower().split()

        features = {
            "word_count": len(words),
            "sentence_count": len(sentences),
            "avg_sentence_length": len(words) / max(len(sentences), 1),
            "vocabulary_richness": len(set(words)) / max(len(words), 1),
            "hedge_word_count": self._count_matches(words, self.HEDGE_WORDS),
            "certainty_word_count": self._count_matches(words, self.CERTAINTY_WORDS),
            "vague_word_count": self._count_matches(words, self.VAGUE_WORDS),
            "hedge_ratio": self._count_matches(words, self.HEDGE_WORDS) / max(len(words), 1),
            "certainty_ratio": self._count_matches(words, self.CERTAINTY_WORDS) / max(len(words), 1),
            "numeric_claims": self._count_numeric_claims(text),
            "named_entities": self._extract_named_entities(text),
            "factual_claim_count": self._count_factual_claims(sentences),
            "question_count": sum(1 for s in sentences if s.strip().endswith("?")),
            "negation_count": self._count_negations(words),
            "superlative_count": self._count_superlatives(words),
            "sentence_lengths": [len(s.split()) for s in sentences],
            "word_frequencies": dict(Counter(words).most_common(20)),
            "entropy": self._calculate_entropy(words),
        }

        return features

    def _count_matches(self, words, word_set):
        text = " ".join(words)
        count = 0
        for w in word_set:
            if " " in w:
                count += text.count(w)
            else:
                count += words.count(w)
        return count

    def _count_numeric_claims(self, text):
        patterns = [
            r"\b\d+(?:\.\d+)?%",
            r"\b\d{4}\b",
            r"\$\d+",
            r"\b\d+(?:,\d{3})+\b",
            r"\b\d+(?:\.\d+)?\s*(?:million|billion|trillion|thousand)\b",
        ]
        count = 0
        for p in patterns:
            count += len(re.findall(p, text, re.IGNORECASE))
        return count

    def _extract_named_entities(self, text):
        """Simple named entity extraction using capitalization patterns."""
        entities = []
        pattern = r"\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\b"
        matches = re.findall(pattern, text)
        for m in matches:
            if len(m) > 1 and m.lower() not in {"the", "this", "that", "these", "those", "i"}:
                entities.append(m)
        return list(set(entities))

    def _count_factual_claims(self, sentences):
        """Count sentences that appear to make factual claims."""
        indicators = [
            r"\bis\b", r"\bwas\b", r"\bare\b", r"\bwere\b",
            r"\bhas\b", r"\bhave\b", r"\bhad\b",
            r"\b\d+", r"\baccording to\b", r"\bresearch\b",
            r"\bstudy\b", r"\bfound\b", r"\bshows?\b",
        ]
        count = 0
        for s in sentences:
            for pattern in indicators:
                if re.search(pattern, s, re.IGNORECASE):
                    count += 1
                    break
        return count

    def _count_negations(self, words):
        negations = {"not", "no", "never", "neither", "nor", "nobody",
                     "nothing", "nowhere", "cannot", "can't", "don't",
                     "doesn't", "didn't", "won't", "wouldn't", "shouldn't"}
        return sum(1 for w in words if w in negations)

    def _count_superlatives(self, words):
        superlatives = {"best", "worst", "most", "least", "greatest",
                        "largest", "smallest", "highest", "lowest",
                        "fastest", "slowest", "strongest", "biggest"}
        return sum(1 for w in words if w in superlatives)

    def _calculate_entropy(self, words):
        """Calculate Shannon entropy of word distribution."""
        if not words:
            return 0
        freq = Counter(words)
        total = len(words)
        entropy = 0
        for count in freq.values():
            p = count / total
            if p > 0:
                entropy -= p * math.log2(p)
        return round(entropy, 4)
