"""Green Score, GreenCredit Score, decision and recommendations.

Owner: Hanan (AI & Data Analyst)
These are written rules, not a trained model.
"""
from pathlib import Path

import pandas as pd

from src.contract import GREEN_PARTS

BENCHMARKS = Path(__file__).resolve().parents[1] / "data" / "benchmarks.csv"
GREEN_WEIGHTS = {"energy": 0.30, "water": 0.25, "waste": 0.25, "renewable": 0.20}
REPAYMENT_WEIGHT, GREEN_WEIGHT = 0.6, 0.4
MIN_REPAYMENT = 0.60  # below this, a high Green Score cannot approve a loan on its own
DISCOUNT_SCORE, STANDARD_SCORE = 75, 50
GOOD_PART = 80  # a green part below this gets a recommendation
ADVICE = {
    "energy": "Cut electricity use: efficient motors and lighting, switch off idle equipment.",
    "water": "Cut water use: fix leaks, meter usage, reuse process water.",
    "waste": "Reduce and sort waste, sell or recycle reusable material.",
    "renewable": "Move part of the power supply to solar.",
}


def load_benchmarks(path: Path = BENCHMARKS) -> pd.DataFrame:
    """Monthly usage per USD 1,000 of revenue, indexed by sector."""
    return pd.read_csv(path).set_index("sector")


def intensity_score(actual: float, benchmark: float) -> float:
    """100 at half the benchmark or less, 66.7 at the benchmark, 0 at double or more."""
    if actual < 0 or not benchmark > 0:
        raise ValueError("Usage cannot be negative and benchmarks must be above zero.")
    return float(min(100, max(0, (2 - actual / benchmark) / 1.5 * 100)))


def _weighted(parts: dict) -> dict:
    """Weights of the known parts, rescaled to add up to 1."""
    known = {k: GREEN_WEIGHTS[k] for k, v in parts.items() if v is not None}
    total = sum(known.values())
    return {k: w / total for k, w in known.items()}


def green_score(inputs: dict, benchmarks: pd.DataFrame) -> tuple[float, dict]:
    """Return (score 0-100, parts). Unknown usage gives a None part, never a zero."""
    if inputs["revenue_usd"] <= 0:
        raise ValueError("Monthly revenue must be above zero.")
    table = benchmarks.set_index("sector") if "sector" in benchmarks.columns else benchmarks
    sector = inputs["employment_sector"]
    if sector not in table.index:
        raise ValueError(f"No benchmark for sector: {sector}")
    bench, per = table.loc[sector], inputs["revenue_usd"] / 1000

    def usage_score(field: str):
        value = inputs[field]
        return None if value is None else intensity_score(value / per, bench[field])

    waste = usage_score("waste_kg")
    parts = {
        "energy": usage_score("energy_kwh"),
        "water": usage_score("water_m3"),
        "waste": None if waste is None else 0.5 * waste + 0.5 * inputs["recycled_pct"],
        "renewable": float(inputs["renewable_pct"]),
    }
    score = sum(weight * parts[k] for k, weight in _weighted(parts).items())
    return float(score), {k: parts[k] for k in GREEN_PARTS}


def greencredit_score(repayment_probability: float, green: float) -> float:
    return REPAYMENT_WEIGHT * repayment_probability * 100 + GREEN_WEIGHT * green


def decide(score: float, repayment_probability: float, estimated: bool = False,
           unknown_values: int = 0) -> str:
    """Return one of contract.DECISIONS. Order matters: see docs/contract.md."""
    if repayment_probability < MIN_REPAYMENT:
        return "human_review"
    if unknown_values >= 2:
        return "human_review"
    if estimated or unknown_values == 1:
        return "standard_rate"
    if score >= DISCOUNT_SCORE:
        return "green_discount"
    return "standard_rate" if score >= STANDARD_SCORE else "human_review"


def recommend(green_parts: dict) -> list[str]:
    """One line per weak part, biggest possible gain (final score points) first."""
    weights = _weighted(green_parts)
    gains = [(GREEN_WEIGHT * weights[k] * (GOOD_PART - v), k)
             for k, v in green_parts.items() if v is not None and v < GOOD_PART]
    return [f"{ADVICE[k]} Up to +{gain:.1f} points." for gain, k in sorted(gains, reverse=True)]
