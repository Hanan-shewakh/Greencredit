# Contract between the code parts

Code version: `src/contract.py`. Change both together, and only if all three agree.

## `evaluate(inputs: dict) -> dict` (Hanan writes it, Difi calls it)

| Input | Type | Notes |
|---|---|---|
| product_code | int 0-5 | 0 Personal, 1 SME, 2 Agriculture, 3 Salary based, 4 Asset finance, 5 Emergency |
| loan_purpose | str | values as in the dataset |
| employment_sector | str | one of `SECTORS` |
| collateral_type | str | `"None"` = no collateral |
| payment_frequency | str | Monthly, Bi-Weekly, Weekly |
| amount_usd | float > 0 | |
| term_months | int 1-48 | |
| monthly_income_usd | float > 0 | owner's income |
| existing_obligations | int >= 0 | other active loans |
| months_at_employer | int >= 0 | |
| num_dependents | int >= 0 | |
| revenue_usd | float > 0 | project revenue per month |
| energy_kwh, water_m3, waste_kg | float >= 0 or None | per month; None = unknown |
| recycled_pct, renewable_pct | float 0-100 | |
| estimated | bool | True if any resource value is an estimate |

| Output | Type |
|---|---|
| repayment_probability | float 0-1 |
| green_score | float 0-100 |
| green_parts | dict: energy, water, waste, renewable (each 0-100, or None if unknown) |
| greencredit_score | float 0-100 |
| decision | `green_discount`, `standard_rate` or `human_review` |
| recommendations | list of str |

Invalid input raises `ValueError` with a readable message.

## Decision rules (apply in this order)
1. Repayment probability under 0.60: `human_review`.
2. Two or more of energy, water and waste unknown: `human_review`.
3. `estimated` is True, or one value is unknown: `standard_rate`. A low score only adds an
   improvement plan. If the score is 75 or more, recommend verification for the discount.
4. Otherwise: 75 or more `green_discount`; 50 to under 75 `standard_rate`; under 50 `human_review`.

Unknown values never count as zero: the Green Score uses the known parts and rescales their
weights. After a loan officer verifies all values, the app sends `estimated = False`.

## Estimates
The app turns simple answers into kWh, m3 and kg using `data/conversions.csv`
(`key, value, unit, source`) and then sends `estimated = True`.

## Waste detection (Hanan writes it, Difi calls it)
- `check_bills(df)`: input `month, utility, usage, cost_usd`; adds `baseline, flag, excess_cost_usd`.
- `check_purchases(df)`: input `date, supplier, item, quantity, unit_price_usd`;
  adds `median_price_usd, issue, potential_saving_usd`.
- Missing columns raise `ValueError`.

## Files (Hanan writes them)
- `data/benchmarks.csv`: `sector, energy_kwh, water_m3, waste_kg, source`
  (monthly usage per USD 1,000 of revenue)
- `data/country_indicators.csv`: `iso3, country, indicator, value, year, source`
- `data/sample_bills.csv`, `data/sample_purchases.csv`: columns as above
