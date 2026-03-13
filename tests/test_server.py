"""Unit tests for the Flask server API endpoints (FR17-FR20)."""
import json
import unittest
from server import app


class TestServerAPI(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True

    # ── Health check ──
    def test_health_check(self):
        resp = self.app.get("/api/health")
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertEqual(data["status"], "ok")
        self.assertIn("timestamp", data)

    # ── Analyze endpoint (FR6, FR15, FR16, FR17) ──
    def test_analyze_with_response(self):
        resp = self.app.post("/api/analyze", json={
            "prompt": "What is Python?",
            "response": "Python is a programming language created in 1991."
        })
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertIn("scores", data)
        self.assertIn("analysis_details", data)
        self.assertIn("analysis_id", data)

    def test_analyze_missing_prompt(self):
        resp = self.app.post("/api/analyze", json={
            "response": "Some response text"
        })
        self.assertEqual(resp.status_code, 400)
        data = json.loads(resp.data)
        self.assertIn("error", data)

    def test_analyze_missing_response_and_key(self):
        resp = self.app.post("/api/analyze", json={
            "prompt": "What is Python?"
        })
        self.assertEqual(resp.status_code, 400)

    def test_analyze_empty_body(self):
        resp = self.app.post("/api/analyze",
                             data="",
                             content_type="application/json")
        self.assertIn(resp.status_code, (400, 500))
        data = json.loads(resp.data)
        self.assertIn("error", data)

    # ── History endpoints (FR18) ──
    def test_get_history(self):
        resp = self.app.get("/api/history")
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertIsInstance(data, list)

    def test_history_entry_not_found(self):
        resp = self.app.get("/api/history/nonexistent-id")
        self.assertEqual(resp.status_code, 404)

    # ── Compare endpoint (FR19) ──
    def test_compare_with_valid_data(self):
        resp = self.app.post("/api/compare", json={
            "prompt": "What is Python?",
            "responses": [
                "Python is a programming language.",
                "Python is a snake found in Asia and Africa."
            ]
        })
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertIn("results", data)
        self.assertEqual(data["comparison_count"], 2)
        self.assertIn("best_response", data)

    def test_compare_needs_two_responses(self):
        resp = self.app.post("/api/compare", json={
            "prompt": "What is Python?",
            "responses": ["Only one response"]
        })
        self.assertEqual(resp.status_code, 400)

    def test_compare_missing_prompt(self):
        resp = self.app.post("/api/compare", json={
            "responses": ["Resp 1", "Resp 2"]
        })
        self.assertEqual(resp.status_code, 400)

    # ── Multi-model compare endpoint (FR19) ──
    def test_compare_models_needs_api_key(self):
        resp = self.app.post("/api/compare-models", json={
            "prompt": "What is Python?",
            "models": ["gpt-3.5-turbo", "gpt-4"]
        })
        self.assertEqual(resp.status_code, 400)
        data = json.loads(resp.data)
        self.assertIn("error", data)

    def test_compare_models_needs_two_models(self):
        resp = self.app.post("/api/compare-models", json={
            "prompt": "What is Python?",
            "api_key": "test-key",
            "models": ["gpt-3.5-turbo"]
        })
        self.assertEqual(resp.status_code, 400)

    # ── Serves frontend ──
    def test_serves_index(self):
        resp = self.app.get("/")
        self.assertEqual(resp.status_code, 200)

    # ── Error handling (FR20) ──
    def test_analyze_returns_json_error(self):
        resp = self.app.post("/api/analyze", json={"prompt": ""})
        self.assertEqual(resp.status_code, 400)
        data = json.loads(resp.data)
        self.assertIn("error", data)


if __name__ == "__main__":
    unittest.main()
