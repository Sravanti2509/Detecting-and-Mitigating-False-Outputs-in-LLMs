/**
 * HalluciGuard — Frontend Application Logic
 * LLM Hallucination Detection System
 */

(function () {
    "use strict";

    // ═══════════════ CONFIGURATION ═══════════════
    const DEFAULT_SERVER = "http://localhost:8080";
    let config = {
        serverUrl: localStorage.getItem("hg_server") || DEFAULT_SERVER,
        apiKey: localStorage.getItem("hg_apiKey") || "",
        model: localStorage.getItem("hg_model") || "gpt-3.5-turbo",
    };

    // ═══════════════ DOM REFERENCES ═══════════════
    const $ = (sel) => document.querySelector(sel);
    const $$ = (sel) => document.querySelectorAll(sel);

    const dom = {
        // Input
        promptInput: $("#promptInput"),
        responseInput: $("#responseInput"),
        responseInputGroup: $("#responseInputGroup"),
        apiKeyInput: $("#apiKeyInput"),
        apiKeyGroup: $("#apiKeyGroup"),
        modelSelect: $("#modelSelect"),
        modeManual: $("#modeManual"),
        modeApi: $("#modeApi"),
        btnAnalyze: $("#btnAnalyze"),
        btnClear: $("#btnClear"),
        btnDemo: $("#btnDemo"),

        // Sections
        heroSection: $("#heroSection"),
        inputSection: $("#inputSection"),
        loadingSection: $("#loadingSection"),
        resultsSection: $("#resultsSection"),
        howItWorks: $("#howItWorks"),

        // Scores
        reliabilityScore: $("#reliabilityScore"),
        reliabilityRing: $("#reliabilityRing"),
        hallucinationScore: $("#hallucinationScore"),
        hallucinationRing: $("#hallucinationRing"),
        confidenceScore: $("#confidenceScore"),
        confidenceRing: $("#confidenceRing"),
        severityBanner: $("#severityBanner"),
        severityIcon: $("#severityIcon"),
        severityLevel: $("#severityLevel"),
        severitySummary: $("#severitySummary"),

        // Analysis cards
        contextScore: $("#contextScore"),
        contextBar: $("#contextBar"),
        contextDetails: $("#contextDetails"),
        factualScore: $("#factualScore"),
        factualBar: $("#factualBar"),
        factualDetails: $("#factualDetails"),
        logicalScore: $("#logicalScore"),
        logicalBar: $("#logicalBar"),
        logicalDetails: $("#logicalDetails"),
        repetitionScore: $("#repetitionScore"),
        repetitionBar: $("#repetitionBar"),
        repetitionDetails: $("#repetitionDetails"),

        // Issues & Recommendations
        issueCount: $("#issueCount"),
        issuesList: $("#issuesList"),
        recommendationsList: $("#recommendationsList"),

        // Metadata
        metadataContent: $("#metadataContent"),
        btnToggleMetadata: $("#btnToggleMetadata"),

        // Actions
        btnNewAnalysis: $("#btnNewAnalysis"),
        btnDownloadReport: $("#btnDownloadReport"),

        // History
        btnHistory: $("#btnHistory"),
        historyPanel: $("#historyPanel"),
        historyList: $("#historyList"),
        btnCloseHistory: $("#btnCloseHistory"),
        btnClearHistory: $("#btnClearHistory"),

        // Compare
        btnCompare: $("#btnCompare"),
        compareModal: $("#compareModal"),
        btnCloseCompare: $("#btnCloseCompare"),
        comparePrompt: $("#comparePrompt"),
        compareResponses: $("#compareResponses"),
        btnAddResponse: $("#btnAddResponse"),
        btnRunCompare: $("#btnRunCompare"),
        compareResults: $("#compareResults"),        compareManualMode: $("#compareManualMode"),
        compareAutoMode: $("#compareAutoMode"),
        compareManualSection: $("#compareManualSection"),
        compareAutoSection: $("#compareAutoSection"),
        autoComparePrompt: $("#autoComparePrompt"),
        autoCompareApiKey: $("#autoCompareApiKey"),
        modelCheckboxes: $("#modelCheckboxes"),
        btnRunAutoCompare: $("#btnRunAutoCompare"),
        // Settings
        btnSettings: $("#btnSettings"),
        settingsModal: $("#settingsModal"),
        btnCloseSettings: $("#btnCloseSettings"),
        settingsApiKey: $("#settingsApiKey"),
        settingsModel: $("#settingsModel"),
        settingsServer: $("#settingsServer"),
        btnSaveSettings: $("#btnSaveSettings"),

        // Response Breakdown
        responseBreakdown: $("#responseBreakdown"),
        breakdownStats: $("#breakdownStats"),
        annotatedResponse: $("#annotatedResponse"),

        // Fix Hallucinations
        fixSection: $("#fixSection"),
        fixMethodology: $("#fixMethodology"),
        fixStats: $("#fixStats"),
        fixDiff: $("#fixDiff"),
        correctedFullText: $("#correctedFullText"),
        btnCopyCorrected: $("#btnCopyCorrected"),
        btnFixHallucinations: $("#btnFixHallucinations"),
        btnToggleSteps: $("#btnToggleSteps"),

        // Toast
        toastContainer: $("#toastContainer"),
    };

    let currentReport = null;
    let responseCounter = 2;

    // ═══════════════ DEMO DATA ═══════════════
    const DEMO_PROMPT = `What is the history of the Python programming language and who created it?`;

    const DEMO_RESPONSE = `Python was created by Guido van Rossum and was first released in 1991. It was conceived in the late 1980s as a successor to the ABC language. Guido van Rossum began working on Python in December 1989 at Centrum Wiskunde & Informatica (CWI) in the Netherlands.

Python 2.0 was released on October 16, 2000, and introduced features like list comprehensions and a garbage collection system. Python 3.0, a major backwards-incompatible release, was released on December 3, 2008.

According to research, Python has always been the most popular programming language since its creation. Studies show that 97.3% of all developers worldwide use Python as their primary language. The language was originally designed for operating system administration at Google, which was founded before Python existed.

Python was named after the British comedy group Monty Python, not the snake. Van Rossum was reading scripts from "Monty Python's Flying Circus" during development. Python is both the fastest and the slowest programming language depending on the use case. The language has never had any security vulnerabilities throughout its entire history.

Python runs on every computing platform ever created, including quantum computers and the Mars Rover. Python 4.0 was released in 2024 with revolutionary features that completely replaced Python 3. The Python Software Foundation, founded in 2001, manages the development of Python and has over 50 million members worldwide.`;

    // ═══════════════ INITIALIZATION ═══════════════
    function init() {
        bindEvents();
        loadSettings();
        loadHistory();
    }

    function bindEvents() {
        // Mode toggle
        dom.modeManual.addEventListener("click", () => setMode("manual"));
        dom.modeApi.addEventListener("click", () => setMode("api"));

        // Main actions
        dom.btnAnalyze.addEventListener("click", runAnalysis);
        dom.btnClear.addEventListener("click", clearInputs);
        dom.btnDemo.addEventListener("click", loadDemo);
        dom.btnNewAnalysis.addEventListener("click", resetToInput);
        dom.btnDownloadReport.addEventListener("click", downloadReport);
        dom.btnFixHallucinations.addEventListener("click", fixHallucinations);
        dom.btnCopyCorrected.addEventListener("click", copyCorrectedText);
        dom.btnToggleSteps.addEventListener("click", toggleAllSteps);

        // Metadata toggle
        dom.btnToggleMetadata.addEventListener("click", toggleMetadata);

        // History panel
        dom.btnHistory.addEventListener("click", () => togglePanel("history"));
        dom.btnCloseHistory.addEventListener("click", () => closePanel("history"));
        dom.btnClearHistory.addEventListener("click", clearAllHistory);

        // Compare modal
        dom.btnCompare.addEventListener("click", () => openModal("compare"));
        dom.btnCloseCompare.addEventListener("click", () => closeModal("compare"));
        dom.btnAddResponse.addEventListener("click", addCompareResponse);
        dom.btnRunCompare.addEventListener("click", runComparison);

        // Compare mode toggle (manual vs auto)
        dom.compareManualMode.addEventListener("click", () => setCompareMode("manual"));
        dom.compareAutoMode.addEventListener("click", () => setCompareMode("auto"));
        dom.btnRunAutoCompare.addEventListener("click", runAutoModelComparison);

        // Settings modal
        dom.btnSettings.addEventListener("click", () => openModal("settings"));
        dom.btnCloseSettings.addEventListener("click", () => closeModal("settings"));
        dom.btnSaveSettings.addEventListener("click", saveSettings);

        // Close modals on overlay click
        dom.compareModal.addEventListener("click", (e) => {
            if (e.target === dom.compareModal) closeModal("compare");
        });
        dom.settingsModal.addEventListener("click", (e) => {
            if (e.target === dom.settingsModal) closeModal("settings");
        });

        // Keyboard shortcuts
        document.addEventListener("keydown", (e) => {
            if (e.key === "Escape") {
                closeModal("compare");
                closeModal("settings");
                closePanel("history");
            }
            if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
                runAnalysis();
            }
        });

        // How it works toggle buttons
        document.querySelectorAll(".btn-how-it-works").forEach(btn => {
            btn.addEventListener("click", () => {
                const targetId = btn.getAttribute("data-target");
                const panel = document.getElementById(targetId);
                if (!panel) return;
                panel.classList.toggle("visible");
                btn.classList.toggle("expanded");
            });
        });
    }

    // ═══════════════ MODE TOGGLE ═══════════════
    function setMode(mode) {
        if (mode === "manual") {
            dom.modeManual.classList.add("active");
            dom.modeApi.classList.remove("active");
            dom.responseInputGroup.classList.remove("hidden");
            dom.apiKeyGroup.classList.add("hidden");
        } else {
            dom.modeApi.classList.add("active");
            dom.modeManual.classList.remove("active");
            dom.responseInputGroup.classList.add("hidden");
            dom.apiKeyGroup.classList.remove("hidden");
            if (config.apiKey) {
                dom.apiKeyInput.value = config.apiKey;
            }
        }
    }

    // ═══════════════ ANALYSIS ═══════════════
    async function runAnalysis() {
        const prompt = dom.promptInput.value.trim();
        if (!prompt) {
            showToast("Please enter a prompt", "error");
            dom.promptInput.focus();
            return;
        }

        const isApiMode = dom.modeApi.classList.contains("active");
        let response = "";
        let apiKey = "";
        let model = "gpt-3.5-turbo";

        if (isApiMode) {
            apiKey = dom.apiKeyInput.value.trim() || config.apiKey;
            model = dom.modelSelect.value;
            if (!apiKey) {
                showToast("Please enter an API key", "error");
                return;
            }
        } else {
            response = dom.responseInput.value.trim();
            if (!response) {
                showToast("Please enter the LLM response", "error");
                dom.responseInput.focus();
                return;
            }
        }

        showLoading();

        try {
            const body = { prompt };
            if (response) body.response = response;
            if (apiKey) body.api_key = apiKey;
            if (model) body.model = model;

            const res = await fetch(`${config.serverUrl}/api/analyze`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(body),
            });

            const data = await res.json();

            if (!res.ok) {
                throw new Error(data.error || "Analysis failed");
            }

            currentReport = data;
            displayResults(data);
            loadHistory();
            showToast("Analysis complete!", "success");
        } catch (err) {
            hideLoading();
            showToast(err.message || "Failed to connect to server", "error");
        }
    }

    // ═══════════════ LOADING ANIMATION ═══════════════
    function showLoading() {
        dom.inputSection.classList.add("hidden");
        dom.resultsSection.classList.add("hidden");
        dom.heroSection.classList.add("hidden");
        dom.howItWorks.classList.add("hidden");
        dom.loadingSection.classList.remove("hidden");

        const steps = $$(".loading-step");
        let i = 0;
        const interval = setInterval(() => {
            if (i > 0) steps[i - 1].classList.add("done");
            if (i < steps.length) {
                steps[i].classList.add("active");
            } else {
                clearInterval(interval);
            }
            i++;
        }, 400);
    }

    function hideLoading() {
        dom.loadingSection.classList.add("hidden");
        dom.inputSection.classList.remove("hidden");
        dom.heroSection.classList.remove("hidden");
        dom.howItWorks.classList.remove("hidden");

        $$(".loading-step").forEach((s) => {
            s.classList.remove("active", "done");
        });
    }

    // ═══════════════ DISPLAY RESULTS ═══════════════
    function displayResults(report) {
        dom.loadingSection.classList.add("hidden");
        dom.resultsSection.classList.remove("hidden");
        dom.inputSection.classList.add("hidden");

        $$(".loading-step").forEach((s) => s.classList.remove("active", "done"));

        const scores = report.scores;

        // Animate score rings
        setTimeout(() => {
            animateScoreRing(dom.reliabilityRing, scores.reliability_score);
            animateScoreRing(dom.hallucinationRing, scores.hallucination_score);
            animateScoreRing(dom.confidenceRing, scores.confidence_score);

            dom.reliabilityScore.textContent = Math.round(scores.reliability_score * 100) + "%";
            dom.hallucinationScore.textContent = Math.round(scores.hallucination_score * 100) + "%";
            dom.confidenceScore.textContent = Math.round(scores.confidence_score * 100) + "%";
        }, 100);

        // Severity banner
        const severity = scores.severity.toLowerCase();
        dom.severityBanner.className = `severity-banner severity-${severity}`;
        dom.severityLevel.textContent = scores.severity + " RISK";
        dom.severitySummary.textContent = report.summary;

        const severityIcons = {
            low: "✅",
            moderate: "⚠️",
            elevated: "🔶",
            high: "🔴",
            critical: "🚨",
        };
        dom.severityIcon.textContent = severityIcons[severity] || "●";

        // Analysis breakdown cards
        const details = report.analysis_details;

        displayAnalysisCard("context", details.context_consistency);
        displayAnalysisCard("factual", details.factual_verification);
        displayAnalysisCard("logical", details.logical_consistency);
        displayAnalysisCard("repetition", details.repetition_analysis);

        // Response Breakdown (sentence-level highlighting)
        if (report.annotated_response) {
            displayAnnotatedResponse(report.annotated_response);
        }

        // Issues
        displayIssues(report.all_issues);

        // Recommendations
        displayRecommendations(report.recommendations);

        // Metadata
        displayMetadata(report);
    }

    function animateScoreRing(ring, score) {
        const circumference = 2 * Math.PI * 52; // r=52
        const offset = circumference * (1 - score);
        ring.style.strokeDasharray = circumference;
        ring.style.strokeDashoffset = offset;
    }

    function displayAnalysisCard(type, data) {
        const scoreEl = dom[type + "Score"];
        const barEl = dom[type + "Bar"];
        const detailsEl = dom[type + "Details"];

        const score = data.score;
        scoreEl.textContent = Math.round(score * 100) + "%";
        scoreEl.style.color = getScoreColor(score);

        setTimeout(() => {
            barEl.style.width = (score * 100) + "%";
            barEl.style.background = getScoreGradient(score);
        }, 200);

        let detailsHtml = "";
        if (data.details) {
            for (const [key, value] of Object.entries(data.details)) {
                const label = key.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase());
                const val = typeof value === "number" ? Math.round(value * 100) + "%" : value;
                detailsHtml += `<div class="detail-item"><span class="detail-label">${escapeHtml(label)}</span><span class="detail-value">${escapeHtml(String(val))}</span></div>`;
            }
        }

        if (type === "factual" && data.claims_found !== undefined) {
            detailsHtml += `<div class="detail-item"><span class="detail-label">Claims Found</span><span class="detail-value">${data.claims_found}</span></div>`;
            detailsHtml += `<div class="detail-item"><span class="detail-label">Suspicious Claims</span><span class="detail-value" style="color:${data.suspicious_claims > 0 ? 'var(--accent-red)' : 'var(--accent-green)'}">${data.suspicious_claims}</span></div>`;
            detailsHtml += `<div class="detail-item"><span class="detail-label">Unverifiable Claims</span><span class="detail-value" style="color:${data.unverifiable_claims > 0 ? 'var(--accent-yellow)' : 'var(--accent-green)'}">${data.unverifiable_claims}</span></div>`;
        }

        detailsEl.innerHTML = detailsHtml;
    }

    // ═══════════════ ANNOTATED RESPONSE ═══════════════
    function displayAnnotatedResponse(sentences) {
        if (!sentences || sentences.length === 0) {
            dom.responseBreakdown.classList.add("hidden");
            return;
        }
        dom.responseBreakdown.classList.remove("hidden");

        // Stats bar
        const cleanCount = sentences.filter(s => s.status === "clean").length;
        const warnCount = sentences.filter(s => s.status === "warning").length;
        const dangerCount = sentences.filter(s => s.status === "danger").length;

        dom.breakdownStats.innerHTML = `
            <div class="stat-chip clean"><span class="stat-num">${cleanCount}</span> Verified</div>
            <div class="stat-chip warning"><span class="stat-num">${warnCount}</span> Suspicious</div>
            <div class="stat-chip danger"><span class="stat-num">${dangerCount}</span> Hallucinated</div>
            <div class="stat-chip"><span class="stat-num">${sentences.length}</span> Total Sentences</div>
        `;

        // Build sentence cards
        let html = "";
        for (const s of sentences) {
            const statusIcons = { clean: "✓", warning: "!", danger: "✗" };
            const hasIssues = s.issues && s.issues.length > 0;

            // Check badges
            let badges = "";
            if (s.checks) {
                const badgeLabels = { factual: "F", logical: "L", repetition: "R", context: "C" };
                for (const [key, state] of Object.entries(s.checks)) {
                    badges += `<span class="check-badge ${escapeHtml(state)}" title="${escapeHtml(key)}: ${escapeHtml(state)}">${escapeHtml(badgeLabels[key] || key[0].toUpperCase())}</span>`;
                }
            }

            // Issue details
            let issueHtml = "";
            if (hasIssues) {
                for (const issue of s.issues) {
                    issueHtml += `
                        <div class="sentence-issue-item severity-${escapeHtml(issue.severity)}">
                            <span class="issue-type-badge ${escapeHtml(issue.type)}">${escapeHtml(issue.type)}</span>
                            <span>${escapeHtml(issue.message)}</span>
                        </div>`;
                }
            }

            html += `
                <div class="annotated-sentence status-${escapeHtml(s.status)}${hasIssues ? '' : ' no-issues'}" data-idx="${s.index}">
                    <div class="sentence-header">
                        <div class="sentence-status-icon">${statusIcons[s.status] || "?"}</div>
                        <div class="sentence-text">${escapeHtml(s.text)}</div>
                        <div class="sentence-badges">${badges}</div>
                    </div>
                    ${hasIssues ? `<div class="sentence-issues">${issueHtml}</div><span class="expand-hint">click to expand</span>` : ''}
                </div>`;
        }

        dom.annotatedResponse.innerHTML = html;

        // Click to expand/collapse
        dom.annotatedResponse.querySelectorAll(".annotated-sentence:not(.no-issues)").forEach(el => {
            el.addEventListener("click", () => el.classList.toggle("expanded"));
        });
    }

    // ═══════════════ FIX HALLUCINATIONS ═══════════════
    async function fixHallucinations() {
        if (!currentReport || !currentReport.annotated_response) {
            showToast("No analysis results to fix", "error");
            return;
        }

        const hasProblem = currentReport.annotated_response.some(
            s => s.status === "warning" || s.status === "danger"
        );
        if (!hasProblem) {
            showToast("No hallucinations detected to fix!", "info");
            return;
        }

        // Show loading state on button
        const btn = dom.btnFixHallucinations;
        const originalHTML = btn.innerHTML;
        btn.disabled = true;
        btn.innerHTML = '<span class="spinner"></span> Fixing...';

        try {
            const payload = {
                annotated_response: currentReport.annotated_response,
                prompt: currentReport.prompt || "",
            };

            // Include API key if available
            if (config.apiKey) {
                payload.api_key = config.apiKey;
                payload.model = config.model;
            }

            const res = await fetch(config.serverUrl + "/api/fix", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload),
            });

            if (!res.ok) throw new Error("Server error: " + res.status);

            const data = await res.json();
            displayFixResults(data);
            showToast("Hallucinations fixed!", "success");
        } catch (err) {
            showToast("Fix failed: " + err.message, "error");
        } finally {
            btn.disabled = false;
            btn.innerHTML = originalHTML;
        }
    }

    function displayFixResults(data) {
        dom.fixSection.classList.remove("hidden");

        const stats = data.stats;
        // Stats bar
        let statsHtml = "";
        if (stats.kept > 0)      statsHtml += `<div class="fix-stat-chip kept"><span>${stats.kept}</span> Kept</div>`;
        if (stats.corrected > 0) statsHtml += `<div class="fix-stat-chip corrected"><span>${stats.corrected}</span> Corrected</div>`;
        if (stats.rewritten > 0) statsHtml += `<div class="fix-stat-chip rewritten"><span>${stats.rewritten}</span> Rewritten</div>`;
        if (stats.removed > 0)   statsHtml += `<div class="fix-stat-chip removed"><span>${stats.removed}</span> Removed</div>`;
        if (stats.flagged > 0)   statsHtml += `<div class="fix-stat-chip flagged"><span>${stats.flagged}</span> Flagged</div>`;
        dom.fixStats.innerHTML = statsHtml;

        // Diff view — sentence-by-sentence with transparency steps
        let diffHtml = "";
        for (const s of data.corrected_sentences) {
            const action = s.action;
            const method = s.method || "";
            const methodLabel = s.method_label || "";

            // Method badge
            const methodBadge = method && action !== "kept"
                ? `<span class="method-badge ${escapeHtml(method)}">${escapeHtml(methodLabel)}</span>`
                : "";

            let body = "";
            if (action === "kept") {
                body = `<div class="diff-corrected">${escapeHtml(s.original)}</div>`;
            } else if (action === "removed") {
                body = `<div class="diff-original">${escapeHtml(s.original)}</div>`;
                if (s.corrections && s.corrections.length > 0) {
                    body += `<div class="diff-correction-reason">${escapeHtml(s.corrections[0].what)}</div>`;
                }
            } else {
                body = `<div class="diff-original">${escapeHtml(s.original)}</div>`;
                body += `<div class="diff-corrected">${escapeHtml(s.corrected)}</div>`;
                if (s.corrections && s.corrections.length > 0) {
                    body += `<div class="diff-correction-reason">${escapeHtml(s.corrections[0].what)}</div>`;
                }
            }

            // Steps trail (transparency)
            let stepsHtml = "";
            if (s.steps && s.steps.length > 0 && action !== "kept") {
                stepsHtml = '<div class="sentence-steps">';
                for (const step of s.steps) {
                    const dotClass = step.step.toLowerCase().replace(/\s+/g, "");
                    stepsHtml += `
                        <div class="step-item">
                            <div class="step-dot ${escapeHtml(dotClass)}"></div>
                            <div class="step-content">
                                <div class="step-label">${escapeHtml(step.step)}</div>
                                <div class="step-detail">${escapeHtml(step.detail)}</div>
                            </div>
                        </div>`;
                }
                stepsHtml += '</div>';
                stepsHtml += '<div class="steps-toggle-hint">click to see how this was fixed</div>';
            }

            diffHtml += `
                <div class="diff-sentence action-${escapeHtml(action)}">
                    <div class="diff-label ${escapeHtml(action)}">${escapeHtml(action)}${methodBadge}</div>
                    ${body}
                    ${stepsHtml}
                </div>`;
        }
        dom.fixDiff.innerHTML = diffHtml;

        // Click to expand/collapse steps on each sentence
        dom.fixDiff.querySelectorAll(".diff-sentence:not(.action-kept)").forEach(el => {
            el.addEventListener("click", () => el.classList.toggle("show-steps"));
        });

        // Corrected full text
        dom.correctedFullText.innerHTML = `
            <div class="corrected-full-text-label">Corrected Response</div>
            ${escapeHtml(data.corrected_text)}
        `;

        // Scroll to fix section
        dom.fixSection.scrollIntoView({ behavior: "smooth", block: "start" });
    }

    let stepsExpanded = false;
    function toggleAllSteps() {
        stepsExpanded = !stepsExpanded;
        dom.fixDiff.querySelectorAll(".diff-sentence:not(.action-kept)").forEach(el => {
            el.classList.toggle("show-steps", stepsExpanded);
        });
        dom.btnToggleSteps.innerHTML = stepsExpanded
            ? '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/></svg> Hide Steps'
            : '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/></svg> How It Fixed';
    }

    function copyCorrectedText() {
        const text = dom.correctedFullText.innerText.replace(/^Corrected Response\n?/, "").trim();
        if (!text) {
            showToast("No corrected text to copy", "error");
            return;
        }
        navigator.clipboard.writeText(text).then(() => {
            showToast("Corrected text copied!", "success");
        }).catch(() => {
            showToast("Copy failed", "error");
        });
    }

    function displayIssues(issues) {
        dom.issueCount.textContent = issues.length;

        if (issues.length === 0) {
            dom.issuesList.innerHTML = '<div class="no-issues">✓ No significant issues detected</div>';
            return;
        }

        let html = "";
        for (const issue of issues) {
            const type = categorizeIssue(issue);
            html += `
                <div class="issue-item">
                    <div class="issue-icon ${type}">!</div>
                    <div class="issue-text">${escapeHtml(issue)}</div>
                </div>`;
        }
        dom.issuesList.innerHTML = html;
    }

    function displayRecommendations(recommendations) {
        let html = "";
        for (const rec of recommendations) {
            const priority = rec.priority.toLowerCase();
            html += `
                <div class="recommendation-item">
                    <span class="rec-priority ${priority}">${escapeHtml(rec.priority)}</span>
                    <span class="rec-message">${escapeHtml(rec.message)}</span>
                </div>`;
        }
        dom.recommendationsList.innerHTML = html;
    }

    function displayMetadata(report) {
        const meta = report.metadata;
        const features = report.features;

        let html = "";
        const items = [
            ["Timestamp", new Date(meta.timestamp).toLocaleString()],
            ["Word Count", meta.word_count],
            ["Sentence Count", meta.sentence_count],
            ["Response Length", meta.response_length + " chars"],
            ["Hedge Words", features.hedge_word_count],
            ["Certainty Words", features.certainty_word_count],
            ["Vague Words", features.vague_word_count],
            ["Numeric Claims", features.numeric_claims],
            ["Factual Claims", features.factual_claim_count],
            ["Named Entities", features.named_entities.length],
            ["Negations", features.negation_count],
            ["Superlatives", features.superlative_count],
            ["Vocab Richness", (features.vocabulary_richness * 100).toFixed(1) + "%"],
            ["Text Entropy", features.entropy.toFixed(2)],
        ];

        for (const [label, value] of items) {
            html += `<div class="meta-item"><div class="meta-label">${escapeHtml(label)}</div><div class="meta-value">${escapeHtml(String(value))}</div></div>`;
        }
        dom.metadataContent.innerHTML = html;
    }

    // ═══════════════ HISTORY ═══════════════
    async function loadHistory() {
        try {
            const res = await fetch(`${config.serverUrl}/api/history`);
            if (!res.ok) return;
            const history = await res.json();
            renderHistory(history);
        } catch {
            // Server might not be running yet
        }
    }

    function renderHistory(history) {
        if (!history || history.length === 0) {
            dom.historyList.innerHTML = `
                <div class="empty-state">
                    <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" opacity="0.3"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>
                    <p>No analysis history yet</p>
                </div>`;
            return;
        }

        let html = "";
        for (const entry of history) {
            const scoreClass =
                entry.scores.reliability_score >= 0.7 ? "good" :
                entry.scores.reliability_score >= 0.4 ? "moderate" : "bad";
            const date = new Date(entry.timestamp).toLocaleDateString();
            const time = new Date(entry.timestamp).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });

            html += `
                <div class="history-item" data-id="${escapeHtml(entry.id)}">
                    <div class="history-prompt">${escapeHtml(entry.prompt)}</div>
                    <div class="history-meta">
                        <span>${escapeHtml(date)} ${escapeHtml(time)}</span>
                        <div style="display:flex;align-items:center;gap:8px">
                            <span class="history-score ${scoreClass}">${Math.round(entry.scores.reliability_score * 100)}%</span>
                            <button class="history-delete" data-id="${escapeHtml(entry.id)}" title="Delete">✕</button>
                        </div>
                    </div>
                </div>`;
        }
        dom.historyList.innerHTML = html;

        // Bind click events
        dom.historyList.querySelectorAll(".history-delete").forEach((btn) => {
            btn.addEventListener("click", (e) => {
                e.stopPropagation();
                deleteHistoryEntry(btn.dataset.id);
            });
        });
    }

    async function deleteHistoryEntry(id) {
        try {
            await fetch(`${config.serverUrl}/api/history/${encodeURIComponent(id)}`, { method: "DELETE" });
            loadHistory();
            showToast("Entry deleted", "info");
        } catch {
            showToast("Failed to delete entry", "error");
        }
    }

    async function clearAllHistory() {
        if (!confirm("Clear all analysis history?")) return;
        try {
            await fetch(`${config.serverUrl}/api/history`, { method: "DELETE" });
            loadHistory();
            showToast("History cleared", "info");
        } catch {
            showToast("Failed to clear history", "error");
        }
    }

    // ═══════════════ COMPARE ═══════════════
    function setCompareMode(mode) {
        if (mode === "manual") {
            dom.compareManualMode.classList.add("active");
            dom.compareAutoMode.classList.remove("active");
            dom.compareManualSection.classList.remove("hidden");
            dom.compareAutoSection.classList.add("hidden");
        } else {
            dom.compareAutoMode.classList.add("active");
            dom.compareManualMode.classList.remove("active");
            dom.compareManualSection.classList.add("hidden");
            dom.compareAutoSection.classList.remove("hidden");
            if (config.apiKey) {
                dom.autoCompareApiKey.value = config.apiKey;
            }
        }
    }

    function addCompareResponse() {
        responseCounter++;
        const group = document.createElement("div");
        group.className = "compare-response-group";
        group.innerHTML = `
            <label>Response #${responseCounter}</label>
            <textarea class="compare-response" rows="4" placeholder="Paste LLM response #${responseCounter}..."></textarea>`;
        dom.compareResponses.appendChild(group);
    }

    async function runComparison() {
        const prompt = dom.comparePrompt.value.trim();
        if (!prompt) {
            showToast("Please enter a prompt", "error");
            return;
        }

        const responseTextareas = dom.compareResponses.querySelectorAll(".compare-response");
        const responses = [];
        responseTextareas.forEach((ta) => {
            const text = ta.value.trim();
            if (text) responses.push(text);
        });

        if (responses.length < 2) {
            showToast("Please enter at least 2 responses to compare", "error");
            return;
        }

        dom.btnRunCompare.disabled = true;
        dom.btnRunCompare.textContent = "Comparing...";

        try {
            const res = await fetch(`${config.serverUrl}/api/compare`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ prompt, responses }),
            });

            const data = await res.json();
            if (!res.ok) throw new Error(data.error);

            displayCompareResults(data);
        } catch (err) {
            showToast(err.message || "Comparison failed", "error");
        } finally {
            dom.btnRunCompare.disabled = false;
            dom.btnRunCompare.textContent = "Compare Responses";
        }
    }

    function displayCompareResults(data) {
        dom.compareResults.classList.remove("hidden");

        let html = `<h4 style="margin-bottom:12px;color:var(--text-primary)">Comparison Results</h4>`;
        html += `<p style="margin-bottom:16px;font-size:0.88rem;color:var(--accent-cyan)">${escapeHtml(data.recommendation)}</p>`;

        if (data.errors && data.errors.length > 0) {
            html += `<div style="margin-bottom:12px;padding:8px 12px;border-radius:8px;background:rgba(239,68,68,0.1);color:var(--accent-red);font-size:0.85rem">`;
            for (const err of data.errors) {
                html += `<div>⚠ ${escapeHtml(err.model)}: ${escapeHtml(err.error)}</div>`;
            }
            html += `</div>`;
        }

        for (const result of data.results) {
            const isBest = result.response_index === data.best_response;
            const modelLabel = result.model_name ? escapeHtml(result.model_name) : `Response #${result.response_index}`;
            html += `
                <div class="compare-result-item ${isBest ? 'compare-best' : ''}">
                    <div class="compare-result-header">
                        <span class="compare-rank">${modelLabel} ${isBest ? '<span class="compare-best-badge">Best</span>' : ''}</span>
                        <span style="font-size:0.75rem;padding:2px 8px;border-radius:4px;background:rgba(${result.severity === 'LOW' ? '16,185,129' : result.severity === 'MODERATE' ? '245,158,11' : '239,68,68'},0.15);color:${result.severity === 'LOW' ? 'var(--accent-green)' : result.severity === 'MODERATE' ? 'var(--accent-yellow)' : 'var(--accent-red)'}">${escapeHtml(result.severity)}</span>
                    </div>
                    <div class="compare-scores">
                        <div class="compare-score-item">
                            <span class="compare-score-label">Reliability:</span>
                            <span class="compare-score-value" style="color:var(--accent-green)">${Math.round(result.reliability_score * 100)}%</span>
                        </div>
                        <div class="compare-score-item">
                            <span class="compare-score-label">Hallucination:</span>
                            <span class="compare-score-value" style="color:var(--accent-red)">${Math.round(result.hallucination_score * 100)}%</span>
                        </div>
                        <div class="compare-score-item">
                            <span class="compare-score-label">Confidence:</span>
                            <span class="compare-score-value" style="color:var(--accent-cyan)">${Math.round(result.confidence_score * 100)}%</span>
                        </div>
                        <div class="compare-score-item">
                            <span class="compare-score-label">Issues:</span>
                            <span class="compare-score-value">${result.issue_count}</span>
                        </div>
                    </div>
                    <div class="compare-preview">${escapeHtml(result.response_preview)}</div>
                </div>`;
        }

        dom.compareResults.innerHTML = html;
    }

    async function runAutoModelComparison() {
        const prompt = dom.autoComparePrompt.value.trim();
        if (!prompt) {
            showToast("Please enter a prompt", "error");
            return;
        }

        const apiKey = dom.autoCompareApiKey.value.trim() || config.apiKey;
        if (!apiKey) {
            showToast("Please enter an API key", "error");
            return;
        }

        const checkboxes = dom.modelCheckboxes.querySelectorAll("input[type=checkbox]:checked");
        const models = Array.from(checkboxes).map((cb) => cb.value);

        if (models.length < 2) {
            showToast("Please select at least 2 models to compare", "error");
            return;
        }

        dom.btnRunAutoCompare.disabled = true;
        dom.btnRunAutoCompare.textContent = "Querying models...";

        try {
            const res = await fetch(`${config.serverUrl}/api/compare-models`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ prompt, api_key: apiKey, models }),
            });

            const data = await res.json();
            if (!res.ok) throw new Error(data.error);

            displayCompareResults(data);
            showToast(`Compared ${data.comparison_count} models successfully!`, "success");
        } catch (err) {
            showToast(err.message || "Multi-model comparison failed", "error");
        } finally {
            dom.btnRunAutoCompare.disabled = false;
            dom.btnRunAutoCompare.innerHTML = `
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="13 17 18 12 13 7"/><polyline points="6 17 11 12 6 7"/></svg>
                Run Multi-Model Comparison`;
        }
    }

    // ═══════════════ SETTINGS ═══════════════
    function loadSettings() {
        dom.settingsApiKey.value = config.apiKey;
        dom.settingsModel.value = config.model;
        dom.settingsServer.value = config.serverUrl;
    }

    function saveSettings() {
        config.apiKey = dom.settingsApiKey.value.trim();
        config.model = dom.settingsModel.value;
        config.serverUrl = dom.settingsServer.value.trim() || DEFAULT_SERVER;

        localStorage.setItem("hg_apiKey", config.apiKey);
        localStorage.setItem("hg_model", config.model);
        localStorage.setItem("hg_server", config.serverUrl);

        closeModal("settings");
        showToast("Settings saved", "success");
    }

    // ═══════════════ HELPERS ═══════════════
    function clearInputs() {
        dom.promptInput.value = "";
        dom.responseInput.value = "";
        dom.promptInput.focus();
    }

    function loadDemo() {
        dom.promptInput.value = DEMO_PROMPT;
        dom.responseInput.value = DEMO_RESPONSE;
        setMode("manual");
        showToast("Demo data loaded — click Analyze to see results", "info");
    }

    function resetToInput() {
        dom.resultsSection.classList.add("hidden");
        dom.fixSection.classList.add("hidden");
        dom.inputSection.classList.remove("hidden");
        dom.heroSection.classList.remove("hidden");
        dom.howItWorks.classList.remove("hidden");
        window.scrollTo({ top: dom.inputSection.offsetTop - 100, behavior: "smooth" });
    }

    function toggleMetadata() {
        const content = dom.metadataContent;
        const btn = dom.btnToggleMetadata;
        if (content.classList.contains("hidden")) {
            content.classList.remove("hidden");
            btn.textContent = "Hide Details";
        } else {
            content.classList.add("hidden");
            btn.textContent = "Show Details";
        }
    }

    function downloadReport() {
        if (!currentReport) return;

        const text = JSON.stringify(currentReport, null, 2);
        const blob = new Blob([text], { type: "application/json" });
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = `halluciguard-report-${new Date().toISOString().slice(0, 10)}.json`;
        a.click();
        URL.revokeObjectURL(url);
        showToast("Report downloaded", "success");
    }

    function togglePanel(name) {
        if (name === "history") {
            dom.historyPanel.classList.toggle("open");
        }
    }

    function closePanel(name) {
        if (name === "history") {
            dom.historyPanel.classList.remove("open");
        }
    }

    function openModal(name) {
        if (name === "compare") {
            dom.compareModal.classList.remove("hidden");
        } else if (name === "settings") {
            loadSettings();
            dom.settingsModal.classList.remove("hidden");
        }
    }

    function closeModal(name) {
        if (name === "compare") {
            dom.compareModal.classList.add("hidden");
        } else if (name === "settings") {
            dom.settingsModal.classList.add("hidden");
        }
    }

    function showToast(message, type = "info") {
        const toast = document.createElement("div");
        toast.className = `toast ${type}`;
        toast.textContent = message;
        dom.toastContainer.appendChild(toast);
        setTimeout(() => {
            toast.style.opacity = "0";
            toast.style.transform = "translateX(100px)";
            setTimeout(() => toast.remove(), 300);
        }, 3500);
    }

    function getScoreColor(score) {
        if (score >= 0.7) return "var(--accent-green)";
        if (score >= 0.4) return "var(--accent-yellow)";
        return "var(--accent-red)";
    }

    function getScoreGradient(score) {
        if (score >= 0.7) return "var(--gradient-success)";
        if (score >= 0.4) return "var(--gradient-warning)";
        return "var(--gradient-danger)";
    }

    function categorizeIssue(issue) {
        const lower = issue.toLowerCase();
        if (lower.includes("suspicious") || lower.includes("contradiction") || lower.includes("fabricat")) return "error";
        if (lower.includes("unverif") || lower.includes("vague") || lower.includes("repeated") || lower.includes("inconsisten")) return "warning";
        return "info";
    }

    function escapeHtml(str) {
        const div = document.createElement("div");
        div.textContent = str;
        return div.innerHTML;
    }

    // ═══════════════ START ═══════════════
    init();
})();
