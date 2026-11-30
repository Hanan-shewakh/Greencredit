# Dataset

## Raw: `raw/loans.csv`
[Zimbabwe Loan Default Prediction Dataset](https://github.com/ShannonT20/Zim_Loan_Default_Dataset)
by Shannon Tafadzwa Sikadi, licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
38,932 loans, 23 columns. The data is **synthetic** and covers Zimbabwe only.
This file is not changed. Download it with `python scripts/get_data.py`.

## Processed: `processed/train.csv` and `processed/test.csv`
Made from the raw file by `python scripts/train_model.py` (also in `notebooks/model_development.ipynb`).

| File | Loans | Use |
|---|---|---|
| `train.csv` | 31,145 | Training and cross-validation |
| `test.csv` | 7,787 | Final test, not used in training |

Changes from the raw data:
- Kept the loan reference, the model inputs and the target `defaulted`.
- Added `payment_to_income` = amount / term / monthly income (interest not included).
- Missing categories are written as `Missing`. `None` in collateral means no collateral.
- Missing numbers stay empty: the model fills them, learning from the training loans only.
- Removed dates, gender, marital status, date of birth, province, disbursement channel
  and interest rate.
- Stratified 80/20 split with a fixed seed.

## Other files
`country_indicators.csv` holds World Bank and IMF indicators. `benchmarks.csv` and
`conversions.csv` are **our assumptions**. `sample_bills.csv` and `sample_purchases.csv`
are **made-up demo data**.
