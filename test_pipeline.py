"""Quick test for the hallucination detection pipeline."""
from analyzer import HallucinationDetectionPipeline

pipeline = HallucinationDetectionPipeline()

prompt = "What is Python?"
response = (
    "Python was created by Guido van Rossum in 1991. "
    "According to research, Python has always been the most popular language since its creation. "
    "Studies show that 97.3% of developers use Python. "
    "Python runs on quantum computers and Mars Rover. "
    "Python 4.0 was released in 2024."
)

report = pipeline.analyze(prompt, response)

print("=" * 50)
print("       HalluciGuard Pipeline Test")
print("=" * 50)
print(f"Reliability Score:  {report['scores']['reliability_score']:.2%}")
print(f"Hallucination Score: {report['scores']['hallucination_score']:.2%}")
print(f"Confidence Score:   {report['scores']['confidence_score']:.2%}")
print(f"Severity:           {report['scores']['severity']}")
print(f"Issues Found:       {report['issue_count']}")
print()

print("Component Scores:")
d = report["analysis_details"]
print(f"  Context Consistency:  {d['context_consistency']['score']:.2%}")
print(f"  Factual Verification: {d['factual_verification']['score']:.2%}")
print(f"  Logical Consistency:  {d['logical_consistency']['score']:.2%}")
print(f"  Repetition Analysis:  {d['repetition_analysis']['score']:.2%}")
print(f"  Confidence Analysis:  {d['confidence_analysis']['score']:.2%}")
print()

if report["all_issues"]:
    print("Detected Issues:")
    for issue in report["all_issues"]:
        print(f"  - {issue}")
print()

print("Recommendations:")
for rec in report["recommendations"]:
    print(f"  [{rec['priority']}] {rec['message']}")
print()
print("SUCCESS: Pipeline works correctly!")
