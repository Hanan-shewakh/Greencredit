"""Waste detection in utility bills and procurement.

Owner: Hanan (AI & Data Analyst) | Branch: ml | First version: 29 Nov 18:00
Input : DataFrames with contract.BILL_COLUMNS / contract.PURCHASE_COLUMNS.

TODO
- [ ] Raise ValueError when a column is missing
- [ ] Bills: baseline = median of EARLIER months per utility; flag usage > baseline * 1.2
- [ ] Bills: estimate the excess cost of flagged months
- [ ] Purchases: flag unit price > item median * 1.15, and exact duplicate rows
- [ ] Purchases: estimate the potential saving
Done when: waste tests pass on the analyst's sample files.
"""
import pandas as pd


def check_bills(df: pd.DataFrame, tolerance: float = 0.20) -> pd.DataFrame:
    """Return df plus: baseline, flag (bool), excess_cost_usd."""
    raise NotImplementedError("TODO (ml): bill check")


def check_purchases(df: pd.DataFrame, tolerance: float = 0.15) -> pd.DataFrame:
    """Return df plus: median_price_usd, issue ('' if none), potential_saving_usd."""
    raise NotImplementedError("TODO (ml): purchase check")
