"""Owner: Difi (Software Engineer)."""
import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest

from src import model

APP = Path(__file__).resolve().parents[1] / "app" / "app.py"


@unittest.skipUnless(model.DATA.exists(), "Run: python scripts/get_data.py")
class AppTests(unittest.TestCase):
    def setUp(self):
        self.app = AppTest.from_file(str(APP), default_timeout=120).run()
        self.assertFalse(self.app.exception)

    def evaluate(self):
        self.app.button[0].click().run()
        self.assertFalse(self.app.exception)

    def labels(self):
        return [m.label for m in self.app.metric]

    def test_app_loads_and_evaluates(self):
        self.assertNotIn("GreenCredit Score", self.labels())
        self.evaluate()
        self.assertIn("GreenCredit Score", self.labels())
        self.assertIn("Green discount", self.app.success[0].value)

    def test_changed_input_clears_result(self):
        self.evaluate()
        amount = next(n for n in self.app.number_input if n.label == "Loan amount (USD)")
        amount.set_value(5000.0).run()
        self.assertNotIn("GreenCredit Score", self.labels())

    def test_estimates_need_verification(self):
        self.app.selectbox[0].select("Rural farm (estimates)").run()
        self.evaluate()
        self.assertTrue(any("Standard rate" in box.value for box in self.app.info))
        self.assertTrue(any("not verified" in c.value for c in self.app.caption))

    def test_two_unknown_values_go_to_review(self):
        for radio in list(self.app.radio)[:2]:
            radio.set_value("I don't know")
        self.app.run()
        self.evaluate()
        self.assertTrue(any("Human review" in box.value for box in self.app.warning))
