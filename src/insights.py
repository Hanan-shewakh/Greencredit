"""Simple tables for the notebook and the app. Association is not cause."""
import pandas as pd

from src import model


def default_rate_by(df: pd.DataFrame, column: str, min_loans: int = 50) -> pd.DataFrame:
    """Default rate and number of loans per group, lowest rate first."""
    table = df.groupby(column, observed=True)[model.TARGET].agg(loans="size", default_rate="mean")
    return table[table["loans"] >= min_loans].sort_values("default_rate").reset_index()
