"""What the review rule would have changed on loans the model never saw."""
import pandas as pd

from src import model


def test_loans(fitted, path=model.DATA) -> pd.DataFrame:
    """The 20% hold-out loans with their predicted repayment probability (p_repay)."""
    _, test = model.split(model.add_features(model.load_data(path)))
    return test.assign(p_repay=1 - fitted.predict_proba(test[model.FEATURES])[:, 1])


def simulate(test: pd.DataFrame, min_repayment: float, loss_given_default: float,
             margin: float) -> dict:
    """Assumes every loan held for review is declined."""
    held = test["p_repay"] < min_repayment
    bad = held & (test[model.TARGET] == 1)
    good = held & (test[model.TARGET] == 0)
    avoided = test.loc[bad, "amount_usd"].sum() * loss_given_default
    forgone = test.loc[good, "amount_usd"].sum() * margin
    kept = test.loc[~held]
    return {
        "loans": len(test), "held": int(held.sum()),
        "good_held": int(good.sum()), "bad_held": int(bad.sum()),
        "avoided_loss": float(avoided), "forgone_margin": float(forgone),
        "net": float(avoided - forgone),
        "default_rate_before": float(test[model.TARGET].mean()),
        "default_rate_after": float(kept[model.TARGET].mean()) if len(kept) else 0.0,
    }
