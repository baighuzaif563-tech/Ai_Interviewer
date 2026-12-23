import os
import unittest
from unittest.mock import patch

import app


class AppStartupTests(unittest.TestCase):
    def test_database_initialization_is_cached_across_streamlit_reruns(self):
        app.initialize_database.clear()
        try:
            with patch.dict("os.environ", {"DATABASE_URL": "sqlite:///startup-cache.db"}):
                with (
                    patch("app.database.validate_configuration") as validate_database,
                    patch("app.resume_storage.validate_configuration") as validate_storage,
                    patch("app.database.init_db") as init_db,
                ):
                    app.initialize_database(os.environ["DATABASE_URL"])
                    app.initialize_database(os.environ["DATABASE_URL"])

            validate_database.assert_called_once_with()
            validate_storage.assert_called_once_with()
            init_db.assert_called_once_with()
        finally:
            app.initialize_database.clear()


if __name__ == "__main__":
    unittest.main()
