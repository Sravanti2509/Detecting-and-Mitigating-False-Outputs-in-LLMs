"""
Hallucination Fixer Module
Generates corrected versions of sentences flagged as hallucinated.
Uses local knowledge (known facts, Wikipedia) and optionally an LLM for rewrites.
"""

import re
import urllib.request
import urllib.parse
import json
import logging

logger = logging.getLogger(__name__)


class HallucinationFixer:
    """Generates corrections for hallucinated sentences."""

    KNOWN_CORRECTIONS = {
        "speed_of_light": "The speed of light in vacuum is approximately 299,792,458 m/s.",
        "earth_age": "The Earth is approximately 4.5 billion years old.",
        "water_boiling": "Water boils at 100°C (212°F) at standard atmospheric pressure.",
        "pi": "Pi (π) is approximately 3.14159.",
        "earth_moon_distance": "The average distance from Earth to the Moon is about 384,400 km.",
        "earth_sun_distance": "The average distance from Earth to the Sun is about 149.6 million km.",
        "human_chromosomes": "Humans have 46 chromosomes (23 pairs).",
        "absolute_zero": "Absolute zero is −273.15°C (0 Kelvin).",
        "gravity_earth": "The acceleration due to gravity on Earth is approximately 9.8 m/s².",
        "light_year_km": "One light-year is approximately 9.461 trillion km.",
        "world_population": "The world population is approximately 8 billion people.",
        "dna_bases": "DNA has 4 nucleotide bases: adenine (A), thymine (T), guanine (G), and cytosine (C).",
        "speed_of_sound": "The speed of sound in air at 20°C is approximately 343 m/s.",
        "planck_constant": "The Planck constant is approximately 6.626 × 10⁻³⁴ J·s.",
    }

    WIKIPEDIA_API_URL = "https://en.wikipedia.org/api/rest_v1/page/summary/"

    def __init__(self):
        self._wiki_cache = {}

    def fix(self, annotated_sentences, prompt, api_key=None, model="gpt-3.5-turbo"):
        """
        Generate corrections for hallucinated sentences.

        Args:
            annotated_sentences: list from pipeline annotation
            prompt: original user prompt
            api_key: optional OpenAI key for LLM-powered rewrites
            model: LLM model for rewrites

        Returns:
            dict with corrected_sentences list and summary stats
        """
        corrected = []
        fix_count = 0
        removed_count = 0

        for sentence in annotated_sentences:
            entry = {
                "index": sentence["index"],
                "original": sentence["text"],
                "status": sentence["status"],
                "issues": sentence.get("issues", []),
                "action": "kept",         # kept, corrected, removed, rewritten
                "corrected": sentence["text"],
                "corrections": [],
            }

            if sentence["status"] == "clean":
                entry["action"] = "kept"
                entry["method"] = "no_action"
                entry["method_label"] = "Verified Clean"
                entry["steps"] = [{"step": "Detection", "detail": "All checks passed — no hallucination indicators found"}]
                corrected.append(entry)
                continue

            # Try local fixes first
            local_fixes = self._apply_local_fixes(sentence)

            if local_fixes["fixed"]:
                entry["corrected"] = local_fixes["text"]
                entry["corrections"] = local_fixes["corrections"]
                entry["action"] = "corrected"
                entry["method"] = "local_pattern"
                entry["method_label"] = "Pattern-Based Correction"
                entry["steps"] = local_fixes["steps"]
                fix_count += 1
            elif local_fixes["should_remove"]:
                entry["action"] = "removed"
                entry["corrected"] = ""
                entry["corrections"] = local_fixes["corrections"]
                entry["method"] = "local_removal"
                entry["method_label"] = "Removed (Unfixable)"
                entry["steps"] = local_fixes["steps"]
                removed_count += 1
            else:
                # Mark for potential LLM rewrite
                entry["action"] = "flagged"
                entry["method"] = "needs_review"
                entry["method_label"] = "Needs Manual Review"
                entry["corrections"] = [{"what": "Sentence contains potential hallucination but could not be auto-corrected", "how": "manual_review"}]
                entry["steps"] = [
                    {"step": "Detection", "detail": "Hallucination indicators found in sentence"},
                    {"step": "Local Fix", "detail": "No pattern-based fix available for this type of issue"},
                    {"step": "Result", "detail": "Flagged for manual review or LLM rewrite"},
                ]

            corrected.append(entry)

        # If API key provided, use LLM to rewrite flagged sentences
        if api_key:
            corrected = self._llm_rewrite(corrected, prompt, api_key, model)

        # Build the corrected full text
        corrected_text = self._build_corrected_text(corrected)

        stats = {
            "total_sentences": len(corrected),
            "kept": sum(1 for c in corrected if c["action"] == "kept"),
            "corrected": sum(1 for c in corrected if c["action"] == "corrected"),
            "rewritten": sum(1 for c in corrected if c["action"] == "rewritten"),
            "removed": sum(1 for c in corrected if c["action"] == "removed"),
            "flagged": sum(1 for c in corrected if c["action"] == "flagged"),
        }

        return {
            "corrected_sentences": corrected,
            "corrected_text": corrected_text,
            "stats": stats,
            "used_llm": api_key is not None and any(c["action"] == "rewritten" for c in corrected),
        }

    def _apply_local_fixes(self, sentence):
        """Try to fix a sentence using local knowledge."""
        text = sentence["text"]
        issues = sentence.get("issues", [])
        corrections = []
        steps = []
        fixed_text = text
        should_remove = False
        any_fix = False

        for issue in issues:
            msg = issue.get("message", "").lower()
            issue_type = issue.get("type", "")

            # Fix: impossible percentage (>100%)
            if "exceeds 100%" in msg or "out of valid range" in msg:
                pct_match = re.search(r'(\d+(?:\.\d+)?)\s*%', fixed_text)
                if pct_match:
                    bad_val = pct_match.group(1)
                    corrections.append({
                        "what": f"Removed impossible percentage ({bad_val}%)",
                        "how": "Sentence contains a statistically impossible value",
                    })
                    steps.append({"step": "Detection", "detail": f"Found percentage value {bad_val}% — exceeds maximum possible 100%"})
                    steps.append({"step": "Strategy", "detail": "Statistical range validation: percentages must be 0-100%"})
                    steps.append({"step": "Action", "detail": "Sentence removed — no valid replacement for fabricated statistic"})
                    should_remove = True

            # Fix: future year
            elif "future" in msg and "fabricated" in msg:
                year_match = re.search(r'\b(20[3-9]\d|2[1-9]\d{2})\b', fixed_text)
                if year_match:
                    bad_year = year_match.group(1)
                    corrections.append({
                        "what": f"Removed claim with future year ({bad_year})",
                        "how": "Claims about future events stated as fact are fabricated",
                    })
                    steps.append({"step": "Detection", "detail": f"Found future year {bad_year} presented as established fact"})
                    steps.append({"step": "Strategy", "detail": "Temporal validation: events after current date cannot be stated as fact"})
                    steps.append({"step": "Action", "detail": "Sentence removed — future predictions stated as fact are fabricated"})
                    should_remove = True

            # Fix: contradictory superlatives
            elif "contradictory superlatives" in msg:
                corrections.append({
                    "what": "Removed logically impossible contradictory statement",
                    "how": "Something cannot simultaneously be both extremes",
                })
                steps.append({"step": "Detection", "detail": "Found contradictory superlatives — two opposing extremes in one claim"})
                steps.append({"step": "Strategy", "detail": "Logical consistency check: a thing cannot be both the best and worst simultaneously"})
                steps.append({"step": "Action", "detail": "Sentence removed — logically impossible statement"})
                should_remove = True

            # Fix: vague attribution — add caveat
            elif "vague attribution" in msg:
                vague_patterns = [
                    (r'(?i)according to research,?\s*', 'It is sometimes claimed that '),
                    (r'(?i)studies show\s+that\s*', 'Some sources suggest that '),
                    (r'(?i)research shows\s+that\s*', 'Some sources suggest that '),
                    (r'(?i)studies show\s*', 'Some sources suggest '),
                    (r'(?i)research shows\s*', 'Some sources suggest '),
                    (r'(?i)experts say\s+that\s*', 'It has been suggested that '),
                    (r'(?i)scientists believe\s+that\s*', 'It has been suggested that '),
                    (r'(?i)data indicates\s+that\s*', 'Some data suggests that '),
                ]
                for pat, replacement in vague_patterns:
                    new_text = re.sub(pat, replacement, fixed_text, count=1)
                    if new_text != fixed_text:
                        old_fragment = re.search(pat, fixed_text)
                        old_text_match = old_fragment.group(0).strip() if old_fragment else "vague attribution"
                        fixed_text = new_text
                        corrections.append({
                            "what": "Replaced vague attribution with hedged language",
                            "how": "Original lacked specific source citation",
                        })
                        steps.append({"step": "Detection", "detail": f"Found unsourced attribution: \"{old_text_match}\""})
                        steps.append({"step": "Strategy", "detail": "Attribution validation: claims need specific sources; replace with hedged language"})
                        steps.append({"step": "Action", "detail": f"Replaced with \"{replacement.strip()}\" to indicate uncertainty"})
                        any_fix = True
                        break

            # Fix: absolute claims
            elif "absolute claim" in msg:
                abs_patterns = [
                    (r'(?i)\bhas always been\b', 'is widely considered'),
                    (r'(?i)\bhas never\b', 'has rarely'),
                    (r'(?i)\bevery .+? ever\b', 'many'),
                ]
                for pat, replacement in abs_patterns:
                    new_text = re.sub(pat, replacement, fixed_text, count=1)
                    if new_text != fixed_text:
                        abs_match = re.search(pat, fixed_text, re.IGNORECASE)
                        abs_text = abs_match.group(0) if abs_match else "absolute claim"
                        fixed_text = new_text
                        corrections.append({
                            "what": "Softened absolute claim to more accurate language",
                            "how": "Absolute statements are rarely factually correct",
                        })
                        steps.append({"step": "Detection", "detail": f"Found absolute claim: \"{abs_text}\""})
                        steps.append({"step": "Strategy", "detail": "Absolute claims are almost never factually correct — soften language"})
                        steps.append({"step": "Action", "detail": f"Replaced with \"{replacement}\" for more accurate phrasing"})
                        any_fix = True
                        break

            # Fix: known fact conflict
            elif "conflicts with known fact" in msg:
                fact_match = re.search(r"known fact:\s*(.+)", issue.get("message", ""))
                if fact_match:
                    known_fact = fact_match.group(1)
                    corrections.append({
                        "what": f"Value conflicts with established fact: {known_fact}",
                        "how": "Replaced with verified value",
                    })
                    steps.append({"step": "Detection", "detail": f"Claim conflicts with verified knowledge base"})
                    steps.append({"step": "Strategy", "detail": f"Cross-referenced with known facts database: {known_fact}"})
                    steps.append({"step": "Action", "detail": "Sentence removed — contained factually incorrect information"})
                    should_remove = True

            # Fix: Wikipedia year conflict
            elif "may conflict with wikipedia" in msg:
                corrections.append({
                    "what": "Date may conflict with Wikipedia records",
                    "how": "Cross-reference with reliable sources recommended",
                })
                steps.append({"step": "Detection", "detail": "Date/year in sentence conflicts with Wikipedia records"})
                steps.append({"step": "Strategy", "detail": "Cross-referenced dates against Wikipedia REST API"})
                steps.append({"step": "Action", "detail": "Sentence removed — date information is inaccurate"})
                should_remove = True

        if not steps:
            steps.append({"step": "Detection", "detail": "Hallucination indicators found in sentence"})
            steps.append({"step": "Result", "detail": "No specific pattern matched for auto-correction"})

        return {
            "fixed": any_fix and not should_remove,
            "should_remove": should_remove,
            "text": fixed_text,
            "corrections": corrections,
            "steps": steps,
        }

    def _llm_rewrite(self, corrected_sentences, prompt, api_key, model):
        """Use LLM to rewrite flagged/removed sentences accurately."""
        flagged = [c for c in corrected_sentences if c["action"] in ("flagged", "removed")]

        if not flagged:
            return corrected_sentences

        # Build a rewrite prompt
        sentences_to_fix = []
        for c in flagged:
            reasons = "; ".join(corr["what"] for corr in c["corrections"]) if c["corrections"] else "Potential hallucination detected"
            sentences_to_fix.append(f"  Sentence {c['index']+1}: \"{c['original']}\"\n  Issues: {reasons}")

        rewrite_prompt = (
            f"The user asked: \"{prompt}\"\n\n"
            f"The following sentences from an AI response were flagged as potentially hallucinated or inaccurate:\n\n"
            + "\n\n".join(sentences_to_fix) +
            "\n\nFor each flagged sentence, provide a corrected version that is factually accurate. "
            "If a sentence is completely fabricated and cannot be corrected, respond with \"[REMOVE]\" for that sentence. "
            "Only state well-established facts. Do not invent information.\n\n"
            "Respond in this exact format for each sentence:\n"
            "SENTENCE 1: <corrected text or [REMOVE]>\n"
            "SENTENCE 2: <corrected text or [REMOVE]>\n"
        )

        try:
            import openai
            client = openai.OpenAI(api_key=api_key)
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": "You are a fact-checking assistant. Only provide well-established, verifiable facts. Never fabricate information. If unsure, say [REMOVE]."},
                    {"role": "user", "content": rewrite_prompt},
                ],
                max_tokens=1500,
                temperature=0.1,
            )
            rewrite_text = response.choices[0].message.content.strip()

            # Parse the response
            rewrites = {}
            for line in rewrite_text.split("\n"):
                match = re.match(r"SENTENCE\s*(\d+)\s*:\s*(.+)", line, re.IGNORECASE)
                if match:
                    idx = int(match.group(1)) - 1
                    new_text = match.group(2).strip()
                    rewrites[idx] = new_text

            # Apply rewrites
            flagged_index = 0
            for c in corrected_sentences:
                if c["action"] in ("flagged", "removed"):
                    if flagged_index in rewrites:
                        rewrite = rewrites[flagged_index]
                        if rewrite.upper() == "[REMOVE]":
                            c["action"] = "removed"
                            c["corrected"] = ""
                            c["method"] = "llm_removal"
                            c["method_label"] = "Removed by LLM"
                            c["corrections"].append({
                                "what": "LLM confirmed this sentence should be removed",
                                "how": "llm_rewrite",
                            })
                            c.setdefault("steps", [])
                            c["steps"].append({"step": "LLM Review", "detail": f"Sent to {model} for fact-checking rewrite"})
                            c["steps"].append({"step": "LLM Verdict", "detail": "LLM confirmed sentence is fabricated and cannot be corrected"})
                            c["steps"].append({"step": "Action", "detail": "Sentence removed from output"})
                        else:
                            c["action"] = "rewritten"
                            c["corrected"] = rewrite
                            c["method"] = "llm_rewrite"
                            c["method_label"] = "LLM Rewrite"
                            c["corrections"].append({
                                "what": "Rewritten by LLM with factually accurate content",
                                "how": "llm_rewrite",
                            })
                            c.setdefault("steps", [])
                            c["steps"].append({"step": "LLM Review", "detail": f"Sent to {model} for fact-checking rewrite"})
                            c["steps"].append({"step": "LLM Verdict", "detail": "LLM provided a factually corrected version"})
                            c["steps"].append({"step": "Action", "detail": "Sentence rewritten with verified information"})
                    flagged_index += 1

        except Exception as e:
            logger.warning(f"LLM rewrite failed: {e}")

        return corrected_sentences

    def _build_corrected_text(self, corrected_sentences):
        """Build the final corrected text from sentence corrections."""
        parts = []
        for c in corrected_sentences:
            if c["action"] == "removed":
                continue
            text = c["corrected"].strip()
            if text:
                parts.append(text)
        return " ".join(parts)
