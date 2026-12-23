import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest


class AppNavigationTests(unittest.TestCase):
    def test_live_demo_generates_question_without_login_or_interview_record(self):
        question = {
            "question": "How would you design a reliable API?",
            "topic": "API design",
            "difficulty": "Medium",
            "reason": "Sample reason",
        }
        with tempfile.TemporaryDirectory() as temp_dir:
            previous_url = os.environ.get("DATABASE_URL")
            os.environ["DATABASE_URL"] = "sqlite:///" + str(
                Path(temp_dir) / "demo-test.db"
            )
            try:
                app = AppTest.from_file(
                    str(Path(__file__).resolve().parents[1] / "app.py")
                )
                with (
                    patch(
                        "services.llm_service.generate_question",
                        return_value=question,
                    ) as generate,
                    patch("database.create_interview") as create_interview,
                ):
                    app.run()
                    next(
                        button
                        for button in app.button
                        if button.label == "Generate demo question"
                    ).click().run()

                self.assertNotIn("user", app.session_state)
                self.assertEqual(
                    app.session_state["demo_session"]["questions"][0]["question"],
                    "How would you design a reliable API?",
                )
                generate.assert_called_once()
                create_interview.assert_not_called()
                self.assertEqual(len(app.exception), 0)
            finally:
                if previous_url is None:
                    os.environ.pop("DATABASE_URL", None)
                else:
                    os.environ["DATABASE_URL"] = previous_url

    def test_live_demo_caps_question_generation_per_session(self):
        question = {
            "question": "How would you design a reliable API?",
            "topic": "API design",
            "difficulty": "Medium",
            "reason": "Sample reason",
        }
        with tempfile.TemporaryDirectory() as temp_dir:
            previous_url = os.environ.get("DATABASE_URL")
            os.environ["DATABASE_URL"] = "sqlite:///" + str(
                Path(temp_dir) / "demo-limit-test.db"
            )
            try:
                app = AppTest.from_file(
                    str(Path(__file__).resolve().parents[1] / "app.py")
                )
                with patch(
                    "services.llm_service.generate_question",
                    return_value=question,
                ) as generate:
                    app.run()
                    for _ in range(4):
                        next(
                            button
                            for button in app.button
                            if button.label == "Generate demo question"
                        ).click().run()

                self.assertEqual(generate.call_count, 3)
                self.assertEqual(app.session_state["demo_questions_used"], 3)
                self.assertTrue(
                    any(
                        "reached its question limit" in warning.value
                        for warning in app.warning
                    )
                )
                self.assertEqual(len(app.exception), 0)
            finally:
                if previous_url is None:
                    os.environ.pop("DATABASE_URL", None)
                else:
                    os.environ["DATABASE_URL"] = previous_url

    def test_live_demo_requires_consent_before_sending_an_answer_to_groq(self):
        question = {
            "question": "How would you design a reliable API?",
            "topic": "API design",
            "difficulty": "Medium",
            "reason": "Sample reason",
        }
        evaluation = {
            "score": 8,
            "feedback": "A clear answer.",
            "strengths": ["Good structure"],
            "improvement_suggestions": ["Add an example"],
            "ideal_answer": "A sample ideal answer.",
        }
        with tempfile.TemporaryDirectory() as temp_dir:
            previous_url = os.environ.get("DATABASE_URL")
            os.environ["DATABASE_URL"] = "sqlite:///" + str(
                Path(temp_dir) / "demo-consent-test.db"
            )
            try:
                app = AppTest.from_file(
                    str(Path(__file__).resolve().parents[1] / "app.py")
                )
                with (
                    patch(
                        "services.llm_service.generate_question",
                        return_value=question,
                    ) as generate,
                    patch(
                        "services.llm_service.evaluate_answer",
                        return_value=evaluation,
                    ) as evaluate,
                ):
                    app.run()
                    next(
                        button
                        for button in app.button
                        if button.label == "Generate demo question"
                    ).click().run()
                    next(
                        field
                        for field in app.text_area
                        if field.label == "Your sample answer"
                    ).set_value("I would add validation and database transactions.").run()
                    next(
                        button
                        for button in app.button
                        if button.label == "Evaluate my answer"
                    ).click().run()

                    evaluate.assert_not_called()
                    self.assertTrue(
                        any(
                            "Please confirm before sending" in error.value
                            for error in app.error
                        )
                    )

                    app.checkbox[0].check().run()
                    next(
                        button
                        for button in app.button
                        if button.label == "Evaluate my answer"
                    ).click().run()

                    evaluate.assert_called_once()
                    self.assertEqual(
                        app.session_state["demo_session"]["questions"][0]["evaluation"]["score"],
                        8,
                    )
                    next(
                        button
                        for button in app.button
                        if button.label == "Generate an adaptive follow-up"
                    ).click().run()

                self.assertEqual(
                    len(app.session_state["demo_session"]["questions"]),
                    2,
                )
                self.assertEqual(generate.call_args_list[-1].args[3], "Hard")
                self.assertEqual(len(app.exception), 0)
            finally:
                if previous_url is None:
                    os.environ.pop("DATABASE_URL", None)
                else:
                    os.environ["DATABASE_URL"] = previous_url

    def test_authenticated_pages_render_without_errors(self):
        pages = [
            "Dashboard",
            "Resume Management",
            "Start Interview",
            "Current Interview",
            "Interview History",
            "Profile Management",
        ]
        with tempfile.TemporaryDirectory() as temp_dir:
            previous_url = os.environ.get("DATABASE_URL")
            os.environ["DATABASE_URL"] = "sqlite:///" + str(
                Path(temp_dir) / "pages-test.db"
            )
            try:
                for page in pages:
                    app = AppTest.from_file(
                        str(Path(__file__).resolve().parents[1] / "app.py")
                    )
                    app.session_state["user"] = {
                        "id": "user-id",
                        "name": "Candidate",
                        "email": "candidate@example.com",
                    }
                    app.session_state["page"] = page
                    app.run()
                    self.assertEqual(
                        len(app.exception),
                        0,
                        f"Unexpected error while rendering {page}",
                    )
            finally:
                if previous_url is None:
                    os.environ.pop("DATABASE_URL", None)
                else:
                    os.environ["DATABASE_URL"] = previous_url

    def test_authenticated_navigation_opens_selected_page(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            previous_url = os.environ.get("DATABASE_URL")
            os.environ["DATABASE_URL"] = "sqlite:///" + str(
                Path(temp_dir) / "navigation-test.db"
            )
            try:
                app = AppTest.from_file(
                    str(Path(__file__).resolve().parents[1] / "app.py")
                )
                app.session_state["user"] = {
                    "id": "user-id",
                    "name": "Candidate",
                    "email": "candidate@example.com",
                }
                app.run()
                next(
                    button for button in app.button if button.label == "History"
                ).click().run()

                self.assertEqual(app.session_state["page"], "Interview History")
                self.assertTrue(
                    any(
                        "Interview history" in item.value
                        for item in app.markdown
                    )
                )
                self.assertEqual(len(app.exception), 0)
            finally:
                if previous_url is None:
                    os.environ.pop("DATABASE_URL", None)
                else:
                    os.environ["DATABASE_URL"] = previous_url

    def test_unauthenticated_user_sees_landing_page_and_existing_auth_forms(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            previous_url = os.environ.get("DATABASE_URL")
            os.environ["DATABASE_URL"] = "sqlite:///" + str(
                Path(temp_dir) / "landing-test.db"
            )
            try:
                app = AppTest.from_file(
                    str(Path(__file__).resolve().parents[1] / "app.py")
                )
                app.run()

                landing_markup = "\n".join(item.value for item in app.markdown)
                self.assertIn("Ace Your Next", landing_markup)
                self.assertIn("Resume-based interviews", landing_markup)
                self.assertIn('href="#demo"', landing_markup)
                self.assertIn('href="#auth"', landing_markup)
                self.assertTrue(any(button.label == "Log in" for button in app.button))
                self.assertTrue(
                    any(button.label == "Create account" for button in app.button)
                )
                self.assertEqual(len(app.exception), 0)
            finally:
                if previous_url is None:
                    os.environ.pop("DATABASE_URL", None)
                else:
                    os.environ["DATABASE_URL"] = previous_url

    def test_starting_interview_opens_the_first_question(self):
        interview_bundle = {
            "interview": {
                "id": "interview-id",
                "job_role": "Software Engineer",
                "interview_mode": "Text",
                "status": "Active",
                "provider_agent_id": None,
            },
            "questions": [
                {
                    "id": "question-id",
                    "question_text": "Test interview question?",
                    "answer_text": None,
                }
            ],
            "report_data": None,
        }
        with tempfile.TemporaryDirectory() as temp_dir:
            previous_url = os.environ.get("DATABASE_URL")
            os.environ["DATABASE_URL"] = "sqlite:///" + str(
                Path(temp_dir) / "app-test.db"
            )
            try:
                app = AppTest.from_file(
                    str(Path(__file__).resolve().parents[1] / "app.py")
                )
                app.session_state["user"] = {
                    "id": "user-id",
                    "name": "Candidate",
                    "email": "candidate@example.com",
                }
                app.session_state["page"] = "Start Interview"
                with (
                    patch(
                        "database.list_resumes",
                        return_value=[
                            {
                                "id": "resume-id",
                                "file_name": "resume.pdf",
                                "parsed_data": "{}",
                                "created_at": "today",
                            }
                        ],
                    ),
                    patch(
                        "services.interview_service.start_interview",
                        return_value="interview-id",
                    ),
                    patch(
                        "services.interview_service.get_interview",
                        return_value=interview_bundle,
                    ),
                    patch(
                        "services.interview_service.ensure_current_question",
                        return_value=interview_bundle,
                    ),
                ):
                    app.run()
                    start_button = next(
                        button
                        for button in app.button
                        if button.label == "Start interview"
                    )
                    start_button.click().run()

                self.assertTrue(
                    any(
                        "Software Engineer interview" in item.value
                        for item in app.markdown
                    )
                )
                self.assertTrue(
                    any(
                        "Test interview question?" in heading.value
                        for heading in app.subheader
                    )
                )
                self.assertEqual(len(app.exception), 0)
            finally:
                if previous_url is None:
                    os.environ.pop("DATABASE_URL", None)
                else:
                    os.environ["DATABASE_URL"] = previous_url


if __name__ == "__main__":
    unittest.main()
