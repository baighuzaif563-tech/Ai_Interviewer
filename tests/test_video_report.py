import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import database
from services import auth_service, report_service


class VideoReportTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.previous_url = os.environ.get("DATABASE_URL")
        os.environ["DATABASE_URL"] = "sqlite:///" + str(
            Path(self.temp_dir.name) / "video-test.db"
        )
        database.init_db()

    def tearDown(self):
        if self.previous_url is None:
            os.environ.pop("DATABASE_URL", None)
        else:
            os.environ["DATABASE_URL"] = self.previous_url
        self.temp_dir.cleanup()

    @patch("services.report_service.generate_report")
    @patch("services.report_service.evaluate_answer")
    @patch("services.report_service.get_completed_transcript")
    def test_completed_video_transcript_is_evaluated_and_saved(
        self, get_transcript, evaluate, generate_report
    ):
        user = auth_service.register_user(
            "Candidate", "video-report@example.com", "password123"
        )
        resume_id = database.add_resume(
            user["id"], "resume.pdf", "", "resume text", '{"skills": ["Python"]}'
        )
        interview_id = database.create_interview(
            user["id"], resume_id, "Backend Developer", "Video"
        )
        database.set_provider_agent(interview_id, user["id"], "provider-agent")
        database.add_question(
            interview_id, "What is a transaction?", "Databases", "Medium", 1
        )
        get_transcript.return_value = [
            {"sender": "ai", "message": "Welcome. What is a transaction?"},
            {"sender": "user", "message": "A group of database operations."},
            {"sender": "ai", "message": "Why use one in an API?"},
            {"sender": "user", "message": "To keep related updates consistent."},
        ]
        evaluate.return_value = {
            "score": 8,
            "feedback": "Good answer.",
            "ideal_answer": "A complete answer.",
        }
        generate_report.return_value = {
            "strengths": ["Clear explanation"],
            "weaknesses": ["Add examples"],
            "recommendations": ["Practice API scenarios"],
            "topic_scores": [],
            "performance_summary": "Good performance.",
            "final_assessment": "Keep practising.",
        }

        report = report_service.complete_video_interview(user["id"], interview_id)

        self.assertEqual(report["overall_score"], 80)
        self.assertEqual(report["questions_attempted"], 2)
        self.assertEqual(evaluate.call_count, 2)
        bundle = database.get_interview_bundle(user["id"], interview_id)
        self.assertEqual(bundle["interview"]["status"], "Completed")
        self.assertEqual(len(bundle["questions"]), 2)
        self.assertEqual(
            bundle["questions"][1]["question_text"],
            "Why use one in an API?",
        )


if __name__ == "__main__":
    unittest.main()
