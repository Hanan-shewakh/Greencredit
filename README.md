# GreenCredit AI: Responsible Lending for SDG 12

10Alytics Global Hackathon 2026, Finance track.

A prototype that helps lenders in Africa and South Asia assess small projects:

- **GreenCredit Score (0-100)** = 60% repayment probability + 40% resource efficiency.
- **Works with incomplete data:** applicants can estimate usage or say "I don't know".
- **Waste detection** in utility bills and procurement records.
- **Insights:** loan data, a lender scenario and country indicators.

It supports a loan officer. It does not make lending decisions.

## Run it (Python 3.10+)
    git clone https://github.com/Hanan-shewakh/Greencredit.git
    cd Greencredit
    python -m venv .venv
    .venv\Scripts\activate              # macOS/Linux: source .venv/bin/activate
    pip install -r requirements.txt
    python scripts/get_data.py          # downloads the loan data
    python -m src.country_data          # optional: World Bank and IMF indicators (internet)
    streamlit run app/app.py

Tests: `python -m unittest discover tests`. Model metrics: `python -m src.model`.

## Project layout
| Path | Content | Owner |
|---|---|---|
| `app/` | Streamlit app | Difi (Software Engineer) |
| `src/` | Model, scoring rules, waste checks, estimates | Hanan (AI & Data Analyst) |
| `data/`, `notebooks/` | Reference files and analysis | Hanan |
| `docs/` | Pitch, demo script, contract, charts | Stella (Pitch and Demo) |
| `tests/` | Automated tests | Hanan and Difi |

## How a case is decided
1. Repayment probability under 60%: human review.
2. Two or more of energy, water and waste unknown: human review.
3. Estimated or one value unknown: standard rate; a discount needs verification.
4. Otherwise: 75+ green discount, 50 to 75 standard rate, under 50 human review.

Full rules: `docs/contract.md`.

## Model (20% hold-out)
| Model | ROC-AUC | Recall | Precision | Brier |
|---|---|---|---|---|
| Logistic Regression (baseline) | 0.680 | 0.611 | 0.350 | 0.168 |
| Gradient Boosting (used) | 0.688 | 0.600 | 0.359 | 0.167 |

Recall and precision flag loans riskier than the average default rate.

## Limits
- The loan data is **synthetic** and covers Zimbabwe only.
- Predictive power is moderate. Boosting is only slightly better than the baseline.
- The Green Score is a written rule. Benchmarks and estimate conversions are **assumptions**.
- There are no environmental fields in the loan data: we do not claim green loans default less.
- The sample bills and purchases are made-up demo data.
- Gender, marital status, age and province are not inputs. Fairness still needs testing.

## Data
[Zimbabwe Loan Default Prediction Dataset](https://github.com/ShannonT20/Zim_Loan_Default_Dataset)
by Shannon Tafadzwa Sikadi, CC BY 4.0. Country indicators: World Bank Open Data and IMF DataMapper.
