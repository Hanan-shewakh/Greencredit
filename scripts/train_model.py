"""Clean the raw loans, save the processed data, train the model and save it.

Owner: Hanan (AI & Data Analyst)
Run from the project folder, after scripts/get_data.py:

    python scripts/train_model.py
"""
import json
import sys
from pathlib import Path

import joblib
import pandas as pd
import sklearn

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src import model  # noqa: E402

PROCESSED = ROOT / "data" / "processed"
MODELS = ROOT / "models"


def main() -> None:
    raw = model.load_data()
    if raw["loan_ref"].duplicated().any():
        raise ValueError("Duplicate loan references in the raw data.")
    if not raw[model.TARGET].isin([0, 1]).all():
        raise ValueError("The target must be 0 or 1.")

    train_df, test_df = model.split(model.add_features(raw))
    PROCESSED.mkdir(parents=True, exist_ok=True)
    columns = ["loan_ref", *model.FEATURES, model.TARGET]
    train_df[columns].to_csv(PROCESSED / "train.csv", index=False)
    test_df[columns].to_csv(PROCESSED / "test.csv", index=False)

    fitted, metrics = model.train()
    MODELS.mkdir(exist_ok=True)
    joblib.dump(fitted, MODELS / "repayment_model.joblib", compress=3)
    info = {
        "model": model.CHOSEN,
        "target": model.TARGET,
        "features": model.FEATURES,
        "train_loans": len(train_df),
        "test_loans": len(test_df),
        "test_metrics": metrics,
        "scikit_learn_version": sklearn.__version__,
        "pandas_version": pd.__version__,
    }
    (MODELS / "metrics.json").write_text(json.dumps(info, indent=2), encoding="utf-8")
    print(pd.DataFrame(metrics).T.round(3).to_string())
    print(f"Saved {PROCESSED} and {MODELS / 'repayment_model.joblib'}")


if __name__ == "__main__":
    main()
