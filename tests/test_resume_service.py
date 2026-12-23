import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import database
from services import auth_service, resume_service


class ResumeServiceTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.previous_url = os.environ.get("DATABASE_URL")
        self.previous_directory = os.getcwd()
        os.environ["DATABASE_URL"] = "sqlite:///" + str(
            Path(self.temp_dir.name) / "resume-test.db"
        )
        os.chdir(self.temp_dir.name)
        database.init_db()
        self.user = auth_service.register_user(
            "Candidate", "resume-test@example.com", "password123"
        )

    def tearDown(self):
        os.chdir(self.previous_directory)
        if self.previous_url is None:
            os.environ.pop("DATABASE_URL", None)
        else:
            os.environ["DATABASE_URL"] = self.previous_url
        self.temp_dir.cleanup()

    @patch("services.resume_service.analyze_resume")
    @patch("services.resume_service.PdfReader")
    def test_analysis_is_saved_as_json_text(self, pdf_reader, analyze_resume):
        page = Mock()
        page.extract_text.return_value = "Candidate knows Python."
        reader = Mock()
        reader.is_encrypted = False
        reader.pages = [page]
        pdf_reader.return_value = reader
        parsed_data = {
            "skills": ["Python"],
            "projects": [],
            "experience": [],
            "education": [],
            "languages": [],
            "frameworks": [],
            "tools": [],
        }
        analyze_resume.return_value = parsed_data

        resume_service.process_resume(
            self.user["id"], "resume.pdf", b"%PDF-1.4 mock PDF contents"
        )

        saved = database.list_resumes(self.user["id"])
        self.assertEqual(len(saved), 1)
        self.assertEqual(json.loads(saved[0]["parsed_data"]), parsed_data)


if __name__ == "__main__":
    unittest.main()
