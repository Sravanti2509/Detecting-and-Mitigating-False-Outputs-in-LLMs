"""
Flask Server for Hallucination Detection System
Implements FR1, FR2, FR3, FR17, FR18, FR19, FR20
"""

import os
import json
import uuid
import traceback
from datetime import datetime
from pathlib import Path

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

from analyzer import HallucinationDetectionPipeline
from analyzer.hallucination_fixer import HallucinationFixer

app = Flask(__name__, static_folder=".", static_url_path="")
CORS(app)

pipeline = HallucinationDetectionPipeline()
fixer = HallucinationFixer()

DEFAULT_API_KEY = os.environ.get("OPENAI_API_KEY", "")

HISTORY_FILE = Path(__file__).parent / "data" / "history.json"
HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)


def load_history():
    """Load analysis history from file (FR18)."""
    if HISTORY_FILE.exists():
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


def save_history(history):
    """Save analysis history to file (FR18)."""
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2, default=str)


def call_llm(prompt, api_key=None, model="gpt-3.5-turbo"):
    """
    Call an LLM API to get a response (FR2).
    Supports OpenAI-compatible APIs.
    """
    api_key = api_key or DEFAULT_API_KEY
    if not api_key:
        return None, "No API key provided. Please enter a response manually or configure an API key."

    try:
        import openai
        client = openai.OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=2000,
            temperature=0.7,
        )
        return response.choices[0].message.content, None
    except ImportError:
        return None, "OpenAI package not installed. Install with: pip install openai"
    except Exception as e:
        return None, f"LLM API error: {str(e)}"


# ── Routes ──────────────────────────────────────────────

@app.route("/")
def serve_index():
    """Serve the main HTML page."""
    return send_from_directory(".", "index.html")


@app.route("/css/<path:path>")
def serve_css(path):
    return send_from_directory("css", path)


@app.route("/js/<path:path>")
def serve_js(path):
    return send_from_directory("js", path)


@app.route("/assets/<path:path>")
def serve_assets(path):
    return send_from_directory("assets", path)


@app.route("/api/analyze", methods=["POST"])
def analyze():
    """
    Analyze an LLM response for hallucinations (FR6, FR15, FR16, FR17).
    Accepts prompt + response, or prompt + api_key for auto-generation.
    """
    try:
        data = request.get_json(silent=True)
        if not data:
            return jsonify({"error": "No JSON data provided"}), 400

        prompt = (data.get("prompt") or "").strip()
        if not prompt:
            return jsonify({"error": "Prompt is required"}), 400

        response_text = (data.get("response") or "").strip()
        api_key = (data.get("api_key") or "").strip() or DEFAULT_API_KEY
        model = (data.get("model") or "gpt-3.5-turbo").strip()

        # FR2: If no response provided, call LLM
        llm_error = None
        if not response_text:
            if api_key:
                response_text, llm_error = call_llm(prompt, api_key, model)
                if llm_error:
                    return jsonify({"error": llm_error}), 400
            else:
                return jsonify({"error": "Please provide either an LLM response or an API key"}), 400

        # FR3: Response captured, now analyze
        # FR6: Run the hallucination detection pipeline
        report = pipeline.analyze(prompt, response_text)

        # FR18: Store in history
        entry = {
            "id": str(uuid.uuid4()),
            "timestamp": datetime.now().isoformat(),
            "prompt": prompt,
            "response": response_text,
            "scores": report["scores"],
            "issue_count": report["issue_count"],
            "summary": report["summary"],
        }
        history = load_history()
        history.insert(0, entry)
        # Keep last 100 entries
        history = history[:100]
        save_history(history)

        report["analysis_id"] = entry["id"]
        return jsonify(report)

    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": f"Analysis failed: {str(e)}"}), 500


@app.route("/api/history", methods=["GET"])
def get_history():
    """Get analysis history (FR18)."""
    try:
        history = load_history()
        return jsonify(history)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/history/<analysis_id>", methods=["GET"])
def get_history_entry(analysis_id):
    """Get a specific history entry."""
    try:
        history = load_history()
        for entry in history:
            if entry["id"] == analysis_id:
                return jsonify(entry)
        return jsonify({"error": "Entry not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/history/<analysis_id>", methods=["DELETE"])
def delete_history_entry(analysis_id):
    """Delete a specific history entry."""
    try:
        history = load_history()
        history = [e for e in history if e["id"] != analysis_id]
        save_history(history)
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/history", methods=["DELETE"])
def clear_history():
    """Clear all history."""
    try:
        save_history([])
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/compare", methods=["POST"])
def compare_responses():
    """
    Compare multiple LLM responses (FR19).
    Accepts a prompt and multiple responses to compare.
    """
    try:
        data = request.get_json(silent=True)
        if not data:
            return jsonify({"error": "No JSON data provided"}), 400

        prompt = (data.get("prompt") or "").strip()
        responses = data.get("responses", [])

        if not prompt:
            return jsonify({"error": "Prompt is required"}), 400
        if len(responses) < 2:
            return jsonify({"error": "At least 2 responses required for comparison"}), 400

        results = []
        for i, resp in enumerate(responses):
            resp_text = resp.strip() if isinstance(resp, str) else (resp.get("text") or "").strip()
            model_name = resp.get("model", f"Response {i+1}") if isinstance(resp, dict) else f"Response {i+1}"
            if resp_text:
                report = pipeline.analyze(prompt, resp_text)
                results.append({
                    "response_index": i + 1,
                    "model_name": model_name,
                    "response_preview": resp_text[:200] + "..." if len(resp_text) > 200 else resp_text,
                    "reliability_score": report["scores"]["reliability_score"],
                    "hallucination_score": report["scores"]["hallucination_score"],
                    "confidence_score": report["scores"]["confidence_score"],
                    "severity": report["scores"]["severity"],
                    "issue_count": report["issue_count"],
                    "summary": report["summary"],
                    "full_report": report,
                })

        results.sort(key=lambda x: x["reliability_score"], reverse=True)

        return jsonify({
            "prompt": prompt,
            "comparison_count": len(results),
            "results": results,
            "best_response": results[0]["response_index"] if results else None,
            "recommendation": f"Response #{results[0]['response_index']} ({results[0]['model_name']}) is the most reliable (score: {results[0]['reliability_score']:.2%})" if results else "No responses to compare",
        })

    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": f"Comparison failed: {str(e)}"}), 500


@app.route("/api/compare-models", methods=["POST"])
def compare_models():
    """
    Automatically query multiple LLM models and compare their responses (FR19).
    Sends the same prompt to multiple models via OpenAI-compatible API.
    """
    try:
        data = request.get_json(silent=True)
        if not data:
            return jsonify({"error": "No JSON data provided"}), 400

        prompt = (data.get("prompt") or "").strip()
        api_key = (data.get("api_key") or "").strip()
        models = data.get("models", [])

        if not prompt:
            return jsonify({"error": "Prompt is required"}), 400
        if not api_key:
            return jsonify({"error": "API key is required for multi-model comparison"}), 400
        if len(models) < 2:
            return jsonify({"error": "At least 2 models are required for comparison"}), 400

        results = []
        errors = []

        for model_name in models:
            response_text, error = call_llm(prompt, api_key, model_name.strip())
            if error:
                errors.append({"model": model_name, "error": error})
                continue

            report = pipeline.analyze(prompt, response_text)
            results.append({
                "response_index": len(results) + 1,
                "model_name": model_name,
                "response_text": response_text,
                "response_preview": response_text[:200] + "..." if len(response_text) > 200 else response_text,
                "reliability_score": report["scores"]["reliability_score"],
                "hallucination_score": report["scores"]["hallucination_score"],
                "confidence_score": report["scores"]["confidence_score"],
                "severity": report["scores"]["severity"],
                "issue_count": report["issue_count"],
                "summary": report["summary"],
                "full_report": report,
            })

        if not results:
            return jsonify({"error": "All model queries failed", "model_errors": errors}), 400

        results.sort(key=lambda x: x["reliability_score"], reverse=True)

        # Store comparison in history
        entry = {
            "id": str(uuid.uuid4()),
            "timestamp": datetime.now().isoformat(),
            "prompt": prompt,
            "response": f"[Multi-model comparison: {', '.join(m for m in models)}]",
            "scores": results[0]["full_report"]["scores"],
            "issue_count": results[0]["issue_count"],
            "summary": f"Compared {len(results)} models. Best: {results[0]['model_name']}",
        }
        history = load_history()
        history.insert(0, entry)
        history = history[:100]
        save_history(history)

        return jsonify({
            "prompt": prompt,
            "comparison_count": len(results),
            "results": results,
            "errors": errors,
            "best_model": results[0]["model_name"] if results else None,
            "best_response": results[0]["response_index"] if results else None,
            "recommendation": f"{results[0]['model_name']} produced the most reliable response (score: {results[0]['reliability_score']:.2%})" if results else "No successful comparisons",
        })

    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": f"Multi-model comparison failed: {str(e)}"}), 500


@app.route("/api/fix", methods=["POST"])
def fix_hallucinations():
    """
    Fix detected hallucinations in an analyzed response.
    Accepts annotated_response from a previous analysis and returns corrections.
    Optionally uses LLM for smart rewrites when api_key is provided.
    """
    try:
        data = request.get_json(silent=True)
        if not data:
            return jsonify({"error": "No JSON data provided"}), 400

        annotated = data.get("annotated_response", [])
        prompt = (data.get("prompt") or "").strip()
        api_key = (data.get("api_key") or "").strip() or DEFAULT_API_KEY or None
        model = (data.get("model") or "gpt-3.5-turbo").strip()

        if not annotated:
            return jsonify({"error": "No annotated response data provided"}), 400

        result = fixer.fix(annotated, prompt, api_key=api_key, model=model)
        return jsonify(result)

    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": f"Fix failed: {str(e)}"}), 500


@app.route("/api/health", methods=["GET"])
def health_check():
    """Health check endpoint."""
    return jsonify({"status": "ok", "timestamp": datetime.now().isoformat()})


if __name__ == "__main__":
    print("\n╔══════════════════════════════════════════════════════╗")
    print("║   🔍 Hallucination Detection System                 ║")
    print("║   Server running at http://localhost:8080            ║")
    print("╚══════════════════════════════════════════════════════╝\n")
    app.run(debug=True, port=8080)
