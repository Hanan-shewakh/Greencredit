"""Waste detection in utility bills and procurement.

Owner: Hanan (AI & Data Analyst)
Flags are items to check, not proof of waste.
"""
import pandas as pd

from src.contract import BILL_COLUMNS, PURCHASE_COLUMNS

HISTORY = 3  # earlier months needed before a bill can be flagged


def _clean(df: pd.DataFrame, columns: list[str], date: str, numbers: list[str]) -> pd.DataFrame:
    missing = [c for c in columns if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {', '.join(missing)}")
    if df.empty:
        raise ValueError("The file has no rows.")
    if df[columns].isna().any().any():
        raise ValueError("Some cells are empty. Fill or remove those rows.")
    df = df.copy()
    try:
        df[date] = pd.to_datetime(df[date])
        for column in numbers:
            df[column] = pd.to_numeric(df[column])
    except (ValueError, TypeError) as exc:
        raise ValueError(f"Check the dates and numbers in the file ({exc}).") from exc
    if (df[numbers] < 0).any().any():
        raise ValueError("Numbers cannot be negative.")
    return df


def check_bills(df: pd.DataFrame, tolerance: float = 0.20) -> pd.DataFrame:
    """Return df plus: baseline, flag (bool), excess_cost_usd.

    The baseline is the median usage of EARLIER months of the same utility.
    """
    df = _clean(df, BILL_COLUMNS, "month", ["usage", "cost_usd"])
    df = df.sort_values(["utility", "month"]).reset_index(drop=True)
    df["baseline"] = df.groupby("utility")["usage"].transform(
        lambda s: s.shift().expanding(min_periods=HISTORY).median())
    df["flag"] = df["usage"] > df["baseline"] * (1 + tolerance)
    excess_share = (df["usage"] - df["baseline"]) / df["usage"]
    df["excess_cost_usd"] = (df["cost_usd"] * excess_share).where(df["flag"], 0.0).round(2)
    return df


def check_purchases(df: pd.DataFrame, tolerance: float = 0.15) -> pd.DataFrame:
    """Return df plus: median_price_usd, issue ('' if none), potential_saving_usd."""
    df = _clean(df, PURCHASE_COLUMNS, "date", ["quantity", "unit_price_usd"])
    median = df.groupby("item")["unit_price_usd"].transform("median")
    duplicate = df.duplicated(PURCHASE_COLUMNS, keep="first")
    overpriced = (df["unit_price_usd"] > median * (1 + tolerance)) & ~duplicate
    df["median_price_usd"] = median.round(2)
    df["issue"] = ""
    df.loc[overpriced, "issue"] = "Overpriced"
    df.loc[duplicate, "issue"] = "Possible duplicate"
    saving = pd.Series(0.0, index=df.index)
    saving[overpriced] = ((df["unit_price_usd"] - median) * df["quantity"])[overpriced]
    saving[duplicate] = (df["unit_price_usd"] * df["quantity"])[duplicate]
    df["potential_saving_usd"] = saving.round(2)
    return df
