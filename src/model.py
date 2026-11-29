"""Repayment risk model.

Owner: Hanan (AI & Data Analyst) | Branch: ml | First version: 29 Nov 18:00
Input : data/raw/loans.csv (run scripts/get_data.py). Target: `defaulted` (1 = default).
Output: a fitted model and its test metrics.

TODO
- [ ] Load data with keep_default_na=False, na_values=[""] so collateral "None" stays a value
- [ ] Choose features. Exclude IDs, dates, gender, marital status. Check for leakage
- [ ] Handle missing values inside a Pipeline (fit on train only)
- [ ] Stratified train/test split, fixed random_state
- [ ] Baseline: Logistic Regression. Then Gradient Boosting or XGBoost
- [ ] Report ROC-AUC, recall, precision, Brier score
Done when: `python -m src.model` prints the metrics.
"""
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data" / "raw" / "loans.csv"


def train(path: Path = DATA):
    """Train the models. Return the chosen fitted model and a dict of metrics."""
    raise NotImplementedError("TODO (ml): train the model")


def predict_repayment(model, inputs: dict) -> float:
    """Return the probability of REPAYMENT (1 - probability of default), from 0 to 1."""
    raise NotImplementedError("TODO (ml): predict one applicant")


if __name__ == "__main__":
    train()
