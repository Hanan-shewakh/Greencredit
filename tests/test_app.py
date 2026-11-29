"""Owner: Difi (Software Engineer). TODO: add tests for form validation and file uploads."""
import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parents[1] / "app" / "app.py"


class AppTests(unittest.TestCase):
    def test_app_loads_and_evaluates(self):
        app = AppTest.from_file(str(APP), default_timeout=60).run()
        self.assertFalse(app.exception)
        app.button[0].click().run()
        self.assertFalse(app.exception)
