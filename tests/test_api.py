"""End-to-end API and database tests using FastAPI TestClient and unittest."""

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path

# Configure isolated temporary database before importing the FastAPI app
_TMP_DIR = tempfile.TemporaryDirectory()
os.environ["DATA_DIR"] = _TMP_DIR.name
os.environ["DATABASE_PATH"] = str(Path(_TMP_DIR.name) / "test_bhashavidya.db")
os.environ["AI_PROVIDER"] = "offline"

from fastapi.testclient import TestClient  # noqa: E402
from backend.main import app  # noqa: E402


class TestBhashaVidyaAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.client_ctx = TestClient(app)
        cls.client = cls.client_ctx.__enter__()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.client_ctx.__exit__(None, None, None)
        _TMP_DIR.cleanup()

    def test_health_and_config(self) -> None:
        health = self.client.get("/api/health")
        self.assertEqual(health.status_code, 200)
        self.assertEqual(health.json()["status"], "ok")

        cfg = self.client.get("/api/config")
        self.assertEqual(cfg.status_code, 200)
        data = cfg.json()
        self.assertGreaterEqual(len(data["languages"]), 8)
        self.assertEqual(data["grades"], [1, 2, 3, 4, 5])

    def test_frontend_spa_served(self) -> None:
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)
        self.assertIn("BhashaVidya AI", resp.text)

    def test_realtime_translation_and_logging(self) -> None:
        resp = self.client.post(
            "/api/translate",
            json={
                "text": "Plants make their own food using sunlight.",
                "source_lang": "en",
                "target_lang": "kn",
                "grade_level": 3,
                "simplify_for_kids": True,
            },
        )
        self.assertEqual(resp.status_code, 200)
        body = resp.json()
        self.assertIn("ಸಸ್ಯಗಳು", body["translated_text"])
        self.assertTrue(len(body["key_vocabulary"]) >= 1)
        self.assertIsNotNone(body["log_id"])

    def test_websocket_live_translation(self) -> None:
        with self.client.websocket_connect("/ws/translate") as ws:
            ws.send_json(
                {
                    "text": "Good morning children",
                    "source_lang": "en",
                    "target_lang": "hi",
                    "grade_level": 2,
                }
            )
            data = ws.receive_json()
            self.assertIn("सुप्रभात", data["translated_text"])

    def test_lesson_lifecycle_and_quiz_submission(self) -> None:
        gen = self.client.post(
            "/api/lessons/generate",
            json={
                "topic": "Water Cycle",
                "subject": "Science",
                "grade_level": 4,
                "instruction_lang": "en",
                "mother_tongue": "ta",
                "include_quiz": True,
            },
        )
        self.assertEqual(gen.status_code, 200)
        lesson = gen.json()
        lesson_id = lesson["id"]
        self.assertGreaterEqual(len(lesson["vocabulary_bridge"]), 4)
        self.assertGreaterEqual(len(lesson["quiz"]), 3)

        quiz_resp = self.client.post(
            "/api/quiz/submit",
            json={
                "student_name": "Meera",
                "lesson_id": lesson_id,
                "score": 4,
                "total_questions": 4,
                "mother_tongue": "ta",
                "grade_level": 4,
            },
        )
        self.assertEqual(quiz_resp.status_code, 200)

        fetched = self.client.get(f"/api/lessons/{lesson_id}")
        self.assertEqual(fetched.status_code, 200)

        deleted = self.client.delete(f"/api/lessons/{lesson_id}")
        self.assertEqual(deleted.status_code, 200)
        self.assertTrue(deleted.json()["deleted"])

    def test_story_generation(self) -> None:
        resp = self.client.post(
            "/api/stories/generate",
            json={
                "theme": "Village Garden",
                "grade_level": 2,
                "mother_tongue": "kn",
                "bridge_lang": "en",
                "moral_focus": "Teamwork",
            },
        )
        self.assertEqual(resp.status_code, 200)
        story = resp.json()
        self.assertGreaterEqual(len(story["paragraphs"]), 2)
        self.assertGreaterEqual(len(story["comprehension_questions"]), 2)

    def test_flashcards_and_analytics(self) -> None:
        # Ensure at least one translation exists independently of test order
        self.client.post(
            "/api/translate",
            json={
                "text": "Water is essential for all living things.",
                "source_lang": "en",
                "target_lang": "te",
                "grade_level": 3,
            },
        )

        cards = self.client.get("/api/flashcards?mother_tongue=kn").json()
        self.assertGreaterEqual(len(cards), 5)

        created = self.client.post(
            "/api/flashcards",
            json={
                "category": "Nature",
                "grade_level": 1,
                "emoji": "🦋",
                "english_word": "Butterfly",
                "mother_tongue": "kn",
                "vernacular_word": "ಚಿಟ್ಟೆ",
                "transliteration": "Ciṭṭe",
                "example_sentence": "ಚಿಟ್ಟೆ ಹೂವಿನ ಮೇಲೆ ಕುಳಿತಿದೆ.",
            },
        )
        self.assertEqual(created.status_code, 200)
        card_id = created.json()["id"]

        patched = self.client.patch(
            f"/api/flashcards/{card_id}/mastery", json={"correct": True}
        )
        self.assertEqual(patched.status_code, 200)
        self.assertEqual(patched.json()["mastery_score"], 25)

        analytics = self.client.get("/api/analytics")
        self.assertEqual(analytics.status_code, 200)
        stats = analytics.json()
        self.assertGreaterEqual(stats["total_translations"], 1)
        self.assertGreaterEqual(stats["total_flashcards"], 18)


if __name__ == "__main__":
    unittest.main()
