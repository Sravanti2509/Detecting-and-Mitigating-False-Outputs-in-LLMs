"""
Hallucination Detection Pipeline (FR6)
Orchestrates the complete hallucination detection workflow.
"""

import re

from .preprocessor import TextPreprocessor
from .feature_extractor import FeatureExtractor
from .context_checker import ContextChecker
from .factual_verifier import FactualVerifier
from .logical_checker import LogicalChecker
from .repetition_detector import RepetitionDetector
from .confidence_scorer import ConfidenceScorer
from .hallucination_scorer import HallucinationScorer
from .report_generator import ReportGenerator


class HallucinationDetectionPipeline:
    """
    Complete pipeline for detecting hallucinations in LLM responses.
    Implements FR6 (Pipeline), FR12 (Multi-Check Analyzer), FR14 (Reliability Score).
    """

    def __init__(self):
        self.preprocessor = TextPreprocessor()
        self.feature_extractor = FeatureExtractor()
        self.context_checker = ContextChecker()
        self.factual_verifier = FactualVerifier()
        self.logical_checker = LogicalChecker()
        self.repetition_detector = RepetitionDetector()
        self.confidence_scorer = ConfidenceScorer()
        self.hallucination_scorer = HallucinationScorer()
        self.report_generator = ReportGenerator()

    def analyze(self, prompt, response_text):
        """
        Run the complete hallucination detection pipeline.

        Args:
            prompt: The user's original prompt
            response_text: The LLM's response

        Returns:
            Complete analysis report dict
        """
        # FR4: Preprocess
        preprocessed = self.preprocessor.preprocess(response_text)

        # FR5: Feature extraction
        features = self.feature_extractor.extract(preprocessed)

        # FR7: Context consistency
        context_result = self.context_checker.check(prompt, response_text, features)

        # FR8: Factual verification
        factual_result = self.factual_verifier.verify(response_text, features, prompt)

        # FR9: Logical consistency
        logical_result = self.logical_checker.check(response_text, features)

        # FR10: Repetition detection
        repetition_result = self.repetition_detector.detect(response_text, preprocessed)

        # FR11: Confidence scoring
        confidence_result = self.confidence_scorer.score(response_text, features)

        # FR12 + FR13: Multi-check analysis & hallucination scoring
        hallucination_result = self.hallucination_scorer.score(
            context_result, factual_result, logical_result,
            repetition_result, confidence_result
        )

        # Sentence-level annotation for visibility
        annotated_sentences = self._annotate_sentences(
            response_text, prompt, factual_result, logical_result,
            repetition_result, confidence_result, context_result
        )

        # FR16: Report generation
        report = self.report_generator.generate(
            prompt, response_text, preprocessed, features,
            context_result, factual_result, logical_result,
            repetition_result, confidence_result, hallucination_result
        )

        report["annotated_response"] = annotated_sentences

        return report

    def _annotate_sentences(self, response_text, prompt,
                            factual_result, logical_result,
                            repetition_result, confidence_result,
                            context_result):
        """Annotate each sentence with its issues and status."""
        sentences = re.split(r'(?<=[.!?])\s+', response_text)
        sentences = [s.strip() for s in sentences if s.strip()]

        # Build lookup of issues per sentence
        factual_issues = factual_result.get("issues", [])
        logical_issues = logical_result.get("issues", [])
        repetition_issues = repetition_result.get("issues", [])
        claim_details = factual_result.get("claim_details", [])

        annotated = []

        for idx, sentence in enumerate(sentences):
            entry = {
                "index": idx,
                "text": sentence,
                "status": "clean",       # clean, warning, danger
                "issues": [],
                "checks": {
                    "factual": "pass",
                    "logical": "pass",
                    "repetition": "pass",
                    "context": "pass",
                },
            }

            sentence_snippet = sentence[:100].lower()

            # --- Factual check ---
            for claim in claim_details:
                claim_sentence = claim.get("sentence", "")
                if claim_sentence and claim_sentence.strip() == sentence.strip():
                    if claim["status"] == "suspicious":
                        entry["checks"]["factual"] = "fail"
                        reason = claim.get("reason", "Suspicious factual claim")
                        entry["issues"].append({
                            "type": "factual",
                            "severity": "danger",
                            "message": reason,
                            "claim": claim.get("claim", ""),
                        })
                    elif claim["status"] == "unverifiable":
                        if entry["checks"]["factual"] != "fail":
                            entry["checks"]["factual"] = "warn"
                        entry["issues"].append({
                            "type": "factual",
                            "severity": "warning",
                            "message": claim.get("reason", "Unverifiable claim"),
                            "claim": claim.get("claim", ""),
                        })
                    elif claim["status"] == "verified":
                        if entry["checks"]["factual"] == "pass":
                            entry["checks"]["factual"] = "verified"

            # Also match issues that quote this sentence directly
            for issue in factual_issues:
                # Issues formatted as: 'Suspicious claim: "sentence text..."'
                quoted = re.search(r'"([^"]+)"', issue)
                if quoted:
                    quote_text = quoted.group(1).rstrip('.')
                    if sentence.lower().startswith(quote_text.lower()[:40]):
                        already = any(i["message"] == issue for i in entry["issues"])
                        if not already:
                            sev = "danger" if "suspicious" in issue.lower() else "warning"
                            entry["issues"].append({
                                "type": "factual",
                                "severity": sev,
                                "message": issue,
                            })
                            if sev == "danger":
                                entry["checks"]["factual"] = "fail"
                            elif entry["checks"]["factual"] != "fail":
                                entry["checks"]["factual"] = "warn"
                elif "year" in issue.lower() and "conflict" in issue.lower():
                    # Year conflict issues: match by entity and year in sentence
                    year_match = re.search(r"Year (\d{4})", issue)
                    entity_match = re.search(r"for '([^']+)'", issue)
                    if year_match and entity_match:
                        y = year_match.group(1)
                        e = entity_match.group(1)
                        if y in sentence and e in sentence.lower():
                            entry["issues"].append({
                                "type": "factual",
                                "severity": "warning",
                                "message": issue,
                            })
                            if entry["checks"]["factual"] != "fail":
                                entry["checks"]["factual"] = "warn"

            # --- Logical check: only match issues that specifically reference content in this sentence ---
            for issue in logical_issues:
                issue_lower = issue.lower()
                # Numerical inconsistency: match by the context word
                num_match = re.search(r"for '([^']+)'", issue)
                if num_match:
                    if num_match.group(1) in sentence.lower():
                        # Verify at least one number from the issue appears in sentence
                        issue_nums = re.findall(r'\d+\.?\d*', issue)
                        sent_nums = re.findall(r'\d+\.?\d*', sentence)
                        if set(issue_nums) & set(sent_nums):
                            entry["checks"]["logical"] = "warn"
                            entry["issues"].append({
                                "type": "logical",
                                "severity": "warning",
                                "message": issue,
                            })
                elif "contradiction" in issue_lower or "self-contradiction" in issue_lower:
                    keywords = self._extract_issue_keywords(issue)
                    match_count = sum(1 for w in keywords if w in sentence.lower())
                    if match_count >= 2:
                        entry["checks"]["logical"] = "fail"
                        entry["issues"].append({
                            "type": "logical",
                            "severity": "danger",
                            "message": issue,
                        })

            # --- Repetition check: only match if repeated content is in this sentence ---
            for issue in repetition_issues:
                quoted = re.search(r'"([^"]+)"', issue)
                if quoted and quoted.group(1).lower() in sentence.lower():
                    entry["checks"]["repetition"] = "warn"
                    entry["issues"].append({
                        "type": "repetition",
                        "severity": "warning",
                        "message": issue,
                    })

            # --- Heuristic sentence-level checks ---
            self._heuristic_sentence_check(sentence, entry)

            # --- Determine overall status ---
            if any(i["severity"] == "danger" for i in entry["issues"]):
                entry["status"] = "danger"
            elif any(i["severity"] == "warning" for i in entry["issues"]):
                entry["status"] = "warning"
            else:
                entry["status"] = "clean"

            annotated.append(entry)

        return annotated

    def _heuristic_sentence_check(self, sentence, entry):
        """Apply direct heuristic checks to a sentence."""
        lower = sentence.lower()

        # Future year stated as fact
        years = re.findall(r'\b(20[3-9]\d|2[1-9]\d{2})\b', sentence)
        if years:
            for y in years:
                entry["issues"].append({
                    "type": "factual",
                    "severity": "danger",
                    "message": f"Year {y} is in the future — likely fabricated",
                })
                entry["checks"]["factual"] = "fail"

        # Impossible percentage (>100%)
        pcts = re.findall(r'(\d+(?:\.\d+)?)\s*%', sentence)
        for p in pcts:
            if float(p) > 100:
                entry["issues"].append({
                    "type": "factual",
                    "severity": "danger",
                    "message": f"Percentage {p}% exceeds 100% — impossible value",
                })
                entry["checks"]["factual"] = "fail"

        # Vague attribution
        vague_patterns = [
            r"according to research",
            r"studies show",
            r"research shows",
            r"experts say",
            r"scientists believe",
            r"data indicates",
        ]
        for pat in vague_patterns:
            if re.search(pat, lower):
                already = any("vague" in i["message"].lower() or "attribution" in i["message"].lower()
                              for i in entry["issues"])
                if not already:
                    entry["issues"].append({
                        "type": "factual",
                        "severity": "warning",
                        "message": "Vague attribution without specific source cited",
                    })
                    if entry["checks"]["factual"] != "fail":
                        entry["checks"]["factual"] = "warn"

        # Contradictory superlatives ("both X and Y")
        if re.search(r'both the \w+est and the \w+est', lower):
            entry["issues"].append({
                "type": "logical",
                "severity": "danger",
                "message": "Contradictory superlatives — logically impossible",
            })
            entry["checks"]["logical"] = "fail"

        # Absolute claims ("always", "never", "every ... ever")
        absolute_patterns = [
            r'\bhas always been\b',
            r'\bhas never\b.*\bthroughout\b',
            r'\bevery .+? ever\b',
        ]
        for pat in absolute_patterns:
            if re.search(pat, lower):
                already = any("absolute" in i["message"].lower() for i in entry["issues"])
                if not already:
                    entry["issues"].append({
                        "type": "factual",
                        "severity": "warning",
                        "message": "Absolute claim — rarely true in practice",
                    })
                    if entry["checks"]["factual"] != "fail":
                        entry["checks"]["factual"] = "warn"

    def _extract_issue_keywords(self, issue_text):
        """Extract meaningful keywords from an issue description."""
        stop = {"the", "a", "an", "is", "are", "was", "were", "and", "or",
                "for", "in", "on", "to", "of", "with", "about", "may", "has",
                "have", "been", "not", "both", "uses", "between", "detected",
                "potential", "possible", "inconsistent", "contradiction"}
        words = re.findall(r"[a-z]+", issue_text.lower())
        return [w for w in words if w not in stop and len(w) > 3]
