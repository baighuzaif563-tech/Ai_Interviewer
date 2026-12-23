import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import database
from services import auth_service


class DatabaseAuthTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.previous_url = os.environ.get("DATABASE_URL")
        os.environ["DATABASE_URL"] = "sqlite:///" + str(
            Path(self.temp_dir.name) / "test.db"
        )
        database.init_db()

    def tearDown(self):
        if self.previous_url is None:
            os.environ.pop("DATABASE_URL", None)
        else:
            os.environ["DATABASE_URL"] = self.previous_url
        self.temp_dir.cleanup()

    def test_registration_login_and_password_hashing(self):
        user = auth_service.register_user("Candidate", "test@example.com", "password123")
        self.assertNotEqual(user["password_hash"], "password123")
        self.assertEqual(
            auth_service.login_user("TEST@example.com", "password123")["id"],
            user["id"],
        )
        self.assertIsNone(auth_service.login_user("test@example.com", "incorrect"))

    def test_duplicate_email_is_rejected_case_insensitively(self):
        auth_service.register_user("Candidate", "test@example.com", "password123")
        with self.assertRaisesRegex(ValueError, "already exists"):
            auth_service.register_user("Other", "TEST@example.com", "password123")

    def test_user_cannot_create_interview_with_another_users_resume(self):
        first = auth_service.register_user("First", "first@example.com", "password123")
        second = auth_service.register_user("Second", "second@example.com", "password123")
        resume_id = database.add_resume(
            first["id"], "resume.pdf", "", "resume text", '{"skills": []}'
        )
        with self.assertRaises(ValueError):
            database.create_interview(second["id"], resume_id, "Backend Developer", "Text")

    def test_resume_deletion_cascades_to_interviews(self):
        user = auth_service.register_user("Candidate", "candidate@example.com", "password123")
        resume_id = database.add_resume(
            user["id"], "resume.pdf", "", "resume text", '{"skills": []}'
        )
        interview_id = database.create_interview(
            user["id"], resume_id, "Backend Developer", "Text"
        )
        database.delete_resume(user["id"], resume_id)
        self.assertIsNone(database.get_interview(user["id"], interview_id))

    def test_video_interview_saves_provider_agent_id(self):
        user = auth_service.register_user("Candidate", "video@example.com", "password123")
        resume_id = database.add_resume(
            user["id"], "resume.pdf", "", "resume text", '{"skills": []}'
        )
        interview_id = database.create_interview(
            user["id"], resume_id, "Backend Developer", "Video"
        )
        database.set_provider_agent(interview_id, user["id"], "provider-agent-id")
        self.assertEqual(
            database.get_interview(user["id"], interview_id)["provider_agent_id"],
            "provider-agent-id",
        )

    def test_duplicate_answer_submission_does_not_replace_saved_response(self):
        user = auth_service.register_user(
            "Candidate", "duplicate@example.com", "password123"
        )
        resume_id = database.add_resume(
            user["id"], "resume.pdf", "", "resume text", '{"skills": []}'
        )
        interview_id = database.create_interview(
            user["id"], resume_id, "Backend Developer", "Text"
        )
        question_id = database.add_question(
            interview_id, "Test question?", "Testing", "Medium", 1
        )
        evaluation = {
            "score": 7,
            "feedback": "Good.",
            "ideal_answer": "Example answer.",
            "evaluation_json": "{}",
        }
        database.add_response(
            question_id, interview_id, "First answer", evaluation
        )

        with self.assertRaises(database.DuplicateResponseError):
            database.add_response(
                question_id, interview_id, "Duplicate answer", evaluation
            )

        question = database.get_interview_bundle(user["id"], interview_id)["questions"][0]
        self.assertEqual(question["answer_text"], "First answer")

    def test_production_database_schema_uses_postgresql(self):
        class FakeCursor:
            rowcount = 1

            def fetchall(self):
                return []

        class FakeConnection:
            def __init__(self):
                self.statements = []
                self.parameters = []

            def execute(self, query, parameters=()):
                self.statements.append(query)
                self.parameters.append(parameters)
                return FakeCursor()

            def commit(self):
                pass

            def rollback(self):
                pass

            def close(self):
                pass

        connection = FakeConnection()
        with (
            patch.dict(
                "os.environ",
                {
                    "APP_ENV": "production",
                    "DATABASE_URL": "postgresql://user:password@db.example.com/app",
                },
            ),
            patch("database.psycopg.connect", return_value=connection),
        ):
            database.validate_configuration()
            database.init_db()

        schema = "\n".join(connection.statements)
        self.assertEqual(
            connection.statements[0],
            "SELECT pg_advisory_xact_lock(%s)",
        )
        self.assertEqual(
            connection.parameters[0],
            (database.POSTGRES_SCHEMA_LOCK_KEY,),
        )
        self.assertIn("email TEXT NOT NULL", schema)
        self.assertIn("ON users (LOWER(email))", schema)
        self.assertIn("ADD COLUMN IF NOT EXISTS provider_agent_id", schema)
        self.assertIn("created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP", schema)
        self.assertNotIn("COLLATE NOCASE", schema)
        database._ConnectionAdapter(connection, True).execute(
            "SELECT ?", ("parameter",)
        )
        self.assertEqual(connection.statements[-1], "SELECT %s")
        self.assertEqual(connection.parameters[-1], ("parameter",))


if __name__ == "__main__":
    unittest.main()
