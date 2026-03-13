"""
Repetition Detector Module (FR10)
Identifies unnecessary repetition or redundant statements in LLM responses.
"""

import re
import math
from collections import Counter


class RepetitionDetector:
    """Detects repetition and redundancy in text."""

    def detect(self, response_text, preprocessed_data):
        """Detect repetition patterns in the response."""
        sentences = preprocessed_data["sentences"]
        words = response_text.lower().split()

        ngram_repetition = self._detect_ngram_repetition(words)
        sentence_similarity = self._detect_sentence_repetition(sentences)
        phrase_repetition = self._detect_phrase_repetition(response_text)
        structural_repetition = self._detect_structural_repetition(sentences)

        issues = []
        issues.extend(ngram_repetition["issues"])
        issues.extend(sentence_similarity["issues"])
        issues.extend(phrase_repetition["issues"])
        issues.extend(structural_repetition["issues"])

        scores = [
            ngram_repetition["score"],
            sentence_similarity["score"],
            phrase_repetition["score"],
            structural_repetition["score"],
        ]
        overall_score = sum(scores) / len(scores)

        return {
            "score": round(overall_score, 4),
            "details": {
                "ngram_repetition": round(ngram_repetition["score"], 4),
                "sentence_repetition": round(sentence_similarity["score"], 4),
                "phrase_repetition": round(phrase_repetition["score"], 4),
                "structural_repetition": round(structural_repetition["score"], 4),
            },
            "repeated_elements": {
                "phrases": phrase_repetition.get("repeated_phrases", []),
                "similar_sentences": sentence_similarity.get("similar_pairs", []),
            },
            "issues": issues,
        }

    def _detect_ngram_repetition(self, words, n_range=(3, 6)):
        """Detect repeated n-grams."""
        issues = []
        score = 1.0
        total_excessive = 0

        for n in range(n_range[0], n_range[1] + 1):
            ngrams = [tuple(words[i:i+n]) for i in range(len(words) - n + 1)]
            freq = Counter(ngrams)

            for ngram, count in freq.items():
                if count > 2:
                    phrase = " ".join(ngram)
                    issues.append(f"Phrase repeated {count} times: \"{phrase}\"")
                    total_excessive += count - 2

        if total_excessive > 0:
            score = max(0, 1.0 - (total_excessive * 0.1))

        return {"score": score, "issues": issues}

    def _detect_sentence_repetition(self, sentences):
        """Detect similar or duplicate sentences."""
        issues = []
        similar_pairs = []
        score = 1.0

        for i in range(len(sentences)):
            for j in range(i + 1, len(sentences)):
                sim = self._cosine_similarity(sentences[i], sentences[j])
                if sim > 0.85:
                    issues.append(f"Near-duplicate sentences found (similarity: {sim:.0%})")
                    similar_pairs.append({
                        "sentence_1": sentences[i][:80],
                        "sentence_2": sentences[j][:80],
                        "similarity": round(sim, 4),
                    })
                    score -= 0.15
                elif sim > 0.7:
                    similar_pairs.append({
                        "sentence_1": sentences[i][:80],
                        "sentence_2": sentences[j][:80],
                        "similarity": round(sim, 4),
                    })
                    score -= 0.05

        return {"score": max(0, score), "issues": issues, "similar_pairs": similar_pairs}

    def _detect_phrase_repetition(self, text):
        """Detect repeated multi-word phrases."""
        issues = []
        repeated_phrases = []
        score = 1.0
        text_lower = text.lower()

        words = text_lower.split()
        for length in range(3, 8):
            phrases = [" ".join(words[i:i+length]) for i in range(len(words) - length + 1)]
            freq = Counter(phrases)
            for phrase, count in freq.items():
                if count >= 3:
                    repeated_phrases.append({"phrase": phrase, "count": count})
                    issues.append(f"Phrase \"{phrase}\" repeated {count} times")
                    score -= 0.1

        return {"score": max(0, score), "issues": issues, "repeated_phrases": repeated_phrases}

    def _detect_structural_repetition(self, sentences):
        """Detect repeated sentence structures."""
        issues = []
        score = 1.0

        patterns = []
        for s in sentences:
            words = s.lower().split()
            if len(words) >= 3:
                pattern = " ".join(words[:3])
                patterns.append(pattern)

        freq = Counter(patterns)
        for pattern, count in freq.items():
            if count > 2:
                issues.append(f"Repetitive sentence structure starting with \"{pattern}\" ({count} times)")
                score -= 0.1

        return {"score": max(0, score), "issues": issues}

    def _cosine_similarity(self, text1, text2):
        """Compute cosine similarity between two texts."""
        words1 = text1.lower().split()
        words2 = text2.lower().split()
        all_words = list(set(words1 + words2))

        if not all_words:
            return 0.0

        vec1 = [words1.count(w) for w in all_words]
        vec2 = [words2.count(w) for w in all_words]

        dot = sum(a * b for a, b in zip(vec1, vec2))
        mag1 = math.sqrt(sum(a * a for a in vec1))
        mag2 = math.sqrt(sum(b * b for b in vec2))

        if mag1 == 0 or mag2 == 0:
            return 0.0

        return dot / (mag1 * mag2)
