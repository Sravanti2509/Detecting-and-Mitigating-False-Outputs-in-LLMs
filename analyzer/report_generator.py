"""
Report Generator Module (FR16)
Generates detailed reports with hallucination analysis results.
"""

from datetime import datetime


class ReportGenerator:
    """Generates comprehensive analysis reports."""

    def generate(self, prompt, response_text, preprocessed, features,
                 context_result, factual_result, logical_result,
                 repetition_result, confidence_result, hallucination_result):
        """Generate a complete analysis report."""
        report = {
            "metadata": {
                "timestamp": datetime.now().isoformat(),
                "prompt_length": len(prompt),
                "response_length": len(response_text),
                "word_count": features.get("word_count", 0),
                "sentence_count": features.get("sentence_count", 0),
            },
            "prompt": prompt,
            "response": response_text,
            "scores": {
                "reliability_score": hallucination_result["reliability_score"],
                "hallucination_score": hallucination_result["hallucination_score"],
                "confidence_score": confidence_result["score"],
                "severity": hallucination_result["severity"],
            },
            "summary": hallucination_result["summary"],
            "analysis_details": {
                "context_consistency": {
                    "score": context_result["score"],
                    "details": context_result["details"],
                    "issues": context_result["issues"],
                },
                "factual_verification": {
                    "score": factual_result["score"],
                    "claims_found": factual_result["claims_found"],
                    "verified_claims": factual_result.get("verified_claims", 0),
                    "suspicious_claims": factual_result["suspicious_claims"],
                    "unverifiable_claims": factual_result["unverifiable_claims"],
                    "issues": factual_result["issues"],
                    "claim_details": factual_result.get("claim_details", []),
                    "knowledge_sources_used": factual_result.get("knowledge_sources_used", []),
                },
                "logical_consistency": {
                    "score": logical_result["score"],
                    "details": logical_result["details"],
                    "issues": logical_result["issues"],
                },
                "repetition_analysis": {
                    "score": repetition_result["score"],
                    "details": repetition_result["details"],
                    "repeated_elements": repetition_result.get("repeated_elements", {}),
                    "issues": repetition_result["issues"],
                },
                "confidence_analysis": {
                    "score": confidence_result["score"],
                    "details": confidence_result["details"],
                },
            },
            "all_issues": hallucination_result["all_issues"],
            "issue_count": hallucination_result["issue_count"],
            "features": {
                "hedge_word_count": features.get("hedge_word_count", 0),
                "certainty_word_count": features.get("certainty_word_count", 0),
                "vague_word_count": features.get("vague_word_count", 0),
                "numeric_claims": features.get("numeric_claims", 0),
                "named_entities": features.get("named_entities", []),
                "factual_claim_count": features.get("factual_claim_count", 0),
                "negation_count": features.get("negation_count", 0),
                "superlative_count": features.get("superlative_count", 0),
                "vocabulary_richness": features.get("vocabulary_richness", 0),
                "entropy": features.get("entropy", 0),
            },
            "recommendations": self._generate_recommendations(hallucination_result, context_result, factual_result, logical_result),
        }

        return report

    def _generate_recommendations(self, hallucination_result, context_result, factual_result, logical_result):
        """Generate actionable recommendations based on analysis."""
        recommendations = []

        if hallucination_result["hallucination_score"] > 0.5:
            recommendations.append({
                "priority": "HIGH",
                "message": "This response has significant hallucination risk. Cross-verify all factual claims with reliable sources before using this information.",
            })

        if context_result["score"] < 0.5:
            recommendations.append({
                "priority": "MEDIUM",
                "message": "The response may not fully address your prompt. Consider rephrasing your question for more relevant results.",
            })

        if factual_result["suspicious_claims"] > 0:
            recommendations.append({
                "priority": "HIGH",
                "message": f"{factual_result['suspicious_claims']} suspicious factual claim(s) detected. Verify these against authoritative sources.",
            })

        if factual_result["unverifiable_claims"] > 2:
            recommendations.append({
                "priority": "MEDIUM",
                "message": "Multiple claims lack specific sources or citations. Request the LLM to provide references.",
            })

        if logical_result["score"] < 0.6:
            recommendations.append({
                "priority": "MEDIUM",
                "message": "Logical inconsistencies detected. The response may contain contradictions.",
            })

        if not recommendations:
            recommendations.append({
                "priority": "LOW",
                "message": "Response appears generally reliable. Standard verification practices still recommended.",
            })

        return recommendations
