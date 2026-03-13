"""
Confidence Scorer Module (FR11)
Calculates a confidence score indicating the reliability of the LLM response.
"""

import re


class ConfidenceScorer:
    """Calculates confidence scores based on linguistic analysis."""

    def score(self, response_text, features):
        """Calculate confidence score for the response."""
        language_confidence = self._assess_language_confidence(response_text, features)
        specificity_score = self._assess_specificity(response_text, features)
        consistency_score = self._assess_internal_consistency(features)
        completeness_score = self._assess_completeness(response_text, features)

        weights = {
            "language_confidence": 0.3,
            "specificity": 0.25,
            "consistency": 0.25,
            "completeness": 0.2,
        }

        overall = (
            language_confidence * weights["language_confidence"] +
            specificity_score * weights["specificity"] +
            consistency_score * weights["consistency"] +
            completeness_score * weights["completeness"]
        )

        return {
            "score": round(overall, 4),
            "details": {
                "language_confidence": round(language_confidence, 4),
                "specificity": round(specificity_score, 4),
                "consistency": round(consistency_score, 4),
                "completeness": round(completeness_score, 4),
            },
        }

    def _assess_language_confidence(self, text, features):
        """Assess confidence based on language certainty markers."""
        hedge_ratio = features.get("hedge_ratio", 0)
        certainty_ratio = features.get("certainty_ratio", 0)

        if certainty_ratio > 0.05:
            score = 0.5
        elif hedge_ratio > 0.08:
            score = 0.4
        elif hedge_ratio > 0.03:
            score = 0.7
        else:
            score = 0.8

        weak_phrases = [
            r"\bi think\b", r"\bi believe\b", r"\bit seems?\b",
            r"\bprobably\b", r"\bperhaps\b", r"\bmight be\b",
            r"\bcould be\b", r"\bnot sure\b", r"\bnot certain\b",
        ]
        weak_count = 0
        for pattern in weak_phrases:
            weak_count += len(re.findall(pattern, text, re.IGNORECASE))

        score -= weak_count * 0.05
        return max(0, min(1, score))

    def _assess_specificity(self, text, features):
        """Assess how specific and detailed the response is."""
        score = 0.5
        numeric_claims = features.get("numeric_claims", 0)
        named_entities = len(features.get("named_entities", []))
        word_count = features.get("word_count", 0)

        if word_count > 50:
            score += 0.1
        if word_count > 150:
            score += 0.1

        if numeric_claims > 0:
            score += min(numeric_claims * 0.05, 0.15)

        if named_entities > 0:
            score += min(named_entities * 0.03, 0.15)

        vague_count = features.get("vague_word_count", 0)
        score -= vague_count * 0.03

        return max(0, min(1, score))

    def _assess_internal_consistency(self, features):
        """Assess internal consistency from feature patterns."""
        score = 0.7
        entropy = features.get("entropy", 0)
        vocab_richness = features.get("vocabulary_richness", 0)

        if vocab_richness > 0.3:
            score += 0.1
        if vocab_richness < 0.15:
            score -= 0.15

        if 3.0 < entropy < 8.0:
            score += 0.1

        return max(0, min(1, score))

    def _assess_completeness(self, text, features):
        """Assess response completeness."""
        score = 0.5
        sentence_count = features.get("sentence_count", 0)
        word_count = features.get("word_count", 0)

        if sentence_count >= 3:
            score += 0.15
        if sentence_count >= 5:
            score += 0.1
        if word_count >= 50:
            score += 0.1
        if word_count >= 100:
            score += 0.1

        if text.strip().endswith((".", "!", "?", "\"")):
            score += 0.05
        else:
            score -= 0.1

        return max(0, min(1, score))
