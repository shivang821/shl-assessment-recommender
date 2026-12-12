import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from main import app


class ConversationTests(unittest.TestCase):
    client = TestClient(app)

    def chat(self, *contents):
        messages = [
            {"role": "user" if i % 2 == 0 else "assistant", "content": text}
            for i, text in enumerate(contents)
        ]
        response = self.client.post("/chat", json={"messages": messages})
        response.raise_for_status()
        return response.json()

    def test_health(self):
        self.assertEqual(self.client.get("/health").json(), {"status": "ok"})

    def test_named_assessment(self):
        result = self.chat("Please find Java 8 (New)")
        self.assertIn("Java 8 (New)", [item["name"] for item in result["recommendations"]])

    def test_compare_named_assessments(self):
        result = self.chat("Compare Java 8 (New) and Java Design Patterns (New)")
        self.assertIn("Java Design Patterns (New)", result["reply"])
        self.assertTrue(result["end_of_conversation"])

    def setUp(self):
        # Exercise the offline fallback without spending live model credits.
        patcher = patch("recommender.clarification.httpx.post", side_effect=OSError)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_edit_should_keep_previous_context(self):
        first = "Please find Java 8 (New)"
        initial = self.chat(first)
        updated = self.chat(first, initial["reply"], "Keep that and add a personality assessment")
        self.assertIn("Java 8 (New)", [item["name"] for item in updated["recommendations"]])

    def test_compare_common_abbreviations(self):
        result = self.chat("What is the difference between OPQ and GSA?")
        self.assertTrue(result["end_of_conversation"])
        self.assertIn("personality", result["reply"].lower())

    def test_role_and_skill_should_produce_a_shortlist(self):
        first = "I need an assessment"
        clarification = self.chat(first)
        self.assertFalse(clarification["end_of_conversation"])
        result = self.chat(first, clarification["reply"], "A mid-level Java developer with stakeholder skills")
        self.assertGreater(len(result["recommendations"]), 0)
