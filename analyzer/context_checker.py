"""
Context Consistency Checker Module (FR7)
Analyzes whether the LLM response is consistent with the user prompt context.
"""

import re
import math
from collections import Counter


class ContextChecker:
    """Checks context consistency between prompt and response."""

    def check(self, prompt, response_text, features):
        """Analyze context consistency."""
        prompt_lower = prompt.lower()
        response_lower = response_text.lower()

        topic_relevance = self._check_topic_relevance(prompt_lower, response_lower)
        keyword_coverage = self._check_keyword_coverage(prompt_lower, response_lower)
        semantic_similarity = self._compute_similarity(prompt_lower, response_lower)
        scope_adherence = self._check_scope_adherence(prompt_lower, response_lower)
        entity_alignment = self._check_entity_alignment(prompt, response_text)

        scores = [topic_relevance, keyword_coverage, semantic_similarity, scope_adherence, entity_alignment]
        overall_score = sum(scores) / len(scores)

        issues = []
        if topic_relevance < 0.4:
            issues.append("Response may not address the topic of the prompt")
        if keyword_coverage < 0.3:
            issues.append("Response has low keyword overlap with the prompt")
        if semantic_similarity < 0.2:
            issues.append("Response content diverges significantly from prompt context")
        if scope_adherence < 0.4:
            issues.append("Response may go beyond the scope of the prompt")
        if entity_alignment < 0.3:
            issues.append("Key entities from the prompt are not addressed in the response")

        return {
            "score": round(overall_score, 4),
            "details": {
                "topic_relevance": round(topic_relevance, 4),
                "keyword_coverage": round(keyword_coverage, 4),
                "semantic_similarity": round(semantic_similarity, 4),
                "scope_adherence": round(scope_adherence, 4),
                "entity_alignment": round(entity_alignment, 4),
            },
            "issues": issues,
        }

    def _check_topic_relevance(self, prompt, response):
        """Check if response topic aligns with prompt topic."""
        prompt_words = set(self._get_content_words(prompt))
        response_words = set(self._get_content_words(response))

        if not prompt_words:
            return 0.5

        overlap = prompt_words & response_words
        return len(overlap) / len(prompt_words)

    def _check_keyword_coverage(self, prompt, response):
        """Check how many prompt keywords appear in response."""
        prompt_keywords = self._extract_keywords(prompt)
        if not prompt_keywords:
            return 0.5

        found = sum(1 for kw in prompt_keywords if kw in response)
        return found / len(prompt_keywords)

    def _compute_similarity(self, text1, text2):
        """Compute TF-IDF cosine similarity between two texts."""
        words1 = text1.split()
        words2 = text2.split()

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

    def _check_scope_adherence(self, prompt, response):
        """Check if response stays within scope of prompt."""
        prompt_topics = set(self._get_content_words(prompt))
        response_topics = set(self._get_content_words(response))

        if not response_topics:
            return 0.5

        relevant = response_topics & prompt_topics
        if not response_topics:
            return 0.5

        ratio = len(relevant) / len(response_topics)
        return min(ratio * 3, 1.0)

    def _check_entity_alignment(self, prompt, response):
        """Check if entities from prompt appear in response."""
        prompt_entities = set(re.findall(r"\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\b", prompt))
        if not prompt_entities:
            return 0.7

        found = sum(1 for e in prompt_entities if e.lower() in response.lower())
        return found / len(prompt_entities)

    def _get_content_words(self, text):
        """Extract content words (nouns, verbs, adjectives) using stop word removal."""
        stop_words = {
            "the", "a", "an", "is", "are", "was", "were", "be", "been", "being",
            "have", "has", "had", "do", "does", "did", "will", "would", "shall",
            "should", "may", "might", "can", "could", "must", "to", "of", "in",
            "for", "on", "with", "at", "by", "from", "as", "into", "through",
            "during", "before", "after", "above", "below", "between", "and",
            "but", "or", "nor", "not", "so", "yet", "both", "either", "neither",
            "each", "every", "all", "any", "few", "more", "most", "other",
            "some", "such", "no", "only", "own", "same", "than", "too", "very",
            "just", "because", "if", "when", "where", "how", "what", "which",
            "who", "whom", "this", "that", "these", "those", "i", "me", "my",
            "we", "our", "you", "your", "he", "him", "his", "she", "her", "it",
            "its", "they", "them", "their", "about", "up", "out", "then",
        }
        words = re.findall(r"\b[a-z]+\b", text)
        return [w for w in words if w not in stop_words and len(w) > 2]

    def _extract_keywords(self, text):
        """Extract important keywords from text."""
        words = self._get_content_words(text)
        freq = Counter(words)
        return [w for w, _ in freq.most_common(10)]
