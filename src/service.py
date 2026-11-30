"""The single entry point the app calls.

Owner: Hanan (AI & Data Analyst)
"""
import math
from functools import lru_cache
from numbers import Real

from src import contract, model, scoring


@lru_cache(maxsize=1)
def load_model():
    """Train once per process. Return (fitted model, metrics)."""
    return model.train()


def _number(inputs: dict, field: str, low: float, high: float = math.inf,
            above_low: bool = False, whole: bool = False) -> None:
    value = inputs[field]
    if isinstance(value, bool) or not isinstance(value, Real) or not math.isfinite(value):
        raise ValueError(f"{field} must be a number.")
    if whole and value != int(value):
        raise ValueError(f"{field} must be a whole number.")
    if value < low or value > high or (above_low and value == low):
        start = f"above {low}" if above_low else f"at least {low}"
        end = "" if high == math.inf else f" and at most {high}"
        raise ValueError(f"{field} must be {start}{end}.")


def validate(inputs: dict) -> None:
    """Raise ValueError with a readable message. Rules: docs/contract.md."""
    missing = [f for f in contract.INPUT_FIELDS if f not in inputs]
    if missing:
        raise ValueError(f"Missing inputs: {', '.join(missing)}")
    choices = {
        "loan_purpose": contract.PURPOSES, "employment_sector": contract.SECTORS,
        "collateral_type": contract.COLLATERAL, "payment_frequency": contract.FREQUENCIES,
    }
    for field, allowed in choices.items():
        if inputs[field] not in allowed:
            raise ValueError(f"{field} must be one of: {', '.join(allowed)}.")
    _number(inputs, "product_code", 0, 5, whole=True)
    _number(inputs, "amount_usd", 0, above_low=True)
    _number(inputs, "term_months", 1, 48, whole=True)
    _number(inputs, "monthly_income_usd", 0, above_low=True)
    for field in ("existing_obligations", "months_at_employer", "num_dependents"):
        _number(inputs, field, 0, whole=True)
    _number(inputs, "revenue_usd", 0, above_low=True)
    for field in contract.OPTIONAL_VALUES:
        if inputs[field] is not None:
            _number(inputs, field, 0)
    for field in ("recycled_pct", "renewable_pct"):
        _number(inputs, field, 0, 100)
    if not isinstance(inputs["estimated"], bool):
        raise ValueError("estimated must be True or False.")


def evaluate(inputs: dict) -> dict:
    """Score one applicant. Return exactly contract.OUTPUT_FIELDS."""
    validate(inputs)
    fitted, _ = load_model()
    clean = dict(inputs, product_code=int(inputs["product_code"]))
    probability = model.predict_repayment(fitted, clean)
    green, parts = scoring.green_score(clean, scoring.load_benchmarks())
    score = scoring.greencredit_score(probability, green)
    unknown = [f for f in contract.OPTIONAL_VALUES if inputs[f] is None]
    decision = scoring.decide(score, probability, inputs["estimated"], len(unknown))

    advice = scoring.recommend(parts)
    names = {"energy_kwh": "electricity", "water_m3": "water", "waste_kg": "waste"}
    if unknown:
        advice.append("Measure and add the unknown values: "
                      + ", ".join(names[f] for f in unknown) + ".")
    if (inputs["estimated"] or unknown) and score >= scoring.DISCOUNT_SCORE:
        advice.append("Ask a loan officer to verify the values to qualify for the discount.")
    return {
        "repayment_probability": probability,
        "green_score": green,
        "green_parts": parts,
        "greencredit_score": score,
        "decision": decision,
        "recommendations": advice,
    }
