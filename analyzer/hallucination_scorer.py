"""
Hallucination Scorer Module (FR13)
Computes hallucination score indicating likelihood of fabricated information.
"""


class HallucinationScorer:
    """Computes overall hallucination score from all analysis results."""

    WEIGHTS = {
        "context_consistency": 0.25,
        "factual_verification": 0.30,
        "logical_consistency": 0.20,
        "repetition": 0.10,
        "confidence": 0.15,
    }

    def score(self, context_result, factual_result, logical_result,
              repetition_result, confidence_result):
        """Compute overall hallucination score."""
        component_scores = {
            "context_consistency": context_result["score"],
            "factual_verification": factual_result["score"],
            "logical_consistency": logical_result["score"],
            "repetition": repetition_result["score"],
            "confidence": confidence_result["score"],
        }

        # Higher component scores mean MORE reliable (less hallucination)
        # Hallucination score = 1 - weighted reliability
        weighted_reliability = sum(
            component_scores[k] * self.WEIGHTS[k]
            for k in self.WEIGHTS
        )

        hallucination_score = round(1.0 - weighted_reliability, 4)
        reliability_score = round(weighted_reliability, 4)

        # Determine severity level
        if hallucination_score < 0.2:
            severity = "LOW"
            summary = "Response appears highly reliable with minimal hallucination risk."
        elif hallucination_score < 0.4:
            severity = "MODERATE"
            summary = "Response is mostly reliable but contains some elements that may be inaccurate."
        elif hallucination_score < 0.6:
            severity = "ELEVATED"
            summary = "Response shows significant signs of potential hallucination. Verify key claims."
        elif hallucination_score < 0.8:
            severity = "HIGH"
            summary = "Response has major reliability concerns. Multiple hallucination indicators detected."
        else:
            severity = "CRITICAL"
            summary = "Response is highly likely to contain fabricated or incorrect information."

        # Collect all issues
        all_issues = []
        all_issues.extend(context_result.get("issues", []))
        all_issues.extend(factual_result.get("issues", []))
        all_issues.extend(logical_result.get("issues", []))
        all_issues.extend(repetition_result.get("issues", []))

        return {
            "hallucination_score": hallucination_score,
            "reliability_score": reliability_score,
            "severity": severity,
            "summary": summary,
            "component_scores": component_scores,
            "weights": self.WEIGHTS,
            "all_issues": all_issues,
            "issue_count": len(all_issues),
        }
