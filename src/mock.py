"""SHARED FILE. Fake results so the app can be built before the model is ready.

These numbers are invented. Never show them in the demo or the pitch.
"""
from src.contract import INPUT_FIELDS


def mock_evaluate(inputs: dict) -> dict:
    missing = [f for f in INPUT_FIELDS if f not in inputs]
    if missing:
        raise ValueError(f"Missing inputs: {', '.join(missing)}")
    return {
        "repayment_probability": 0.80,
        "green_score": 50.0,
        "green_parts": {"energy": 50.0, "water": 50.0, "waste": 50.0, "renewable": 50.0},
        "greencredit_score": 68.0,
        "decision": "standard_rate",
        "recommendations": ["MOCK: improvement advice will appear here."],
    }
