"""
Logical Consistency Checker Module (FR9)
Evaluates logical structure of responses to detect contradictions.
"""

import re
from collections import defaultdict


class LogicalChecker:
    """Checks logical consistency within LLM responses."""

    ANTONYM_PAIRS = [
        ("increase", "decrease"), ("rise", "fall"), ("grow", "shrink"),
        ("more", "less"), ("higher", "lower"), ("better", "worse"),
        ("faster", "slower"), ("larger", "smaller"), ("stronger", "weaker"),
        ("positive", "negative"), ("true", "false"), ("always", "never"),
        ("all", "none"), ("before", "after"), ("above", "below"),
        ("possible", "impossible"), ("agree", "disagree"),
        ("include", "exclude"), ("allow", "prevent"), ("support", "oppose"),
        ("success", "failure"), ("advantage", "disadvantage"),
    ]

    def check(self, response_text, features):
        """Check logical consistency of response."""
        sentences = self._split_sentences(response_text)

        contradiction_score = self._detect_contradictions(sentences)
        negation_consistency = self._check_negation_consistency(sentences)
        numerical_consistency = self._check_numerical_consistency(sentences)
        temporal_consistency = self._check_temporal_consistency(sentences)
        causal_analysis = self._check_causal_logic(sentences)

        issues = []
        issues.extend(contradiction_score["issues"])
        issues.extend(negation_consistency["issues"])
        issues.extend(numerical_consistency["issues"])
        issues.extend(temporal_consistency["issues"])
        issues.extend(causal_analysis["issues"])

        scores = [
            contradiction_score["score"],
            negation_consistency["score"],
            numerical_consistency["score"],
            temporal_consistency["score"],
            causal_analysis["score"],
        ]
        overall_score = sum(scores) / len(scores)

        return {
            "score": round(overall_score, 4),
            "details": {
                "contradiction_score": round(contradiction_score["score"], 4),
                "negation_consistency": round(negation_consistency["score"], 4),
                "numerical_consistency": round(numerical_consistency["score"], 4),
                "temporal_consistency": round(temporal_consistency["score"], 4),
                "causal_logic": round(causal_analysis["score"], 4),
            },
            "issues": issues,
        }

    def _split_sentences(self, text):
        sentences = re.split(r"(?<=[.!?])\s+", text)
        return [s.strip() for s in sentences if s.strip()]

    def _detect_contradictions(self, sentences):
        """Detect contradictory statements in the response."""
        issues = []
        score = 1.0

        for i in range(len(sentences)):
            for j in range(i + 1, len(sentences)):
                s1_lower = sentences[i].lower()
                s2_lower = sentences[j].lower()

                for w1, w2 in self.ANTONYM_PAIRS:
                    if w1 in s1_lower and w2 in s2_lower:
                        common_words = set(s1_lower.split()) & set(s2_lower.split())
                        stop_words = {"the", "a", "an", "is", "are", "was", "were", "in", "on", "to", "for", "of", "and", "or", "but"}
                        content_common = common_words - stop_words
                        if len(content_common) >= 2:
                            issues.append(f"Potential contradiction: uses '{w1}' and '{w2}' about similar topics")
                            score -= 0.15
                            break

                if ("not" in s1_lower or "n't" in s1_lower):
                    s1_positive = s1_lower.replace("not ", "").replace("n't ", " ")
                    overlap = self._word_overlap(s1_positive, s2_lower)
                    if overlap > 0.6:
                        issues.append(f"Possible self-contradiction detected between statements")
                        score -= 0.2

        return {"score": max(0, score), "issues": issues}

    def _check_negation_consistency(self, sentences):
        """Check for consistent use of negations."""
        issues = []
        score = 1.0
        negated_topics = defaultdict(list)

        for i, sentence in enumerate(sentences):
            lower = sentence.lower()
            has_negation = bool(re.search(r"\bnot\b|\bn't\b|\bno\b|\bnever\b|\bneither\b", lower))
            keywords = self._extract_keywords(lower)

            for kw in keywords:
                negated_topics[kw].append({"index": i, "negated": has_negation})

        for topic, occurrences in negated_topics.items():
            if len(occurrences) > 1:
                neg_states = [o["negated"] for o in occurrences]
                if True in neg_states and False in neg_states:
                    issues.append(f"Inconsistent stance on '{topic}' - both affirmed and negated")
                    score -= 0.15

        return {"score": max(0, score), "issues": issues}

    def _check_numerical_consistency(self, sentences):
        """Check for conflicting numerical claims."""
        issues = []
        score = 1.0
        number_contexts = defaultdict(list)

        for sentence in sentences:
            lower = sentence.lower()
            numbers = re.findall(r"\b(\d+(?:\.\d+)?)\b", lower)
            keywords = self._extract_keywords(lower)

            for num in numbers:
                for kw in keywords:
                    number_contexts[kw].append(float(num))

        for context, numbers in number_contexts.items():
            if len(numbers) > 1:
                unique_nums = list(set(numbers))
                if len(unique_nums) > 1:
                    max_val = max(unique_nums)
                    min_val = min(unique_nums)
                    if max_val > 0 and (max_val - min_val) / max_val > 0.5:
                        issues.append(f"Inconsistent numbers for '{context}': {unique_nums}")
                        score -= 0.15

        return {"score": max(0, score), "issues": issues}

    def _check_temporal_consistency(self, sentences):
        """Check for temporal logic issues."""
        issues = []
        score = 1.0
        events = []

        for sentence in sentences:
            years = re.findall(r"\b((?:19|20)\d{2})\b", sentence)
            tense = self._detect_tense(sentence)
            if years:
                for year in years:
                    events.append({"year": int(year), "tense": tense, "text": sentence[:80]})

        for i in range(len(events)):
            for j in range(i + 1, len(events)):
                if events[i]["year"] > events[j]["year"]:
                    if events[i]["tense"] == "past" and events[j]["tense"] == "future":
                        issues.append("Temporal inconsistency: later year described in past tense while earlier year in future tense")
                        score -= 0.2

        return {"score": max(0, score), "issues": issues}

    def _check_causal_logic(self, sentences):
        """Check for logical causal reasoning issues."""
        issues = []
        score = 1.0
        causal_markers = ["because", "therefore", "thus", "hence", "so",
                          "consequently", "as a result", "due to", "since",
                          "leading to", "causes", "caused by"]

        for sentence in sentences:
            lower = sentence.lower()
            for marker in causal_markers:
                if marker in lower:
                    parts = lower.split(marker)
                    if len(parts) >= 2:
                        cause = parts[0].strip()
                        effect = parts[1].strip()
                        if len(cause.split()) < 2 or len(effect.split()) < 2:
                            issues.append(f"Weak causal reasoning near '{marker}'")
                            score -= 0.1

        return {"score": max(0, score), "issues": issues}

    def _word_overlap(self, text1, text2):
        words1 = set(text1.split())
        words2 = set(text2.split())
        if not words1 or not words2:
            return 0
        return len(words1 & words2) / min(len(words1), len(words2))

    def _extract_keywords(self, text):
        stop_words = {"the", "a", "an", "is", "are", "was", "were", "in", "on", "to", "for", "of", "and", "or", "but", "it", "this", "that", "with", "as", "by", "at", "from"}
        words = re.findall(r"\b[a-z]+\b", text)
        return [w for w in words if w not in stop_words and len(w) > 3]

    def _detect_tense(self, sentence):
        lower = sentence.lower()
        if re.search(r"\bwill\b|\bshall\b|\bgoing to\b", lower):
            return "future"
        if re.search(r"\bwas\b|\bwere\b|\bdid\b|\bhad\b|\b\w+ed\b", lower):
            return "past"
        return "present"
