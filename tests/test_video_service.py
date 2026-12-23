import unittest
from unittest.mock import patch

from services.video_service import (
    create_video_session,
    get_completed_transcript,
    transcript_question_answer_pairs,
)


class VideoTranscriptTests(unittest.TestCase):
    def test_pairs_candidate_answers_with_interviewer_questions(self):
        messages = [
            {"sender": "ai", "message": "Welcome."},
            {"sender": "ai", "message": "What is dependency injection?"},
            {"sender": "user", "message": "It provides dependencies to objects."},
            {"sender": "ai", "message": "Good. Can you give an example?"},
            {"sender": "user", "message": "A service can receive a repository."},
        ]
        self.assertEqual(
            transcript_question_answer_pairs(messages),
            [
                {
                    "question": "Welcome.\nWhat is dependency injection?",
                    "answer": "It provides dependencies to objects.",
                },
                {
                    "question": "Good. Can you give an example?",
                    "answer": "A service can receive a repository.",
                },
            ],
        )

    def test_ignores_messages_without_text_or_known_speaker(self):
        messages = [
            {"sender": "ai", "message": "Question?"},
            {"sender": "system", "message": "Metadata"},
            {"sender": "user", "message": "Answer"},
        ]
        self.assertEqual(
            transcript_question_answer_pairs(messages),
            [{"question": "Question?", "answer": "Answer"}],
        )

    @patch("services.video_service._api_request")
    @patch("services.video_service.list_available_avatars")
    def test_creates_a_managed_agent_with_an_available_interviewer_avatar(
        self, list_avatars, api_request
    ):
        list_avatars.return_value = [
            {"id": "avatar-id", "name": "Technical Interviewer"}
        ]
        api_request.return_value = {"id": "agent-id"}
        session = create_video_session(
            "Backend Developer",
            {"skills": ["Python"]},
            "What is dependency injection?",
        )
        self.assertEqual(session["agent_id"], "agent-id")
        self.assertEqual(session["url"], "https://bey.chat/agent-id")
        request_payload = api_request.call_args.args[2]
        self.assertEqual(request_payload["avatar_id"], "avatar-id")
        self.assertIn("What is dependency injection?", request_payload["greeting"])

    @patch("services.video_service._api_request")
    def test_fetches_transcript_only_for_completed_interview(self, api_request):
        api_request.side_effect = [
            {
                "data": [
                    {
                        "id": "conversation-id",
                        "agent_id": "agent-id",
                        "status": {"type": "completed"},
                    }
                ],
                "has_more": False,
            },
            [{"sender": "ai", "message": "Question"}, {"sender": "user", "message": "Answer"}],
        ]
        transcript = get_completed_transcript("agent-id")
        self.assertEqual(len(transcript), 2)
        self.assertEqual(
            api_request.call_args.args[1],
            "/conversations/conversation-id/messages",
        )


if __name__ == "__main__":
    unittest.main()
