# App tasks (Difi, Software Engineer, branch `app`)

Run: `streamlit run app/app.py`

1. Build the loan form with every field in `src/contract.py`. First version by 29 Nov 18:00.
2. Show score, probability, Green Score, decision and recommendations (mock data for now).
3. Waste page: upload CSV, show flagged rows and totals.
4. Insights page: charts and country map from the analyst's files.
5. Estimates: let the user answer simple questions (money spent, water containers, waste
   bags) or choose "I don't know" (send None). Convert with `data/conversions.csv`, send
   `estimated = True`, and label the result as estimated.

Then:

- Integration (22:00): set `USE_MOCK = False`.
- Deploy (for example Streamlit Community Cloud) and give Stella a working version for the
  demo by 30 Nov 10:00.

On deploy, `data/raw/loans.csv` is not in Git: agree with ML how the server gets it
(run `scripts/get_data.py` at start, or load a saved model).
