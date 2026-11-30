"""Turn simple answers into monthly kWh, m3 and kg using data/conversions.csv.

The app must send estimated = True when it uses these.
"""
from pathlib import Path

import pandas as pd

CONVERSIONS = Path(__file__).resolve().parents[1] / "data" / "conversions.csv"
WEEKS_PER_MONTH = 52 / 12


def load_conversions(path: Path = CONVERSIONS) -> dict:
    return pd.read_csv(path).set_index("key")["value"].astype(float).to_dict()


def energy_from_spend(spend_usd: float, price_per_kwh: float) -> float:
    if spend_usd < 0 or not price_per_kwh > 0:
        raise ValueError("Spending cannot be negative and the price must be above zero.")
    return spend_usd / price_per_kwh


def water_from_containers(per_week: float, litres: float) -> float:
    """Return m3 per month."""
    if per_week < 0 or not litres > 0:
        raise ValueError("Containers cannot be negative and their size must be above zero.")
    return per_week * litres * WEEKS_PER_MONTH / 1000


def waste_from_bags(per_week: float, kg_per_bag: float) -> float:
    """Return kg per month."""
    if per_week < 0 or not kg_per_bag > 0:
        raise ValueError("Bags cannot be negative and their weight must be above zero.")
    return per_week * kg_per_bag * WEEKS_PER_MONTH
