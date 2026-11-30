"""Country indicators from the World Bank and IMF public APIs.

Run `python -m src.country_data` to fill data/country_indicators.csv
(columns: iso3, country, indicator, value, year, source; one row per country and indicator).
"""
from pathlib import Path

import pandas as pd
import requests

CACHE = Path(__file__).resolve().parents[1] / "data" / "country_indicators.csv"
COLUMNS = ["iso3", "country", "indicator", "value", "year", "source"]
NAMES = {
    "EGY": "Egypt", "MAR": "Morocco", "TUN": "Tunisia", "DZA": "Algeria", "KEN": "Kenya",
    "NGA": "Nigeria", "GHA": "Ghana", "ZAF": "South Africa", "ETH": "Ethiopia",
    "TZA": "Tanzania", "UGA": "Uganda", "RWA": "Rwanda", "SEN": "Senegal",
    "CIV": "Cote d'Ivoire", "CMR": "Cameroon", "ZMB": "Zambia", "ZWE": "Zimbabwe",
    "MOZ": "Mozambique", "AGO": "Angola", "BWA": "Botswana", "NAM": "Namibia",
    "MWI": "Malawi", "MDG": "Madagascar", "IND": "India", "BGD": "Bangladesh",
    "PAK": "Pakistan", "LKA": "Sri Lanka", "NPL": "Nepal",
}
WORLD_BANK = {"FB.AST.NPER.ZS": "Non-performing loans (%)",
              "FX.OWN.TOTL.ZS": "Adults with an account (%)",
              "FR.INR.LEND": "Lending interest rate (%)"}
IMF = {"PCPIPCH": "Inflation (%)", "NGDP_RPCH": "Real GDP growth (%)"}
IMF_YEAR = "2025"


def parse_world_bank(payload: list, label: str) -> pd.DataFrame:
    if not isinstance(payload, list) or len(payload) < 2 or not payload[1]:
        raise ValueError(f"No World Bank data for {label}")
    rows = [{"iso3": r["countryiso3code"], "country": NAMES[r["countryiso3code"]],
             "indicator": label, "value": r["value"], "year": int(r["date"]),
             "source": "World Bank Open Data"}
            for r in payload[1]
            if r["value"] is not None and r["countryiso3code"] in NAMES]
    return pd.DataFrame(rows, columns=COLUMNS)


def parse_imf(payload: dict, code: str, label: str) -> pd.DataFrame:
    values = payload["values"][code]
    rows = [{"iso3": iso, "country": name, "indicator": label, "value": values[iso][IMF_YEAR],
             "year": int(IMF_YEAR), "source": "IMF DataMapper (may be an estimate)"}
            for iso, name in NAMES.items()
            if values.get(iso, {}).get(IMF_YEAR) is not None]
    return pd.DataFrame(rows, columns=COLUMNS)


def load(path: Path = CACHE) -> pd.DataFrame:
    """Saved indicators, or an empty table if nothing was downloaded yet."""
    if not Path(path).exists():
        return pd.DataFrame(columns=COLUMNS)
    return pd.read_csv(path)


def download(path: Path = CACHE) -> tuple[pd.DataFrame, list[str]]:
    """Fetch the indicators and save them. Return (table, failed sources).

    An indicator that fails keeps its previously saved rows.
    """
    frames, errors = [], []
    jobs = [(f"https://api.worldbank.org/v2/country/{';'.join(NAMES)}/indicator/{code}",
             {"format": "json", "mrnev": 1, "per_page": 200}, label,
             lambda body, label=label: parse_world_bank(body, label))
            for code, label in WORLD_BANK.items()]
    jobs += [(f"https://www.imf.org/external/datamapper/api/v1/{code}",
              {"periods": IMF_YEAR}, label,
              lambda body, code=code, label=label: parse_imf(body, code, label))
             for code, label in IMF.items()]
    for url, params, label, parse in jobs:
        try:
            reply = requests.get(url, params=params, timeout=30)
            reply.raise_for_status()
            frame = parse(reply.json())
            if frame.empty:
                raise ValueError("no rows")
            frames.append(frame)
        except (requests.RequestException, ValueError, KeyError, TypeError) as exc:
            errors.append(f"{label}: {exc}")
    old = load(path)
    if not frames:
        return old, errors
    fresh = pd.concat(frames, ignore_index=True)
    kept = old[~old["indicator"].isin(fresh["indicator"])]
    table = pd.concat([kept, fresh], ignore_index=True) if len(kept) else fresh
    table.to_csv(path, index=False)
    return table, errors


if __name__ == "__main__":
    data, problems = download()
    print(f"{len(data)} rows in {CACHE}")
    print("\n".join(problems) if problems else "All indicators downloaded.")
