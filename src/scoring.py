"""Green Score, GreenCredit Score, decision and recommendations.

Owner: Hanan (AI & Data Analyst) | Branch: ml | First version: 29 Nov 18:00
Input : applicant inputs + data/benchmarks.csv (see data/README.md).

TODO
- [ ] Compare usage per USD 1,000 revenue with the sector benchmark (0-100 per part)
- [ ] Combine energy, water, waste/recycling and renewables with written weights
- [ ] Final = 0.6 * repayment_probability * 100 + 0.4 * green_score
- [ ] Skip unknown (None) values and rescale the remaining weights
- [ ] Decision rules, in the order written in docs/contract.md
- [ ] One recommendation per weak green part
Done when: scoring tests in tests/test_ml.py pass.
"""


def green_score(inputs: dict, benchmarks) -> tuple[float, dict]:
    """Return (score 0-100, parts) where parts has the keys in contract.GREEN_PARTS."""
    raise NotImplementedError("TODO (ml): green score")


def greencredit_score(repayment_probability: float, green: float) -> float:
    raise NotImplementedError("TODO (ml): final score")


def decide(score: float, repayment_probability: float, estimated: bool = False,
           unknown_values: int = 0) -> str:
    """Return one of contract.DECISIONS."""
    raise NotImplementedError("TODO (ml): decision rules")


def recommend(green_parts: dict) -> list[str]:
    raise NotImplementedError("TODO (ml): recommendations")
