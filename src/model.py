"""Repayment risk model.

Owner: Hanan (AI & Data Analyst)
Run `python -m src.model` to print the test metrics.
"""
from pathlib import Path

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

DATA = Path(__file__).resolve().parents[1] / "data" / "raw" / "loans.csv"
TARGET = "defaulted"
# Left out on purpose: IDs and dates, gender, marital status, date of birth, province
# (fairness / not portable), disbursement channel, and the interest rate (the score is
# meant to inform it).
NUMERIC = ["amount_usd", "term_months", "monthly_income_usd", "existing_obligations",
           "months_at_employer", "num_dependents", "payment_to_income"]
CATEGORICAL = ["product_code", "payment_frequency", "loan_purpose",
               "employment_sector", "collateral_type"]
FEATURES = NUMERIC + CATEGORICAL
CHOSEN = "Gradient Boosting"  # Logistic Regression is the baseline


def load_data(path: Path = DATA) -> pd.DataFrame:
    """Read the loans. The text "None" in collateral_type is a real value, not a gap."""
    if not Path(path).exists():
        raise FileNotFoundError(f"{path} not found. Run: python scripts/get_data.py")
    return pd.read_csv(path, keep_default_na=False, na_values=[""])


def add_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["payment_to_income"] = df["amount_usd"] / df["term_months"] / df["monthly_income_usd"]
    for column in CATEGORICAL:
        df[column] = df[column].astype(object).where(df[column].notna(), "Missing").astype(str)
    return df


def split(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Same stratified 80/20 split every time, so the test loans stay unseen."""
    return train_test_split(df, test_size=0.2, stratify=df[TARGET], random_state=42)


def _pipeline(estimator) -> Pipeline:
    numeric = Pipeline([("impute", SimpleImputer(strategy="median", add_indicator=True)),
                        ("scale", StandardScaler())])
    categorical = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
    prepare = ColumnTransformer([("num", numeric, NUMERIC), ("cat", categorical, CATEGORICAL)])
    return Pipeline([("prepare", prepare), ("model", estimator)])


def train(path: Path = DATA) -> tuple[Pipeline, dict]:
    """Train the models. Return the chosen fitted model and a dict of test metrics."""
    train_df, test_df = split(add_features(load_data(path)))
    candidates = {
        "Logistic Regression": LogisticRegression(max_iter=3000),
        CHOSEN: HistGradientBoostingClassifier(
            max_depth=3, learning_rate=0.05, max_iter=200, random_state=42),
    }
    threshold = float(train_df[TARGET].mean())  # flag loans riskier than average
    metrics, fitted = {}, {}
    for name, estimator in candidates.items():
        pipe = _pipeline(estimator).fit(train_df[FEATURES], train_df[TARGET])
        p_default = pipe.predict_proba(test_df[FEATURES])[:, 1]
        flagged = p_default >= threshold
        metrics[name] = {
            "ROC-AUC": float(roc_auc_score(test_df[TARGET], p_default)),
            "Recall (defaults caught)": float(recall_score(test_df[TARGET], flagged)),
            "Precision": float(precision_score(test_df[TARGET], flagged)),
            "Brier score": float(brier_score_loss(test_df[TARGET], p_default)),
        }
        fitted[name] = pipe
    return fitted[CHOSEN], metrics


def predict_repayment(model: Pipeline, inputs: dict) -> float:
    """Return the probability of REPAYMENT (1 - probability of default), from 0 to 1."""
    row = add_features(pd.DataFrame([inputs]))
    return float(1 - model.predict_proba(row[FEATURES])[0, 1])


if __name__ == "__main__":
    _, results = train()
    print(pd.DataFrame(results).T.round(3).to_string())
    print(f"Dataset default rate: {load_data()[TARGET].mean():.1%}")
