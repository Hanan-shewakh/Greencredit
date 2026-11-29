# Data tasks (Hanan, AI & Data Analyst, branch `data`)

First version by 29 Nov 18:00. File formats: `docs/contract.md`.

1. `benchmarks.csv`: fill energy, water and waste per USD 1,000 of monthly revenue for each
   sector. Put the link in `source`. If there is no source, write `assumption`.
2. `country_indicators.csv`: African and South Asian countries (include Egypt). Suggested:
   non-performing loans, account ownership, lending rate (World Bank); inflation and GDP
   growth (IMF). One row per country and indicator. Use ISO3 codes.
3. `sample_bills.csv`: about 12 months of electricity and water with 2-3 unusual months.
4. `sample_purchases.csv`: a few items, with some overpriced rows and one duplicate.
   Made-up samples must be called demo data in the app and pitch.
- `conversions.csv`: figures that turn simple answers into usage (for example electricity
   price per kWh, litres per water container, kg per waste bag), with a source or `assumption`.
   Prices differ by country: put the country in the key.

5. `notebooks/eda.ipynb`: 3 insights with charts.
6. Send Stella the 3 insights and charts for the pitch.

`raw/` holds downloaded data and is not committed.
