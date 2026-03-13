"""
Factual Verifier Module (FR8)
Verifies factual claims in LLM responses using heuristic analysis
and external knowledge sources (Wikipedia API) for cross-referencing.
"""

import re
import urllib.request
import urllib.parse
import json
import logging

logger = logging.getLogger(__name__)


class FactualVerifier:
    """Verifies factual claims in LLM responses using heuristics + Wikipedia."""

    KNOWN_FACTS = {
        "earth_age": {"value": "4.5 billion years", "range": (4.4e9, 4.6e9),
                      "keywords": ["earth", "age", "years old", "billion years"]},
        "speed_of_light": {"value": "299,792,458 m/s", "range": (299792000, 299793000),
                           "keywords": ["speed of light", "light speed"]},
        "water_boiling": {"value": "100°C at sea level", "range": (99, 101),
                          "keywords": ["water", "boiling", "boils"]},
        "pi": {"value": "3.14159", "range": (3.14, 3.15),
               "keywords": ["pi", "3.14"]},
        "earth_moon_distance": {"value": "384,400 km", "range": (363000, 406000),
                                "keywords": ["earth", "moon", "distance"]},
        "earth_sun_distance": {"value": "149.6 million km", "range": (147e6, 152e6),
                               "keywords": ["earth", "sun", "distance"]},
        "human_chromosomes": {"value": "46", "range": (46, 46),
                              "keywords": ["human", "chromosomes"]},
        "absolute_zero": {"value": "-273.15°C", "range": (-273.16, -273.14),
                          "keywords": ["absolute zero", "kelvin"]},
        "gravity_earth": {"value": "9.8 m/s²", "range": (9.78, 9.82),
                          "keywords": ["gravity", "earth", "acceleration"]},
        "light_year_km": {"value": "9.461 trillion km", "range": (9.46e12, 9.47e12),
                          "keywords": ["light year", "light-year"]},
        "world_population": {"value": "~8 billion", "range": (7.9e9, 8.2e9),
                             "keywords": ["world population", "global population"]},
        "dna_bases": {"value": "4 (A, T, G, C)", "range": (4, 4),
                      "keywords": ["dna", "bases", "nucleotides"]},
        "speed_of_sound": {"value": "343 m/s in air", "range": (340, 346),
                           "keywords": ["speed of sound"]},
        "planck_constant": {"value": "6.626e-34 J·s", "range": (6.625e-34, 6.627e-34),
                            "keywords": ["planck", "constant"]},
    }

    WIKIPEDIA_API_URL = "https://en.wikipedia.org/api/rest_v1/page/summary/"
    WIKIPEDIA_SEARCH_URL = "https://en.wikipedia.org/w/api.php"

    def __init__(self):
        self._wiki_cache = {}

    def verify(self, response_text, features, prompt):
        """Verify factual claims in the response."""
        sentences = self._split_sentences(response_text)

        results = {
            "claims_found": 0,
            "verifiable_claims": 0,
            "verified_claims": 0,
            "suspicious_claims": 0,
            "unverifiable_claims": 0,
            "score": 1.0,
            "issues": [],
            "claim_details": [],
            "knowledge_sources_used": [],
        }

        # Gather Wikipedia context for entities mentioned in the response
        entities = features.get("named_entities", [])
        wiki_context = self._fetch_wiki_context(entities, prompt)
        if wiki_context:
            results["knowledge_sources_used"].append("Wikipedia")

        for sentence in sentences:
            claims = self._identify_claims(sentence)
            results["claims_found"] += len(claims)

            for claim in claims:
                analysis = self._analyze_claim(claim, sentence)

                # Cross-reference with known facts
                known_check = self._check_against_known_facts(claim, sentence)
                if known_check:
                    analysis.update(known_check)

                # Cross-reference with Wikipedia data
                wiki_check = self._cross_reference_wiki(claim, sentence, wiki_context)
                if wiki_check and wiki_check["confidence"] > analysis.get("confidence", 0):
                    analysis.update(wiki_check)

                results["claim_details"].append(analysis)

                if analysis["status"] == "suspicious":
                    results["suspicious_claims"] += 1
                    snip = sentence[:100] + "..." if len(sentence) > 100 else sentence
                    results["issues"].append(f"Suspicious claim: \"{snip}\"")
                elif analysis["status"] == "unverifiable":
                    results["unverifiable_claims"] += 1
                elif analysis["status"] == "verified":
                    results["verified_claims"] += 1
                    results["verifiable_claims"] += 1
                elif analysis["status"] == "verifiable":
                    results["verifiable_claims"] += 1

        self._check_citation_patterns(response_text, results)
        self._check_specificity_patterns(response_text, features, results)
        self._check_temporal_claims(response_text, results)
        self._check_against_wiki_context(response_text, wiki_context, results)

        total_claims = max(results["claims_found"], 1)
        suspicious_ratio = results["suspicious_claims"] / total_claims
        unverifiable_ratio = results["unverifiable_claims"] / total_claims
        verified_bonus = (results["verified_claims"] / total_claims) * 0.1

        results["score"] = round(
            max(0, min(1.0, 1.0 - (suspicious_ratio * 0.6) - (unverifiable_ratio * 0.2) + verified_bonus)),
            4,
        )

        return results

    # ── Wikipedia integration ────────────────────────────

    def _fetch_wiki_context(self, entities, prompt):
        """Fetch Wikipedia summaries for key entities."""
        context = {}
        search_terms = list(entities[:5])

        # Also extract key nouns from prompt
        prompt_keywords = re.findall(r"\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\b", prompt)
        for kw in prompt_keywords[:3]:
            if kw not in search_terms:
                search_terms.append(kw)

        for term in search_terms[:6]:
            summary = self._wiki_lookup(term)
            if summary:
                context[term.lower()] = summary

        return context

    def _wiki_lookup(self, term):
        """Look up a single term on Wikipedia. Returns summary dict or None."""
        cache_key = term.lower().strip()
        if cache_key in self._wiki_cache:
            return self._wiki_cache[cache_key]

        try:
            encoded = urllib.parse.quote(term.replace(" ", "_"), safe="")
            url = self.WIKIPEDIA_API_URL + encoded
            req = urllib.request.Request(url, headers={
                "User-Agent": "HalluciGuard/1.0 (hallucination-detection; educational)",
                "Accept": "application/json",
            })
            with urllib.request.urlopen(req, timeout=5) as resp:
                if resp.status == 200:
                    data = json.loads(resp.read().decode("utf-8"))
                    result = {
                        "title": data.get("title", ""),
                        "extract": data.get("extract", ""),
                        "description": data.get("description", ""),
                    }
                    self._wiki_cache[cache_key] = result
                    return result
        except Exception:
            pass

        # Try search API as fallback
        try:
            params = urllib.parse.urlencode({
                "action": "query",
                "list": "search",
                "srsearch": term,
                "format": "json",
                "srlimit": "1",
            })
            url = f"{self.WIKIPEDIA_SEARCH_URL}?{params}"
            req = urllib.request.Request(url, headers={
                "User-Agent": "HalluciGuard/1.0 (hallucination-detection; educational)",
            })
            with urllib.request.urlopen(req, timeout=5) as resp:
                if resp.status == 200:
                    data = json.loads(resp.read().decode("utf-8"))
                    results = data.get("query", {}).get("search", [])
                    if results:
                        snippet = re.sub(r"<[^>]+>", "", results[0].get("snippet", ""))
                        result = {
                            "title": results[0].get("title", ""),
                            "extract": snippet,
                            "description": "",
                        }
                        self._wiki_cache[cache_key] = result
                        return result
        except Exception:
            pass

        self._wiki_cache[cache_key] = None
        return None

    def _cross_reference_wiki(self, claim, sentence, wiki_context):
        """Cross-reference a claim against Wikipedia data."""
        if not wiki_context:
            return None

        sentence_lower = sentence.lower()

        for entity, wiki_data in wiki_context.items():
            if entity not in sentence_lower:
                continue

            extract = wiki_data.get("extract", "").lower()
            if not extract:
                continue

            # Check year claims against Wikipedia
            if claim["type"] == "year":
                year = claim["text"]
                if year in extract:
                    return {
                        "status": "verified",
                        "confidence": 0.85,
                        "reason": f"Year {year} confirmed by Wikipedia article on '{wiki_data['title']}'",
                        "source": "Wikipedia",
                    }

            # Check if historical claims match Wikipedia
            if claim["type"] == "historical":
                claim_keywords = set(sentence_lower.split()) - {"was", "is", "the", "a", "an", "in", "of", "and", "to"}
                extract_words = set(extract.split())
                overlap = claim_keywords & extract_words
                if len(overlap) > 3:
                    return {
                        "status": "verified",
                        "confidence": 0.75,
                        "reason": f"Historical claim aligns with Wikipedia: '{wiki_data['title']}'",
                        "source": "Wikipedia",
                    }

        return None

    def _check_against_wiki_context(self, response_text, wiki_context, results):
        """Check for claims that directly contradict Wikipedia information."""
        if not wiki_context:
            return

        response_lower = response_text.lower()
        for entity, wiki_data in wiki_context.items():
            extract = (wiki_data.get("extract", "") or "").lower()
            if not extract or entity not in response_lower:
                continue

            # Check year contradictions
            wiki_years = set(re.findall(r"\b((?:19|20)\d{2})\b", extract))
            response_sentences = self._split_sentences(response_text)

            for sentence in response_sentences:
                if entity not in sentence.lower():
                    continue
                resp_years = re.findall(r"\b((?:19|20)\d{2})\b", sentence)
                for ry in resp_years:
                    if wiki_years and ry not in wiki_years:
                        # The response mentions a year for this entity that doesn't appear in Wikipedia
                        context_snippet = sentence[:100]
                        for wy in wiki_years:
                            if abs(int(ry) - int(wy)) > 5:
                                results["issues"].append(
                                    f"Year {ry} for '{entity}' may conflict with Wikipedia (mentions {', '.join(sorted(wiki_years)[:3])})"
                                )
                                results["suspicious_claims"] += 1
                                break

    # ── Known facts verification ─────────────────────────

    def _check_against_known_facts(self, claim, sentence):
        """Check a claim against the expanded known facts database."""
        sentence_lower = sentence.lower()

        for fact_key, fact_data in self.KNOWN_FACTS.items():
            keywords = fact_data.get("keywords", [])
            if not any(kw in sentence_lower for kw in keywords):
                continue

            # Try to extract a number from the sentence and compare to known range
            numbers = re.findall(r"(\d+(?:[.,]\d+)*(?:\.\d+)?)", sentence)
            for num_str in numbers:
                try:
                    num = float(num_str.replace(",", ""))
                    lo, hi = fact_data["range"]
                    if lo <= num <= hi:
                        return {
                            "status": "verified",
                            "confidence": 0.95,
                            "reason": f"Value matches known fact: {fact_data['value']}",
                            "source": "known_facts",
                        }
                    elif num > hi * 2 or num < lo * 0.5:
                        return {
                            "status": "suspicious",
                            "confidence": 0.3,
                            "reason": f"Value {num_str} conflicts with known fact: {fact_data['value']}",
                            "source": "known_facts",
                        }
                except ValueError:
                    continue

        return None

    # ── Core claim identification & analysis ─────────────

    def _split_sentences(self, text):
        """Split text into sentences."""
        sentences = re.split(r"(?<=[.!?])\s+", text)
        return [s.strip() for s in sentences if s.strip()]

    def _identify_claims(self, sentence):
        """Identify factual claims in a sentence."""
        claims = []
        claim_patterns = [
            (r"\b\d+(?:\.\d+)?%", "percentage"),
            (r"\b(?:19|20)\d{2}\b", "year"),
            (r"\$[\d,.]+\s*(?:million|billion|trillion)?", "monetary"),
            (r"\b\d+(?:,\d{3})+\b", "large_number"),
            (r"\b\d+(?:\.\d+)?\s*(?:million|billion|trillion|thousand)\b", "magnitude"),
            (r"(?:according to|based on|research shows|studies show|data indicates)", "attribution"),
            (r"(?:was (?:founded|invented|discovered|created|established) in)", "historical"),
            (r"(?:is the (?:largest|smallest|fastest|oldest|newest|first|last))", "superlative_claim"),
        ]

        for pattern, claim_type in claim_patterns:
            matches = re.findall(pattern, sentence, re.IGNORECASE)
            for match in matches:
                claims.append({"text": match, "type": claim_type, "sentence": sentence})

        return claims

    def _analyze_claim(self, claim, sentence):
        """Analyze a specific claim for potential hallucination."""
        analysis = {
            "claim": claim["text"],
            "type": claim["type"],
            "status": "verifiable",
            "confidence": 0.7,
            "reason": "",
        }

        if claim["type"] == "percentage":
            value = re.search(r"(\d+(?:\.\d+)?)", claim["text"])
            if value:
                num = float(value.group(1))
                if num > 100 or num < 0:
                    analysis["status"] = "suspicious"
                    analysis["confidence"] = 0.3
                    analysis["reason"] = f"Percentage value {num}% is out of valid range"
                elif num == 100 or num == 0:
                    analysis["confidence"] = 0.8
                elif num > 95:
                    # Very high percentages in claims are often exaggerated
                    analysis["status"] = "unverifiable"
                    analysis["confidence"] = 0.5
                    analysis["reason"] = f"Very high percentage ({num}%) — may be exaggerated"

        elif claim["type"] == "year":
            year = int(re.search(r"\d{4}", claim["text"]).group())
            if year > 2025:
                analysis["status"] = "suspicious"
                analysis["confidence"] = 0.2
                analysis["reason"] = f"Year {year} is in the future - potential fabrication"
            elif year < 1000:
                analysis["status"] = "unverifiable"
                analysis["confidence"] = 0.5
                analysis["reason"] = "Very old date - difficult to verify"

        elif claim["type"] == "attribution":
            vague_sources = ["research shows", "studies show", "experts say",
                             "scientists believe", "it is known", "data indicates",
                             "according to research", "according to experts"]
            for src in vague_sources:
                if src in sentence.lower():
                    analysis["status"] = "unverifiable"
                    analysis["confidence"] = 0.4
                    analysis["reason"] = "Vague attribution without specific source"
                    break

        elif claim["type"] == "superlative_claim":
            analysis["status"] = "unverifiable"
            analysis["confidence"] = 0.5
            analysis["reason"] = "Superlative claim requires verification"

        elif claim["type"] == "magnitude":
            # Very specific large numbers are suspect
            value = re.search(r"(\d+(?:\.\d+)?)", claim["text"])
            if value:
                num = float(value.group(1))
                decimals = claim["text"].split(".")
                if len(decimals) > 1 and len(decimals[1].split()[0]) > 2:
                    analysis["status"] = "unverifiable"
                    analysis["confidence"] = 0.45
                    analysis["reason"] = "Overly precise magnitude claim"

        return analysis

    def _check_citation_patterns(self, text, results):
        """Check for fake or suspicious citation patterns."""
        fake_citation_patterns = [
            r"(?:Journal of [A-Z][a-z]+ [A-Z][a-z]+, \d{4})",
            r"(?:\([A-Z][a-z]+(?:\s+(?:et al\.|& [A-Z][a-z]+)),?\s*\d{4}\))",
        ]
        for pattern in fake_citation_patterns:
            matches = re.findall(pattern, text)
            for match in matches:
                results["unverifiable_claims"] += 1
                results["issues"].append(f"Unverifiable citation: \"{match}\"")

    def _check_specificity_patterns(self, text, features, results):
        """Check for overly specific numbers that suggest fabrication."""
        very_specific = re.findall(r"\b\d{5,}\b", text)
        for num in very_specific:
            if len(num) > 8:
                results["suspicious_claims"] += 1
                results["issues"].append(f"Unusually specific number: {num}")

    def _check_temporal_claims(self, text, results):
        """Check for temporal inconsistencies."""
        past_definitive = [
            r"\b(?:has always been|was always|never was)\b",
        ]

        for p in past_definitive:
            matches = re.findall(p, text, re.IGNORECASE)
            for m in matches:
                results["issues"].append(f"Absolute historical claim: \"{m}\"")
                results["suspicious_claims"] += 1
