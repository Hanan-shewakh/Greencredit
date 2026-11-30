# Data (Hanan, AI & Data Analyst)

| File | Content | Status |
|---|---|---|
| `benchmarks.csv` | Monthly kWh, m3, kg per USD 1,000 revenue, by sector | **Assumptions** |
| `conversions.csv` | Default price and sizes used for estimates | **Assumptions** |
| `sample_bills.csv` | 12 months of electricity and water | **Made-up demo data** |
| `sample_purchases.csv` | Purchases with overpriced rows and a duplicate | **Made-up demo data** |
| `country_indicators.csv` | World Bank and IMF indicators | Filled by `python -m src.country_data` |
| `raw/loans.csv` | Loan data (not in Git) | `python scripts/get_data.py` |

Conversion defaults are not country specific: change them in the app to local values, or
edit the file. Replace assumptions with sourced values and put the link in `source`.
