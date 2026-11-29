"""Owner: Hanan (AI & Data Analyst). Tests are skipped while the function is not written yet.

TODO: add tests for the green score, waste checks and invalid inputs.
"""
import unittest

from src import contract, scoring, service


def run_or_skip(test, function, *args):
    try:
        return function(*args)
    except NotImplementedError as exc:
        test.skipTest(str(exc))


class MLTests(unittest.TestCase):
    def test_final_score(self):
        self.assertAlmostEqual(run_or_skip(self, scoring.greencredit_score, 0.7, 0), 42)

    def test_safeguard(self):
        self.assertEqual(run_or_skip(self, scoring.decide, 90, 0.5), "human_review")

    def test_estimates_never_lower_the_decision(self):
        self.assertEqual(run_or_skip(self, scoring.decide, 30, 0.8, True), "standard_rate")

    def test_estimates_need_verification_for_discount(self):
        self.assertEqual(run_or_skip(self, scoring.decide, 90, 0.9, True), "standard_rate")

    def test_too_many_unknown_values(self):
        self.assertEqual(run_or_skip(self, scoring.decide, 80, 0.9, True, 2), "human_review")

    def test_evaluate_follows_contract(self):
        out = run_or_skip(self, service.evaluate, contract.EXAMPLE_INPUT)
        self.assertEqual(set(out), set(contract.OUTPUT_FIELDS))
