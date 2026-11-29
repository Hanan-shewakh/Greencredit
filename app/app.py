"""Streamlit app.

Owner: Difi (Software Engineer) | Branch: app | First version: 29 Nov 18:00
Input : src.service.evaluate (src.mock.mock_evaluate until it is ready), files in data/.

TODO
- [ ] Add all fields in contract.INPUT_FIELDS (start from EXAMPLE_INPUT)
- [ ] Estimate questions and "I don't know" (None); set estimated = True (docs/contract.md)
- [ ] Present the results clearly instead of raw JSON
- [ ] Waste tab: upload bills and purchases; call src.waste
- [ ] Insights tab: 3 charts and the country map
- [ ] Friendly messages for ValueError and bad files
- [ ] State on screen: prototype, synthetic data, does not make lending decisions
"""
import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.contract import EXAMPLE_INPUT  # noqa: E402
from src.mock import mock_evaluate  # noqa: E402
from src.service import evaluate  # noqa: E402

USE_MOCK = True  # set to False at integration

st.set_page_config(page_title="GreenCredit AI", layout="wide")
st.title("GreenCredit AI")
if USE_MOCK:
    st.warning("Mock mode: the results are invented placeholders.")

score_tab, waste_tab, insight_tab = st.tabs(["Loan score", "Waste detection", "Insights"])

with score_tab:
    inputs = dict(EXAMPLE_INPUT)
    inputs["amount_usd"] = st.number_input("Loan amount (USD)", min_value=1.0,
                                           value=inputs["amount_usd"])
    # TODO: add the remaining inputs
    if st.button("Evaluate"):
        try:
            st.json((mock_evaluate if USE_MOCK else evaluate)(inputs))
        except (ValueError, NotImplementedError) as exc:
            st.error(str(exc))

with waste_tab:
    st.info("TODO: bills and purchases upload")

with insight_tab:
    st.info("TODO: charts and country map")
