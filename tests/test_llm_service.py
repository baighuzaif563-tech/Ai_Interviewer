import unittest

from services.llm_service import _api_error_message


class LLMServiceErrorMessageTests(unittest.TestCase):
    def test_api_statuses_get_clear_guidance(self):
        self.assertIn("API key", _api_error_message(401))
        self.assertIn("rate-limiting", _api_error_message(429))
        self.assertIn("temporarily unavailable", _api_error_message(503))
        self.assertIn("Could not connect", _api_error_message(None))
        self.assertIn("HTTP 400", _api_error_message(400))


if __name__ == "__main__":
    unittest.main()
