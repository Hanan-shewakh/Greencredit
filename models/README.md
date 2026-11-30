# Trained model

`repayment_model.joblib` is a scikit-learn pipeline (cleaning, encoding and gradient
boosting). It returns the probability of default; repayment = 1 - default.
Test results are in `metrics.json`.

## Use it
Run from the project folder:

```python
import joblib
from src import contract, model

fitted = joblib.load("models/repayment_model.joblib")
print(model.predict_repayment(fitted, contract.EXAMPLE_INPUT))
```

Saved with scikit-learn 1.9.1. With another version, make the file again with
`python scripts/train_model.py`. Load joblib files only from sources you trust.

The app trains the same model when it starts, so it does not need this file.

## Limits
Synthetic data from Zimbabwe, moderate accuracy (ROC-AUC 0.688), fairness not tested.
It supports a loan officer and must not decide a loan on its own.
