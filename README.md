<<<<<<< HEAD
# HalluciGuard — LLM Hallucination Detection System

> An in-depth technical reference covering architecture, algorithms, data flow, API contracts, and installation on macOS and Windows.

---

## Table of Contents

1. [What Is HalluciGuard?](#1-what-is-halluciguard)
2. [Architecture Overview](#2-architecture-overview)
3. [Project Structure](#3-project-structure)
4. [Installation](#4-installation)
   - [macOS](#macos)
   - [Windows](#windows)
5. [Running the Application](#5-running-the-application)
6. [Detection Pipeline — In Depth](#6-detection-pipeline--in-depth)
   - [Stage 1 — Text Preprocessing](#stage-1--text-preprocessing)
   - [Stage 2 — Feature Extraction](#stage-2--feature-extraction)
   - [Stage 3 — Context Consistency Check](#stage-3--context-consistency-check)
   - [Stage 4 — Factual Verification](#stage-4--factual-verification)
   - [Stage 5 — Logical Consistency Check](#stage-5--logical-consistency-check)
   - [Stage 6 — Repetition Detection](#stage-6--repetition-detection)
   - [Stage 7 — Confidence Scoring](#stage-7--confidence-scoring)
   - [Stage 8 — Hallucination Scoring](#stage-8--hallucination-scoring)
   - [Stage 9 — Report Generation](#stage-9--report-generation)
7. [Hallucination Fixer — In Depth](#7-hallucination-fixer--in-depth)
8. [Sentence-Level Annotation](#8-sentence-level-annotation)
9. [REST API Reference](#9-rest-api-reference)
10. [Frontend Architecture](#10-frontend-architecture)
11. [Data Storage](#11-data-storage)
12. [Test Suite](#12-test-suite)
13. [Configuration & Environment Variables](#13-configuration--environment-variables)
14. [Troubleshooting](#14-troubleshooting)
15. [Functional Requirements Coverage](#15-functional-requirements-coverage)

---

## 1. What Is HalluciGuard?

Large Language Models frequently generate responses that sound authoritative but contain fabricated facts, contradictions, impossible statistics, or logically incoherent claims — a phenomenon known as **hallucination**.

HalluciGuard is a full-stack web application that subjects any LLM response to a **9-stage analysis pipeline** — no heavy ML models required. Every stage runs independently using deterministic NLP algorithms (regex, TF-IDF, cosine similarity, n-gram analysis, known-fact databases, and optional Wikipedia API lookups). The pipeline produces:

- A **hallucination score** (0 – 1, where 1 = completely fabricated)
- A **reliability score** (inverse of hallucination)
- A **confidence score** (language quality assessment)
- A **severity level**: LOW → MODERATE → ELEVATED → HIGH → CRITICAL
- **Per-sentence annotations** (clean / warning / danger) with expandable issue detail
- **Auto-correction** of flagged sentences using local rules and optional LLM rewriting

---

## 2. Architecture Overview

```
Browser (HTML + CSS + JS)
        │
        │  HTTP (localhost:8080)
        ▼
┌──────────────────────────────────────┐
│         Flask REST API (server.py)   │
│                                      │
│  /api/analyze  /api/fix              │
│  /api/compare  /api/compare-models   │
│  /api/history  /api/health           │
└──────────────┬───────────────────────┘
               │  Python function calls
               ▼
┌──────────────────────────────────────┐
│     HallucinationDetectionPipeline   │
│           (analyzer/pipeline.py)     │
│                                      │
│  TextPreprocessor                    │
│  FeatureExtractor                    │
│  ContextChecker                      │
│  FactualVerifier ──────► Wikipedia   │
│  LogicalChecker                      │
│  RepetitionDetector                  │
│  ConfidenceScorer                    │
│  HallucinationScorer                 │
│  ReportGenerator                     │
└──────────────────────────────────────┘
               │
               │  (optional)
               ▼
         OpenAI API
```

**Technology choices:**
| Layer | Technology | Why |
|---|---|---|
| Backend | Python 3.8+, Flask 3.x | Simple HTTP server, minimal dependencies |
| Cross-origin | Flask-CORS | Browser → localhost requests |
| Frontend | Vanilla HTML/CSS/JS | No build step, zero framework lock-in |
| LLM calls | OpenAI SDK ≥ 1.0 | Optional; only needed for API mode |
| External facts | Wikipedia REST API | Free, no key required |
| Storage | JSON file | No database dependency |
| Tests | pytest | Standard Python testing |

---

## 3. Project Structure

```
Hallucination in LLM/
│
├── index.html                   # Single-page web UI
├── server.py                    # Flask REST API server
├── requirements.txt             # Python dependencies
├── test_pipeline.py             # Quick smoke test script
│
├── css/
│   └── style.css                # Full design system — light theme, responsive
│
├── js/
│   └── app.js                   # Frontend application (~930 lines)
│
├── analyzer/                    # All detection logic lives here
│   ├── __init__.py              # Exports pipeline + fixer
│   ├── pipeline.py              # Orchestrator — runs all 9 stages
│   ├── preprocessor.py          # Stage 1: cleaning & normalization
│   ├── feature_extractor.py     # Stage 2: linguistic feature extraction
│   ├── context_checker.py       # Stage 3: prompt-response alignment
│   ├── factual_verifier.py      # Stage 4: claim analysis + Wikipedia
│   ├── logical_checker.py       # Stage 5: contradiction detection
│   ├── repetition_detector.py   # Stage 6: n-gram & similarity
│   ├── confidence_scorer.py     # Stage 7: language quality
│   ├── hallucination_scorer.py  # Stage 8: final weighted score
│   ├── report_generator.py      # Stage 9: structured report
│   └── hallucination_fixer.py   # Auto-correction engine
│
├── data/
│   └── history.json             # Persisted analysis history (auto-created)
│
└── tests/                       # 121 unit + integration tests
    ├── test_preprocessor.py
    ├── test_feature_extractor.py
    ├── test_context_checker.py
    ├── test_factual_verifier.py
    ├── test_logical_checker.py
    ├── test_repetition_detector.py
    ├── test_confidence_scorer.py
    ├── test_hallucination_scorer.py
    ├── test_report_generator.py
    ├── test_pipeline_integration.py
    └── test_server.py
```

---

## 4. Installation

### Prerequisites

| Requirement | Minimum version | Check command |
|---|---|---|
| Python | 3.8 | `python --version` |
| pip | 21.x | `pip --version` |
| Internet | — | Needed for Wikipedia lookups and OpenAI |

---

### macOS

```bash
# 1. Clone or download the project
cd ~
# If you have git:
git clone <repo-url> "Hallucination in LLM"
cd "Hallucination in LLM"

# If downloaded as a zip, unzip and navigate into it.

# 2. Create a virtual environment
python3 -m venv .venv

# 3. Activate it
source .venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. (Optional) Set your OpenAI API key
export OPENAI_API_KEY="sk-..."

# 6. Start the server
python server.py

# 7. Open the app
# Navigate to http://localhost:8080 in Safari, Chrome, or Firefox
```

To deactivate the virtual environment later:
```bash
deactivate
```

---

### Windows

Open **Command Prompt** or **PowerShell** (not Git Bash for the venv activation step):

```cmd
:: 1. Navigate to the project folder
cd "C:\Path\To\Hallucination in LLM"

:: 2. Create a virtual environment
python -m venv .venv

:: 3. Activate it (Command Prompt)
.venv\Scripts\activate.bat

:: OR in PowerShell:
:: .venv\Scripts\Activate.ps1
:: (If PowerShell blocks it, run first: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned)

:: 4. Install dependencies
pip install -r requirements.txt

:: 5. (Optional) Set your OpenAI API key — Command Prompt
set OPENAI_API_KEY=sk-...

:: OR PowerShell:
:: $env:OPENAI_API_KEY = "sk-..."

:: 6. Start the server
python server.py

:: 7. Open the app
:: Navigate to http://localhost:8080 in any browser
```

**Windows firewall note:** Windows may show a firewall prompt the first time Flask binds to port 8080. Click "Allow" — this only affects your local machine.

**Python not found on Windows?**  
During Python installation, tick **"Add Python to PATH"**. If you missed this, re-run the installer and modify the installation to include it.

---

## 5. Running the Application

### Basic (no LLM)
```bash
# macOS / Linux
source .venv/bin/activate
python server.py
```
```cmd
:: Windows
.venv\Scripts\activate.bat
python server.py
```
Access at: **http://localhost:8080**

---

### With OpenAI API key (enables API mode)
```bash
# macOS / Linux
OPENAI_API_KEY="sk-..." python server.py
```
```cmd
:: Windows Command Prompt
set OPENAI_API_KEY=sk-...
python server.py
```

---

### Running Tests
```bash
python -m pytest tests/ -v
```
Expected: **121 passed**

---

## 6. Detection Pipeline — In Depth

All 9 stages are orchestrated by `HallucinationDetectionPipeline.analyze(prompt, response_text)` in [analyzer/pipeline.py](analyzer/pipeline.py). Each stage receives the output of the previous and adds its own result to the data flow.

```
prompt + response_text
        │
        ▼
[1] TextPreprocessor.preprocess()
        │  → cleaned text, sentences[], word counts
        ▼
[2] FeatureExtractor.extract()
        │  → 17 linguistic features (hedge ratio, entropy, named entities …)
        ▼
[3] ContextChecker.check()       ──► context_result  (score, issues)
[4] FactualVerifier.verify()     ──► factual_result  (score, claims, issues)
[5] LogicalChecker.check()       ──► logical_result  (score, issues)
[6] RepetitionDetector.detect()  ──► repetition_result (score, issues)
[7] ConfidenceScorer.score()     ──► confidence_result (score, sub-scores)
        │
        ▼
[8] HallucinationScorer.score()
        │  → weighted hallucination + reliability scores, severity
        ▼
[9] ReportGenerator.generate()
        │  → final report dict
        ▼
    _annotate_sentences()
        │  → per-sentence status + issues injected into report
        ▼
    Full analysis report returned to /api/analyze
```

---

### Stage 1 — Text Preprocessing
**File:** `analyzer/preprocessor.py` | **Class:** `TextPreprocessor`

**What it does:**
Cleans raw text to a consistent, analysis-ready form before any scoring begins.

**Step-by-step:**
1. **Control character removal** — strips Unicode ranges `\x00–\x08`, `\x0b`, `\x0c`, `\x0e–\x1f`, `\x7f–\x9f` using `re.sub`
2. **Whitespace normalization** — collapses runs of spaces/tabs to a single space, strips leading/trailing whitespace
3. **Unicode normalization** — `unicodedata.normalize("NFKD", text)` converts compatibility characters; smart quotes (`\u2018 \u2019 \u201c \u201d`) → straight quotes; em/en dashes (`\u2013 \u2014`) → `-`; ellipsis (`\u2026`) → `...`
4. **Sentence splitting** — regex `(?<=[.!?])\s+(?=[A-Z\"'])` splits on punctuation followed by whitespace and an uppercase letter or quote, preserving abbreviations like "U.S." and decimal numbers

**Output dict:**
```python
{
  "original": str,        # raw input
  "cleaned": str,         # after step 1–2
  "normalized": str,      # after step 3
  "sentences": [str, …],  # after step 4
  "word_count": int,
  "sentence_count": int
}
```

---

### Stage 2 — Feature Extraction
**File:** `analyzer/feature_extractor.py` | **Class:** `FeatureExtractor`

**What it does:**
Produces 17 numerical features that downstream checkers use as signals.

| Feature | How calculated |
|---|---|
| `word_count` | `len(text.split())` |
| `sentence_count` | from preprocessor |
| `avg_sentence_length` | word_count / sentence_count |
| `vocabulary_richness` | unique words / total words |
| `hedge_ratio` | count of 25 hedge words / total words |
| `certainty_ratio` | count of 17 certainty words / total words |
| `vague_ratio` | count of 15 vague words / total words |
| `numeric_claims` | count of patterns: `%`, years (`\b(19\|20)\d{2}\b`), `$`, thousands, millions/billions |
| `named_entities` | capitalized phrase sequences: `[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*` |
| `factual_claim_count` | sentences containing `(is\|was\|are\|has\|have\|had)` + factual keywords |
| `negation_count` | count of 17 negation words (not, never, no, …) |
| `superlative_count` | count of 13 superlatives (best, worst, most, …) |
| `word_frequencies` | `dict` of word → count (stop words excluded) |
| `sentence_lengths` | word count per sentence |
| `entropy` | Shannon entropy: `-Σ p(w) × log₂(p(w))` over word distribution |

**Hedge words (25):** maybe, perhaps, possibly, might, could, seems, appear, likely, probably, approximately, roughly, around, about, suggest, indicate, appear, tend, generally, often, sometimes, typically, usually, frequently, commonly, reportedly

**Certainty words (17):** definitely, certainly, absolutely, always, never, proven, confirmed, established, undeniable, unquestionable, guaranteed, certain, assured, indisputable, irrefutable, fact, factual

---

### Stage 3 — Context Consistency Check
**File:** `analyzer/context_checker.py` | **Class:** `ContextChecker`

**What it does:**
Measures whether the response actually addresses what was asked in the prompt. Score range: 0 (completely off-topic) → 1 (perfectly aligned).

**Five sub-checks, each scored 0–1, then averaged:**

**Sub-check 1 — Topic Relevance**
```
prompt_words  = tokenize(prompt)  minus 45 stop words
response_words = tokenize(response) minus 45 stop words
overlap = |prompt_words ∩ response_words|
score = overlap / max(len(prompt_words), 1)
```
Issue generated if score < 0.4.

**Sub-check 2 — Keyword Coverage**
```
top_keywords = top 10 words by frequency in prompt (stop words excluded)
covered = count of top_keywords that appear in response
score = covered / max(len(top_keywords), 1)
```
Issue generated if score < 0.3.

**Sub-check 3 — Semantic Similarity (TF-IDF Cosine)**
```
Build word-frequency vectors for prompt and response independently.
cosine_similarity = dot(v_prompt, v_response) / (|v_prompt| × |v_response|)
```
Where dot product and magnitudes use shared vocabulary. Issue generated if score < 0.2.

**Sub-check 4 — Scope Adherence**
```
relevant_words = response words that appear in prompt or top_keywords
score = min((relevant_words / max(total_response_words, 1)) × 3, 1.0)
```
Issue generated if score < 0.4.

**Sub-check 5 — Entity Alignment**
```
prompt_entities  = named entities extracted from prompt  (capitalized phrases regex)
response_text_lower = response.lower()
matched = [e for e in prompt_entities if e.lower() in response_text_lower]
score = matched / max(len(prompt_entities), 1)
```
Issue generated if score < 0.3 and prompt has ≥ 2 entities.

**Final score:** `mean([topic, keywords, semantic, scope, entity])`

---

### Stage 4 — Factual Verification
**File:** `analyzer/factual_verifier.py` | **Class:** `FactualVerifier`

**What it does:**
Extracts specific claims from the response text and classifies each as `verified`, `suspicious`, or `unverifiable`. Uses three sources: heuristic rules, a built-in known-facts database, and the Wikipedia API.

#### Claim Extraction (8 regex pattern types)
Each sentence in the response is analysed for:
1. **Percentage claims** — `\d+\.?\d*\s*%`
2. **Year-based claims** — `\b(19|20)\d{2}\b`
3. **Monetary claims** — `\$[\d,]+`
4. **Large magnitude claims** — numbers followed by thousand/million/billion/trillion
5. **Attribution claims** — "according to …", "studies show", "research found"
6. **Historical claims** — "was founded", "was created", "was born", "was invented"
7. **Superlative claims** — "the first", "the only", "the most", "the largest"
8. **Statistical claims** — "X% of …", "X out of Y"

#### Known Facts Database (14 entries)
Each entry specifies: `value`, `valid_range (tuple)`, `keywords (list)`.

| Fact | Value | Valid range |
|---|---|---|
| Speed of light | 299,792 km/s | (299700, 299900) |
| Age of Earth | 4.54 billion years | (4.4, 4.7) |
| Water boiling point | 100°C at sea level | (99, 101) |
| Pi | 3.14159… | (3.14, 3.15) |
| Earth–Moon distance | 384,400 km | (350000, 420000) |
| Earth–Sun distance | 149.6 million km | (147000000, 153000000) |
| Human chromosomes | 46 | (46, 46) |
| Absolute zero | −273.15°C | (−274, −273) |
| Gravity (Earth) | 9.81 m/s² | (9.7, 9.9) |
| Light year | 9.46 × 10¹² km | (9e12, 1e13) |
| World population | ~8 billion | (7.5e9, 8.5e9) |
| DNA bases | 4 | (4, 4) |
| Speed of sound | 343 m/s | (340, 346) |
| Planck constant | 6.626 × 10⁻³⁴ | (6.6e-34, 6.7e-34) |

If a claim's numeric value falls outside a known fact's valid range, it is flagged as `suspicious`.

#### Wikipedia Cross-Reference
For each extracted claim:
1. **REST API** — `GET https://en.wikipedia.org/api/rest_v1/page/summary/{term}` (timeout: 5s)
2. **Fallback Search API** — `GET https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch={term}` if the direct lookup 404s
3. Results are cached in-memory per session (`_wiki_cache` dict) to avoid duplicate requests
4. If Wikipedia text contradicts the claim's numeric value or key terms, the claim is flagged `suspicious`; if Wikipedia confirms it, the claim is marked `verified`

#### Scoring Formula
```
suspicious_ratio   = suspicious_claims / max(total_claims, 1)
unverifiable_ratio = unverifiable_claims / max(total_claims, 1)
verified_bonus     = verified_claims / max(total_claims, 1) × 0.1

score = 1.0 - (suspicious_ratio × 0.6) - (unverifiable_ratio × 0.2) + verified_bonus
score = max(0.0, min(1.0, score))
```

#### Heuristic Checks (always run regardless of Wikipedia)
- Percentage > 100%: immediately `suspicious`
- Year > 2025 stated as past fact: `suspicious`
- Attribution without specific source ("according to research", "studies show"): `unverifiable`
- Contradictory superlatives in the same response: `suspicious`

---

### Stage 5 — Logical Consistency Check
**File:** `analyzer/logical_checker.py` | **Class:** `LogicalChecker`

**What it does:**  
Detects internal contradictions, timeline errors, number conflicts, and weak causal reasoning within the response itself. Score: 0 (incoherent) → 1 (fully consistent).

**Five sub-checks, averaged:**

**Sub-check 1 — Antonym Contradiction Detection**  
For every pair of sentences, the checker looks for antonym pairs appearing in context:

22 antonym pairs used: increase/decrease, rise/fall, grow/shrink, more/less, higher/lower, better/worse, faster/slower, larger/smaller, stronger/weaker, positive/negative, true/false, always/never, all/none, before/after, above/below, possible/impossible, agree/disagree, include/exclude, allow/prevent, support/oppose, success/failure, advantage/disadvantage

```
For sentences A and B:
  extract content_words_A, content_words_B (non-stop words)
  if |content_words_A ∩ content_words_B| >= 2:          # same topic
    for each (word_a, word_b) in ANTONYM_PAIRS:
      if word_a in A and word_b in B → contradiction
      if word_b in A and word_a in B → contradiction
```

Also checks negation-based contradiction:
```
overlap = |words_A ∩ words_B| / min(len(words_A), len(words_B))
if overlap > 0.7:   # very similar sentences
  if one contains negation word and other doesn't → contradiction
```

**Sub-check 2 — Negation Consistency**  
Builds a per-topic tracker: for each paragraph/section, does the text affirm or deny the same subject? Conflicting affirm/deny pairs for the same topic → issue.

**Sub-check 3 — Numerical Consistency**  
Extract all `(context, number)` pairs from the response. If two numbers share the same surrounding context and differ by more than 50% relative variance → flagged as inconsistency.

**Sub-check 4 — Temporal Consistency**  
```
For each sentence:
  extract years using \b(1[0-9]{3}|2[0-9]{3})\b
  detect tense (past: was/were/had; future: will/would/shall)
  
  if year > 2024 and tense == PAST → suspicious
  if year < 1900 and tense == FUTURE → suspicious
  if year_A > year_B and sentence_A comes before sentence_B
     but sentence_A says "later" → temporal inversion
```

**Sub-check 5 — Causal Logic Validation**  
Sentences containing causal markers (`because`, `therefore`, `thus`, `hence`, `so`, `consequently`, `as a result`, `due to`, `since`, `leading to`, `causes`, `caused by`) are split on the marker. Both sides (cause clause and effect clause) should have ≥ 4 words. Short/empty clauses → weak causal logic issue.

---

### Stage 6 — Repetition Detection
**File:** `analyzer/repetition_detector.py` | **Class:** `RepetitionDetector`

**What it does:**  
Identifies LLM "padding" behavior — repeated phrases, near-duplicate sentences, and structural echo patterns. Score: 0 (very repetitive) → 1 (no redundancy).

**Four sub-checks, averaged:**

**Sub-check 1 — N-gram Repetition**  
```
For n in [3, 4, 5, 6]:
  generate all n-grams from the full response text
  count frequency of each n-gram
  flag any n-gram with count > 2 as repeated
score = 1.0 - min(flagged_ngrams / max(total_ngrams, 1) × 10, 1.0)
```

**Sub-check 2 — Sentence Similarity (Cosine)**  
For every pair of sentences `(i, j)`:
```
v_i = word frequency vector for sentence i
v_j = word frequency vector for sentence j
similarity = cosine(v_i, v_j) = dot(v_i, v_j) / (|v_i| × |v_j|)

similarity > 0.85 → near-duplicate (issue: HIGH severity)
similarity > 0.70 → very similar  (issue: LOW severity)
```
Score penalizes by proportion of duplicate pairs.

**Sub-check 3 — Phrase Repetition**  
```
Extract all multi-word phrases of length 3–8 words
Count occurrences of each phrase across the full response
Flag phrases repeated ≥ 3 times
```

**Sub-check 4 — Structural Repetition**  
```
For each sentence, extract its first 3 tokens as a "structural pattern"
Count how many sentences share the same pattern
If count > 2 → structural echo (e.g., every sentence starting with "This is a...")
```

---

### Stage 7 — Confidence Scoring
**File:** `analyzer/confidence_scorer.py` | **Class:** `ConfidenceScorer`

**What it does:**  
Evaluates the *language quality* of the response — how certain, specific, and complete it is. This is independent of factual accuracy; a response can be confidently wrong. Score: 0 (very uncertain/vague) → 1 (confident and specific).

**Four sub-scores with weights:**

| Sub-score | Weight | Key logic |
|---|---|---|
| Language Confidence | 0.30 | Hedge vs certainty ratio + weak phrases |
| Specificity | 0.25 | Numeric claims, entities, vague word penalty |
| Internal Consistency | 0.25 | Vocabulary richness + Shannon entropy |
| Completeness | 0.20 | Sentence count, word count, proper ending |

**Language Confidence detail:**
```
if certainty_ratio > 0.05: base = 0.5   # overconfident
elif hedge_ratio > 0.08:   base = 0.4   # very uncertain
elif hedge_ratio > 0.03:   base = 0.7   # slightly hedged
else:                       base = 0.8   # normal

weak_phrases = ["i think", "i believe", "it seems", "probably",
                "perhaps", "might be", "could be", "not sure", "not certain"]
base -= 0.05 × count(weak_phrases in text)
```

**Specificity detail:**
```
base = 0.5
if word_count > 50:  base += 0.1
if word_count > 150: base += 0.1
base += min(numeric_claims × 0.05, 0.15)
base += min(named_entities × 0.03, 0.15)
base -= vague_word_count × 0.03
```

**Final score:** `(lang × 0.30) + (spec × 0.25) + (consist × 0.25) + (complete × 0.20)`

---

### Stage 8 — Hallucination Scoring
**File:** `analyzer/hallucination_scorer.py` | **Class:** `HallucinationScorer`

**What it does:**  
Combines all five check results into a single weighted hallucination score.

**Weight table:**

| Component | Weight | Rationale |
|---|---|---|
| Factual Verification | 0.30 | Most direct measure of fabricated content |
| Context Consistency | 0.25 | Off-topic = likely hallucinated |
| Logical Consistency | 0.20 | Contradictions signal fabrication |
| Confidence | 0.15 | Overconfidence without facts is a red flag |
| Repetition | 0.10 | Padding/looping is a hallucination signal |

**Formula:**
```
reliability = (context   × 0.25 +
               factual   × 0.30 +
               logical   × 0.20 +
               repetition× 0.10 +
               confidence× 0.15)

hallucination_score = 1.0 - reliability
```

**Severity mapping:**

| Hallucination score | Severity | Meaning |
|---|---|---|
| < 0.20 | LOW | Highly reliable response |
| 0.20 – 0.39 | MODERATE | Mostly reliable, minor issues |
| 0.40 – 0.59 | ELEVATED | Significant hallucination risk |
| 0.60 – 0.79 | HIGH | Major reliability concerns |
| ≥ 0.80 | CRITICAL | Likely fabricated |

---

### Stage 9 — Report Generation
**File:** `analyzer/report_generator.py` | **Class:** `ReportGenerator`

**What it does:**  
Assembles a single structured dict from all stage results, adding priority-ranked recommendations.

**Report structure:**
```python
{
  "metadata": {
    "timestamp": "ISO 8601",
    "prompt_length": int,
    "response_length": int,
    "word_count": int,
    "sentence_count": int
  },
  "prompt": str,
  "response": str,
  "scores": {
    "reliability_score": float,   # 0–1
    "hallucination_score": float, # 0–1
    "confidence_score": float,    # 0–1
    "severity": str               # LOW | MODERATE | ELEVATED | HIGH | CRITICAL
  },
  "summary": str,    # human-readable one-paragraph assessment
  "analysis_details": {
    "context":    { "score": float, "details": {…}, "issues": […] },
    "factual":    { "score": float, "claims": […], "issues": […] },
    "logical":    { "score": float, "details": {…}, "issues": […] },
    "repetition": { "score": float, "details": {…}, "issues": […] },
    "confidence": { "score": float, "sub_scores": {…} }
  },
  "all_issues": [ { "type": str, "severity": str, "message": str }, … ],
  "issue_count": int,
  "features": {…},        # all 17 extracted features
  "recommendations": [
    { "priority": "HIGH|MEDIUM|LOW", "message": str }
  ],
  "annotated_response": [ … ]  # added after Stage 9 by pipeline._annotate_sentences()
}
```

**Recommendation logic:**
- hallucination > 0.5 → HIGH priority: verify all factual claims
- context score < 0.5 → MEDIUM: consider rephrasing the prompt
- suspicious_claims > 0 → HIGH: cross-check against authoritative sources
- unverifiable_claims > 2 → MEDIUM: request sources/references
- logical score < 0.6 → MEDIUM: contradictions detected
- nothing flagged → LOW: response is generally reliable

---

## 7. Hallucination Fixer — In Depth

**File:** `analyzer/hallucination_fixer.py` | **Class:** `HallucinationFixer`

After analysis, users can click **"Fix Hallucinations"** to auto-correct flagged sentences. The fixer runs in two phases:

### Phase 1 — Local Rules (no API key required)

The fixer inspects each sentence's `issues[]` array and applies the first matching rule:

| Rule | Trigger | Action |
|---|---|---|
| Impossible percentage | issue message contains "exceed 100%" | Remove sentence |
| Future year as fact | issue message contains "future year" | Remove sentence |
| Contradictory superlative | issue message contains "contradictory superlative" | Remove sentence |
| Known fact conflict | issue message contains "known fact" | Remove sentence |
| Vague attribution | "According to research", "Studies show", "Research suggests" | Replace with hedged phrasing |
| Absolute claim | "has always been", "is always", "will always be" | Soften to "is widely considered" |
| Absolute claim | "has never", "have never" | Soften to "has rarely", "has seldom" |

Each applied rule generates a step trail for transparency:
```
Detection → What issue was found
Strategy  → Which rule was selected
Action    → What change was made
```

### Phase 2 — LLM Rewrite (requires OpenAI API key)

If Phase 1 rules don't apply and an API key is available:

1. Groups all remaining flagged sentences
2. Constructs a detailed system prompt:
   ```
   You are a factual accuracy editor. Rewrite each sentence to be accurate,
   removing or softening fabricated claims. Use format "SENTENCE N: <text>"
   or "SENTENCE N: [REMOVE]" for completely fabricated content.
   ```
3. Submits to `chat.completions.create(model, messages, max_tokens=2000, temperature=0.3)`
4. Parses the response to extract per-sentence rewrites
5. Marks each sentence's method as `llm_rewrite` or `llm_removal`

### Output structure per sentence
```python
{
  "index": int,
  "original": str,
  "corrected": str,        # final text after fix
  "action": str,           # kept | corrected | removed | rewritten | flagged
  "reason": str,           # human-readable explanation
  "method": str,           # no_action | local_pattern | local_removal |
                           # llm_rewrite | llm_removal | needs_review
  "method_label": str,     # display-friendly label
  "steps": [               # transparency trail
    { "type": "detection", "label": str, "detail": str },
    { "type": "strategy",  "label": str, "detail": str },
    { "type": "action",    "label": str, "detail": str }
  ]
}
```

---

## 8. Sentence-Level Annotation

After report generation, `pipeline._annotate_sentences()` walks every sentence and assigns a `status`:

```
status = "clean"    → no issues found
status = "warning"  → low-severity issues (vague attribution, absolute claims)
status = "danger"   → high-severity issues (impossible %, known fact conflict, Wikipedia contradiction)
```

Per-sentence fields:
```python
{
  "index": int,
  "text": str,
  "status": "clean" | "warning" | "danger",
  "checks": {
    "factual":    "pass" | "warn" | "fail" | "verified",
    "logical":    "pass" | "warn" | "fail",
    "repetition": "pass" | "warn" | "fail"
  },
  "issues": [ { "type": str, "severity": str, "message": str } ]
}
```

The frontend renders these as color-coded sentence blocks:
- Green left border = clean
- Amber left border = warning
- Red left border = danger

Clicking a sentence expands its per-check badge list and issue messages.

---

## 9. REST API Reference

All endpoints return JSON. Server runs on `http://localhost:8080`.

---

### `POST /api/analyze`
Analyze a response for hallucinations.

**Request body:**
```json
{
  "prompt":   "string (required)",
  "response": "string (optional — if omitted, model is called via API)",
  "api_key":  "string (optional — falls back to OPENAI_API_KEY env var)",
  "model":    "string (optional, default: gpt-3.5-turbo)"
}
```

**Response (200):** Full analysis report (see Stage 9 structure above), plus `analysis_id` (UUID).

**Error (400):**
```json
{ "error": "Prompt is required" }
{ "error": "No response provided and no API key available" }
```

---

### `POST /api/fix`
Auto-correct flagged sentences.

**Request body:**
```json
{
  "annotated_response": [ … ],   // from /api/analyze response
  "prompt":   "string (optional)",
  "api_key":  "string (optional)",
  "model":    "string (optional, default: gpt-3.5-turbo)"
}
```

**Response (200):**
```json
{
  "corrections": [ … ],    // per-sentence fix objects
  "corrected_text": "str", // full corrected response
  "stats": {
    "kept": int, "corrected": int,
    "rewritten": int, "removed": int, "flagged": int
  },
  "used_llm": bool
}
```

---

### `POST /api/compare`
Compare multiple responses to the same prompt.

**Request body:**
```json
{
  "prompt": "string",
  "responses": [
    "response text 1",
    { "text": "response text 2", "model": "GPT-4" }
  ]
}
```

**Response (200):**
```json
{
  "results": [
    {
      "rank": 1,
      "model": "Response 1",
      "reliability_score": 0.87,
      "hallucination_score": 0.13,
      "confidence_score": 0.79,
      "severity": "LOW",
      "preview": "First 200 chars…",
      "issue_count": 2
    }
  ],
  "recommendation": "Response 1 is the most reliable …",
  "best_index": 0
}
```

---

### `POST /api/compare-models`
Call multiple LLM models on the same prompt and compare their responses.

**Request body:**
```json
{
  "prompt":  "string",
  "api_key": "string",
  "models":  ["gpt-3.5-turbo", "gpt-4", "gpt-4-turbo"]
}
```

**Response (200):** Same shape as `/api/compare` with model names as labels.

---

### `GET /api/history`
Returns the last 100 analyses, sorted newest first.

**Response (200):**
```json
[
  {
    "id": "uuid",
    "timestamp": "2026-03-11T16:00:00",
    "prompt": "string",
    "response": "string",
    "scores": { "reliability_score": 0.82, "severity": "LOW", … },
    "issue_count": 3,
    "summary": "string"
  }
]
```

---

### `DELETE /api/history` / `DELETE /api/history/<id>`
Clear all history or a specific entry. Returns `{ "success": true }`.

---

### `GET /api/health`
```json
{ "status": "ok", "timestamp": "ISO 8601" }
```

---

## 10. Frontend Architecture

**Files:** `index.html`, `css/style.css`, `js/app.js`  
**Framework:** None — pure HTML5, CSS3, Vanilla JavaScript (ES6+)

### app.js structure

```
app.js
├── config {}              — persisted to localStorage (server URL, API key, model)
├── dom {}                 — 50+ cached DOM references (querySelector once)
├── currentReport         — holds the last full API response
│
├── init()                 — binds all events, loads settings, loads history
├── setMode(mode)          — toggle manual / API mode UI
│
├── runAnalysis()          — POST /api/analyze → displayResults()
├── displayResults(report) — populate all UI sections
│   ├── animateScoreRing() — SVG stroke-dashoffset animation
│   ├── displayAnnotatedResponse() — sentence-level color blocks
│   ├── displayIssues()    — issues list
│   └── displayRecommendations()
│
├── fixHallucinations()    — POST /api/fix → displayFixResults()
├── displayFixResults()    — diff view + methodology steps
│
├── runComparison()        — POST /api/compare
├── runAutoModelComparison()— POST /api/compare-models
│
├── loadHistory()          — GET /api/history → render panel
├── downloadReport()       — generate JSON blob download
│
├── showToast(msg, type)   — transient notification (success/error/info)
├── getScoreColor(score)   — green/amber/red CSS variable
└── getScoreGradient(score)— gradient based on score
```

### Score ring animation
Score rings use SVG `stroke-dasharray` / `stroke-dashoffset`:
```js
const circumference = 2 * Math.PI * 52;  // radius = 52
ring.style.strokeDasharray = circumference;
ring.style.strokeDashoffset = circumference * (1 - score);
```
The transition is defined in CSS: `transition: stroke-dashoffset 1.5s cubic-bezier(0.4, 0, 0.2, 1)`.

### Keyboard shortcuts
- `Ctrl+Enter` / `Cmd+Enter` — Run analysis
- `Escape` — Close open modal or panel

### localStorage keys
| Key | Value |
|---|---|
| `hg_server` | Server URL (default: `http://localhost:8080`) |
| `hg_apiKey` | OpenAI API key |
| `hg_model` | Selected model name |

---

## 11. Data Storage

Analysis history is stored in `data/history.json` (auto-created on first run).

- **Format:** JSON array, 2-space indented, UTF-8 encoded
- **Max entries:** 100 (oldest entries automatically discarded)
- **Datetime handling:** Python `datetime` objects serialised using `default=str` in `json.dump`
- **Path handling:** Uses `pathlib.Path(__file__).parent / "data" / "history.json"` — this is fully cross-platform (no hardcoded `/` or `\`)

To reset history: either call `DELETE /api/history` or delete the file manually.

---

## 12. Test Suite

**11 test files, 121 tests, all passing.**

```
tests/
├── test_preprocessor.py          13 tests  — cleaning, normalization, sentence splitting
├── test_feature_extractor.py     12 tests  — feature counts, entropy, entity detection
├── test_context_checker.py       11 tests  — relevance, keyword coverage, cosine similarity
├── test_factual_verifier.py      14 tests  — claim extraction, known facts, heuristics
├── test_logical_checker.py       13 tests  — antonym pairs, negation, temporal checks
├── test_repetition_detector.py   12 tests  — n-gram, sentence similarity, structural echo
├── test_confidence_scorer.py     11 tests  — hedge/certainty ratios, specificity, completeness
├── test_hallucination_scorer.py  10 tests  — weighted scoring, severity levels
├── test_report_generator.py      10 tests  — report structure, recommendation logic
├── test_pipeline_integration.py   7 tests  — end-to-end: full report, score ranges, edge cases
└── test_server.py                 8 tests  — Flask routes, 400/404 handling, history CRUD
```

Run all tests:
```bash
python -m pytest tests/ -v
```

Run a specific module:
```bash
python -m pytest tests/test_factual_verifier.py -v
```

Run with coverage (requires `pytest-cov`):
```bash
pip install pytest-cov
python -m pytest tests/ --cov=analyzer --cov-report=term-missing
```

---

## 13. Configuration & Environment Variables

| Variable | Required | Default | Purpose |
|---|---|---|---|
| `OPENAI_API_KEY` | No | `""` | Enables API mode (LLM call + fix rewrite) |

No other environment variables are required.

**Setting on macOS / Linux (session):**
```bash
export OPENAI_API_KEY="sk-..."
```

**Setting on Windows Command Prompt (session):**
```cmd
set OPENAI_API_KEY=sk-...
```

**Setting on Windows PowerShell (session):**
```powershell
$env:OPENAI_API_KEY = "sk-..."
```

**Setting permanently on macOS (add to `~/.zshrc` or `~/.bash_profile`):**
```bash
echo 'export OPENAI_API_KEY="sk-..."' >> ~/.zshrc
source ~/.zshrc
```

**Setting permanently on Windows (System Properties → Environment Variables):**
1. Search "Environment Variables" in Start Menu
2. Under User Variables, click New
3. Name: `OPENAI_API_KEY`, Value: `sk-...`

You can also enter the API key directly in the app's Settings modal without setting an environment variable.

---

## 14. Troubleshooting

**Port 8080 already in use**
```bash
# macOS / Linux — find and kill the process
lsof -ti:8080 | xargs kill -9
python server.py

# Windows
netstat -ano | findstr :8080
taskkill /PID <PID> /F
python server.py
```

**`ModuleNotFoundError: No module named 'flask'`**  
Virtual environment is not activated. Run `source .venv/bin/activate` (macOS) or `.venv\Scripts\activate.bat` (Windows) first.

**`ModuleNotFoundError: No module named 'openai'`**  
```bash
pip install openai>=1.0.0
```

**Wikipedia lookups return nothing**  
Wikipedia API requires internet access. If you're offline, the factual verifier falls back to heuristics only — no error is raised.

**Analysis returns 400 "No response provided"**  
In Manual mode, the Response textarea must not be empty. In API mode, a valid OpenAI API key is required.

**Windows: `python` command not found**  
Try `py` instead of `python`, or ensure Python was added to PATH during installation.

**PowerShell ExecutionPolicy error when activating venv**  
```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

---

## 15. Functional Requirements Coverage

| FR | Requirement | Implementation |
|---|---|---|
| FR1 | User prompt input | Prompt textarea in web UI |
| FR2 | LLM integration | `call_llm()` in server.py — OpenAI SDK |
| FR3 | Response capture | Captured directly or returned from LLM call |
| FR4 | Text preprocessing | `analyzer/preprocessor.py` — 4-step normalization |
| FR5 | Feature extraction | `analyzer/feature_extractor.py` — 17 features |
| FR6 | Detection pipeline | `analyzer/pipeline.py` — orchestrates all 9 stages |
| FR7 | Context consistency | `analyzer/context_checker.py` — 5 sub-checks |
| FR8 | Factual verification | `analyzer/factual_verifier.py` — 14 known facts + Wikipedia |
| FR9 | Logical consistency | `analyzer/logical_checker.py` — 5 sub-checks, 22 antonym pairs |
| FR10 | Repetition detection | `analyzer/repetition_detector.py` — n-gram + cosine similarity |
| FR11 | Confidence scoring | `analyzer/confidence_scorer.py` — 4 weighted sub-scores |
| FR12 | Multi-check analysis | All 5 checks combined in `hallucination_scorer.py` |
| FR13 | Hallucination score | Weighted composite — formula in Stage 8 above |
| FR14 | Reliability score | `1.0 - hallucination_score` |
| FR15 | Issue identification | Issues list aggregated from all 5 checks |
| FR16 | Report generation | `analyzer/report_generator.py` — full structured dict |
| FR17 | Result display | Web dashboard — score rings, severity banner, analysis cards |
| FR18 | Analysis history | JSON file storage + history sidebar panel |
| FR19 | Model comparison | `/api/compare` (manual) + `/api/compare-models` (auto) |
| FR20 | Error handling | Try/catch throughout backend; toast notifications in frontend |

### 1. Install Dependencies
```bash
cd "Hallucination in LLM"
pip install -r requirements.txt
```

### 2. Start the Server
```bash
python server.py
```

### 3. Open the App
Navigate to **http://localhost:5000** in your browser.

### 4. Analyze a Response
- Enter a prompt and the LLM's response (or connect your OpenAI API key)
- Click **"Analyze for Hallucinations"**
- View the detailed reliability report

## Features

- **Manual Mode**: Paste any LLM response for analysis
- **API Mode**: Connect your OpenAI API key to generate and analyze in one step
- **Compare Mode**: Compare multiple LLM responses side-by-side (FR19)
- **History**: All analyses are stored for future reference (FR18)
- **Downloadable Reports**: Export detailed JSON reports (FR16)
- **Demo Data**: Built-in demo with a hallucination-heavy response

## Project Structure

```
├── index.html                  # Main web interface
├── css/style.css               # Styling (dark theme)
├── js/app.js                   # Frontend application logic
├── server.py                   # Flask API server
├── requirements.txt            # Python dependencies
├── analyzer/
│   ├── __init__.py             # Package init
│   ├── pipeline.py             # Main detection pipeline (FR6)
│   ├── preprocessor.py         # Text cleaning & normalization (FR4)
│   ├── feature_extractor.py    # Linguistic feature extraction (FR5)
│   ├── context_checker.py      # Prompt-response consistency (FR7)
│   ├── factual_verifier.py     # Factual claim verification (FR8)
│   ├── logical_checker.py      # Contradiction detection (FR9)
│   ├── repetition_detector.py  # Redundancy analysis (FR10)
│   ├── confidence_scorer.py    # Language confidence (FR11)
│   ├── hallucination_scorer.py # Final scoring (FR13, FR14)
│   └── report_generator.py     # Report generation (FR16)
└── data/
    └── history.json            # Analysis history storage (FR18)
```

## Functional Requirements Coverage

| FR | Description | Implementation |
|----|-------------|---------------|
| FR1 | User Prompt Input | Text input in web UI |
| FR2 | LLM Integration | OpenAI API integration |
| FR3 | Response Capture | Captured and sent to pipeline |
| FR4 | Response Preprocessing | `preprocessor.py` — cleaning, normalization |
| FR5 | Feature Extraction | `feature_extractor.py` — 18+ features |
| FR6 | Detection Pipeline | `pipeline.py` — orchestrates all checks |
| FR7 | Context Consistency | `context_checker.py` — 5 sub-checks |
| FR8 | Factual Verification | `factual_verifier.py` — claim analysis |
| FR9 | Logical Consistency | `logical_checker.py` — contradiction detection |
| FR10 | Repetition Detection | `repetition_detector.py` — n-gram & similarity |
| FR11 | Confidence Score | `confidence_scorer.py` — language markers |
| FR12 | Multi-Check Analyzer | Combined in `hallucination_scorer.py` |
| FR13 | Hallucination Scoring | Weighted composite score |
| FR14 | Reliability Score | Inverse of hallucination score |
| FR15 | Issue Identification | Issues collected from all checks |
| FR16 | Report Generation | `report_generator.py` — full report |
| FR17 | Result Display | Web UI dashboard with scores & charts |
| FR18 | Analysis History | JSON file storage + History panel |
| FR19 | Model Evaluation | Compare mode for multiple responses |
| FR20 | Error Handling | Try/catch throughout, toast notifications |

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/analyze` | Analyze a response for hallucinations |
| GET | `/api/history` | Get analysis history |
| DELETE | `/api/history` | Clear all history |
| DELETE | `/api/history/:id` | Delete a specific entry |
| POST | `/api/compare` | Compare multiple responses |
| GET | `/api/health` | Health check |

## Technologies

- **Frontend**: HTML5, CSS3 (custom dark theme), Vanilla JavaScript
- **Backend**: Python, Flask, Flask-CORS
- **Analysis**: Custom NLP pipeline (no heavy ML dependencies)
- **LLM Integration**: OpenAI API (optional)
=======
# Detecting-and-Mitigating-False-Outputs-in-LLMs
>>>>>>> d1947dbcec12827ca3572dbda0921f17e3f600fc
