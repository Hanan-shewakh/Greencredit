"""Owner: Hanan (AI & Data Analyst)."""
import unittest

import pandas as pd

from src import contract, estimates, model, scoring, service, waste

DATA_MISSING = "Run: python scripts/get_data.py"


class ScoringTests(unittest.TestCase):
    def setUp(self):
        self.benchmarks = scoring.load_benchmarks()

    def score(self, **changes):
        return scoring.green_score(dict(contract.EXAMPLE_INPUT, **changes), self.benchmarks)

    def test_final_score(self):
        self.assertAlmostEqual(scoring.greencredit_score(0.7, 0), 42)

    def test_green_parts(self):
        score, parts = self.score()
        self.assertEqual(set(parts), set(contract.GREEN_PARTS))
        self.assertTrue(0 <= score <= 100)

    def test_more_usage_never_scores_higher(self):
        self.assertLess(self.score(energy_kwh=2000.0)[0], self.score(energy_kwh=100.0)[0])

    def test_unknown_is_not_zero(self):
        score, parts = self.score(energy_kwh=None)
        self.assertIsNone(parts["energy"])
        known = {k: v for k, v in parts.items() if v is not None}
        self.assertTrue(min(known.values()) <= score <= max(known.values()))

    def test_decision_rules(self):
        cases = [
            ((90, 0.5), "human_review"),             # repayment safeguard
            ((30, 0.8, True), "standard_rate"),      # estimates never lower the decision
            ((90, 0.9, True), "standard_rate"),      # discount needs verification
            ((80, 0.9, True, 2), "human_review"),    # too many unknown values
            ((80, 0.9, False, 1), "standard_rate"),
            ((75, 0.9), "green_discount"),
            ((50, 0.9), "standard_rate"),
            ((49.9, 0.9), "human_review"),
        ]
        for arguments, expected in cases:
            with self.subTest(arguments=arguments):
                self.assertEqual(scoring.decide(*arguments), expected)

    def test_recommend_only_weak_parts(self):
        parts = {"energy": 90.0, "water": 20.0, "waste": None, "renewable": 79.0}
        advice = scoring.recommend(parts)
        self.assertEqual(len(advice), 2)
        self.assertIn("water", advice[0])


class WasteTests(unittest.TestCase):
    def bills(self, usage):
        return pd.DataFrame({
            "month": [f"2025-{i + 1:02d}-01" for i in range(len(usage))],
            "utility": "Water", "usage": usage, "cost_usd": [u * 2 for u in usage]})

    def test_bill_spike(self):
        result = waste.check_bills(self.bills([100, 100, 100, 200]))
        self.assertEqual(result["flag"].tolist(), [False, False, False, True])
        self.assertAlmostEqual(result["excess_cost_usd"].sum(), 200)

    def test_purchases(self):
        rows = [["2026-01-01", "A", "Box", 10, 1.0], ["2026-01-02", "B", "Box", 10, 1.0],
                ["2026-01-03", "C", "Box", 10, 2.0], ["2026-01-02", "B", "Box", 10, 1.0]]
        result = waste.check_purchases(pd.DataFrame(rows, columns=contract.PURCHASE_COLUMNS))
        self.assertEqual(result["issue"].tolist(), ["", "", "Overpriced", "Possible duplicate"])
        self.assertAlmostEqual(result["potential_saving_usd"].sum(), 20)

    def test_sample_files(self):
        data = scoring.BENCHMARKS.parent
        bills = waste.check_bills(pd.read_csv(data / "sample_bills.csv"))
        purchases = waste.check_purchases(pd.read_csv(data / "sample_purchases.csv"))
        self.assertGreater(bills["flag"].sum(), 0)
        self.assertGreater((purchases["issue"] != "").sum(), 0)

    def test_bad_files(self):
        bad = [pd.DataFrame({"month": ["2025-01-01"]}), self.bills([]),
               self.bills([1]).assign(usage="abc"), self.bills([1]).assign(usage=-1),
               self.bills([1]).assign(month="not a date")]
        for frame in bad:
            with self.assertRaises(ValueError):
                waste.check_bills(frame)


class EstimateTests(unittest.TestCase):
    def test_conversions(self):
        self.assertAlmostEqual(estimates.energy_from_spend(10, 0.1), 100)
        self.assertAlmostEqual(estimates.water_from_containers(30, 20), 2.6)
        self.assertAlmostEqual(estimates.waste_from_bags(3, 10), 130)
        with self.assertRaises(ValueError):
            estimates.energy_from_spend(10, 0)


class ValidationTests(unittest.TestCase):
    def test_invalid_inputs(self):
        changes = [{"amount_usd": 0}, {"term_months": 49}, {"term_months": 1.5},
                   {"revenue_usd": -1}, {"energy_kwh": -1}, {"recycled_pct": 101},
                   {"employment_sector": "Mining"}, {"estimated": "yes"},
                   {"product_code": 6}, {"monthly_income_usd": float("nan")}]
        for change in changes:
            with self.subTest(change=change), self.assertRaises(ValueError):
                service.validate(dict(contract.EXAMPLE_INPUT, **change))

    def test_missing_input(self):
        with self.assertRaisesRegex(ValueError, "Missing inputs"):
            service.validate({})


@unittest.skipUnless(model.DATA.exists(), DATA_MISSING)
class ServiceTests(unittest.TestCase):
    def test_evaluate_follows_contract(self):
        out = service.evaluate(contract.EXAMPLE_INPUT)
        self.assertEqual(set(out), set(contract.OUTPUT_FIELDS))
        self.assertIn(out["decision"], contract.DECISIONS)
        self.assertTrue(0 <= out["repayment_probability"] <= 1)

    def test_unknown_values(self):
        out = service.evaluate(dict(contract.EXAMPLE_INPUT, energy_kwh=None, water_m3=None,
                                    estimated=True))
        self.assertEqual(out["decision"], "human_review")

    def test_collateral_none_is_a_value(self):
        self.assertIn("None", set(model.load_data()["collateral_type"]))


if __name__ == "__main__":
    unittest.main()
