# App (Difi, Software Engineer)

Run from the project folder: `streamlit run app/app.py`. Tests: `tests/test_app.py`.

| Tab | Content |
|---|---|
| Loan score | Form with estimates, score, decision, improvement plan |
| Waste detection | Upload bills and purchases (sample files by default) |
| Insights | Sector default rates, example projects, lender scenario, country map |
| Model and limits | Test metrics, score formula, limits, data credit |

## Deploy (Streamlit Community Cloud)
1. Sign in at share.streamlit.io with GitHub and create an app from this repo.
2. Branch `main`, main file `app/app.py`.
3. The first start downloads the loan data and trains the model.

Run `python -m src.country_data` and commit `data/country_indicators.csv` so the map
shows without pressing the download button.
