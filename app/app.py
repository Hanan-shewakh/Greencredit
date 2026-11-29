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
import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


from src.contract import (  # noqa: E402
    EXAMPLE_INPUT, SECTORS, PURPOSES, COLLATERAL, FREQUENCIES, PRODUCTS,
    OPTIONAL_VALUES, BILL_COLUMNS, PURCHASE_COLUMNS,
)
from src.mock import mock_evaluate  # noqa: E402
from src.service import evaluate 

USE_MOCK = True  # set to False at integration

st.set_page_config(page_title="GreenCredit AI", layout="wide")
st.title("GreenCredit AI")
if USE_MOCK:
    st.warning("Mock mode: the results are invented placeholders.")

score_tab, waste_tab, insight_tab = st.tabs(["Loan score", "Waste detection", "Insights"])

EX = EXAMPLE_INPUT


def idx(options, value):
    return list(options).index(value)


def optional_number(label, key, default):
    c1, c2 = st.columns([3, 1])
    unknown = c2.checkbox("Don't know", key=f"{key}_unknown")
    val = c1.number_input(label, min_value=0.0, value=float(default), key=key, disabled=unknown)
    return None if unknown else val


with score_tab:
    with st.form("loan_form"):
        st.subheader("Loan")
        c1, c2 = st.columns(2)
        product_code = c1.selectbox("Product", list(PRODUCTS), index=idx(PRODUCTS, EX["product_code"]),format_func=PRODUCTS.get)
        loan_purpose = c2.selectbox("Purpose", PURPOSES, index=idx(PURPOSES, EX["loan_purpose"]))
        collateral_type = c1.selectbox("Collateral", COLLATERAL, index=idx(COLLATERAL, EX["collateral_type"]))
        payment_frequency = c2.selectbox("Payment frequency", FREQUENCIES,index=idx(FREQUENCIES, EX["payment_frequency"]))
        amount_usd = c1.number_input("Loan amount (USD)", min_value=1.0, value=float(EX["amount_usd"]))
        term_months = c2.number_input("Term (months)", min_value=1, max_value=120, value=int(EX["term_months"]))

        st.subheader("Borrower")
        c1, c2 = st.columns(2)
        employment_sector = c1.selectbox("Employment sector", SECTORS,index=idx(SECTORS, EX["employment_sector"]))
        monthly_income_usd = c2.number_input("Monthly income (USD)", min_value=0.0,value=float(EX["monthly_income_usd"]))
        existing_obligations = c1.number_input("Existing obligations (USD)", min_value=0.0,value=float(EX["existing_obligations"]))
        months_at_employer = c2.number_input("Months at employer", min_value=0,value=int(EX["months_at_employer"]))
        num_dependents = c1.number_input("Dependents", min_value=0, value=int(EX["num_dependents"]))
        revenue_usd = c2.number_input("Revenue (USD)", min_value=0.0, value=float(EX["revenue_usd"]))

        st.subheader("Sustainability")
        energy_kwh = optional_number("Energy (kWh)", "energy_kwh", EX["energy_kwh"])
        water_m3 = optional_number("Water (m³)", "water_m3", EX["water_m3"])
        waste_kg = optional_number("Waste (kg)", "waste_kg", EX["waste_kg"])
        recycled_pct = st.slider("Recycled %", 0.0, 100.0, float(EX["recycled_pct"]))
        renewable_pct = st.slider("Renewable %", 0.0, 100.0, float(EX["renewable_pct"]))
        estimated = st.checkbox("Figures are estimated", value=EX["estimated"])

        submitted = st.form_submit_button("Evaluate")

    if submitted:
        inputs = dict(
            product_code=product_code, loan_purpose=loan_purpose, employment_sector=employment_sector,
            collateral_type=collateral_type, payment_frequency=payment_frequency,
            amount_usd=amount_usd, term_months=int(term_months),
            monthly_income_usd=monthly_income_usd, existing_obligations=existing_obligations,
            months_at_employer=int(months_at_employer), num_dependents=int(num_dependents),
            revenue_usd=revenue_usd, energy_kwh=energy_kwh, water_m3=water_m3, waste_kg=waste_kg,
            recycled_pct=recycled_pct, renewable_pct=renewable_pct,
        )
        # any unknown value means the figures are estimates (docs/contract.md)
        inputs["estimated"] = estimated or any(inputs[k] is None for k in OPTIONAL_VALUES)
        try:
            st.session_state["result"] = (mock_evaluate if USE_MOCK else evaluate)(inputs)
        except (ValueError, NotImplementedError) as exc:
            st.error(f"Could not evaluate: {exc}")

    r = st.session_state.get("result")
    if r:
        st.header(r["decision"].replace("_", " ").title())
        a, b, c = st.columns(3)
        a.metric("Repayment probability", f"{r['repayment_probability']:.0%}")
        b.metric("Green score", f"{r['green_score']:.0f}")
        c.metric("GreenCredit score", f"{r['greencredit_score']:.0f}")
        st.bar_chart(pd.Series(r["green_parts"]))
        for rec in r["recommendations"]:
            st.write(f"- {rec}")
        
with waste_tab:
    # st.info("TODO: charts and country map")

    bills_file = st.file_uploader("Utility bills (CSV)", type="csv")
    purchases_file = st.file_uploader("Purchases (CSV)", type="csv")
    if bills_file and purchases_file:
        try:
            bills = pd.read_csv(bills_file)
            purchases = pd.read_csv(purchases_file)
            missing = (set(BILL_COLUMNS) - set(bills.columns)) | (set(PURCHASE_COLUMNS) - set(purchases.columns))
            if missing:
                raise ValueError(f"Missing columns: {', '.join(sorted(missing))}")
            # TODO: call src.waste here and show the output
        except (ValueError, pd.errors.ParserError, pd.errors.EmptyDataError) as exc:
            st.error(f"Could not read the files: {exc}")

with insight_tab:
    st.info("TODO: charts and country map")
