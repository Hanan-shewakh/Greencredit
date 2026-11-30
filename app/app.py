"""Streamlit app. Run from the project folder: streamlit run app/app.py

Owner: Difi (Software Engineer)
"""
import subprocess
import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src import (contract, country_data, estimates, insights, model, portfolio,  # noqa: E402
                 scoring, service, waste)

DATA_DIR = ROOT / "data"
BLUE, GREEN, RED, GREY = "#257de0", "#008300", "#d03b3b", "#898781"
BACKGROUND = "#0e1117"  # Streamlit dark theme (.streamlit/config.toml)
KNOWN, ESTIMATE, UNKNOWN = "I know the number", "Estimate it", "I don't know"
PART_NAMES = {"energy": "Energy efficiency", "water": "Water efficiency",
              "waste": "Waste and recycling", "renewable": "Renewable energy"}
DECISION_STYLE = {"green_discount": ("Green discount", st.success),
                  "standard_rate": ("Standard rate", st.info),
                  "human_review": ("Human review", st.warning)}

# Illustrative applicants. "modes" and "answers" pre-fill the estimate questions.
EXAMPLES = {
    "Solar-powered shop": dict(contract.EXAMPLE_INPUT),
    "Plastic workshop": dict(
        contract.EXAMPLE_INPUT, loan_purpose="Working_Capital",
        employment_sector="Manufacturing", collateral_type="Guarantor", amount_usd=2000.0,
        monthly_income_usd=450.0, existing_obligations=2, months_at_employer=18,
        num_dependents=4, energy_kwh=3200.0, water_m3=190.0, waste_kg=480.0,
        recycled_pct=5.0, renewable_pct=0.0),
    "Rural farm (estimates)": dict(
        contract.EXAMPLE_INPUT, product_code=2, loan_purpose="Farming_Inputs",
        employment_sector="Agriculture", collateral_type="Livestock", amount_usd=400.0,
        term_months=9, monthly_income_usd=350.0, months_at_employer=60, num_dependents=4,
        revenue_usd=600.0, energy_kwh=0.0, water_m3=0.0, waste_kg=0.0, recycled_pct=20.0,
        renewable_pct=0.0,
        modes={"energy_kwh": ESTIMATE, "water_m3": ESTIMATE, "waste_kg": UNKNOWN},
        answers={"spend": 25.0, "containers": 700.0}),
}

st.set_page_config(page_title="GreenCredit AI", page_icon="🌱", layout="wide")


@st.cache_resource(show_spinner="Preparing the data and training the risk model...")
def prepare():
    """Download the loan data if needed (it is not in Git), then train once."""
    if not model.DATA.exists():
        subprocess.run([sys.executable, str(ROOT / "scripts" / "get_data.py")],
                       check=True, timeout=180)
    return service.load_model()


@st.cache_data(show_spinner=False)
def loan_data() -> pd.DataFrame:
    return model.load_data()


@st.cache_data(show_spinner=False)
def holdout() -> pd.DataFrame:
    return portfolio.test_loans(service.load_model()[0])


def label(value: str) -> str:
    return value.replace("_", " ")


def resource_input(title: str, field: str, example: str, d: dict, rates: dict):
    """Return (value or None, True if estimated)."""
    modes = [KNOWN, ESTIMATE, UNKNOWN]
    mode = st.radio(title, modes, modes.index(d.get("modes", {}).get(field, KNOWN)),
                    horizontal=True, key=f"{example}-{field}-mode")
    if mode == UNKNOWN:
        st.caption("Unknown values are left out of the score. They never count as zero.")
        return None, False
    if mode == KNOWN:
        value = st.number_input(f"{title} per month", 0.0, value=float(d[field]), step=5.0,
                                key=f"{example}-{field}", label_visibility="collapsed")
        return value, False

    answers = d.get("answers", {})
    first, second = st.columns(2)

    def ask(column, text, name, default, minimum=0.0):
        return column.number_input(text, minimum, value=float(default),
                                   key=f"{example}-{field}-{name}")

    if field == "energy_kwh":
        spend = ask(first, "Spent on electricity per month (USD)", "spend",
                    answers.get("spend", 0.0))
        price = ask(second, "Price per kWh (USD)", "price",
                    rates["DEFAULT_electricity_price"], 0.01)
        value, unit = estimates.energy_from_spend(spend, price), "kWh"
    elif field == "water_m3":
        count = ask(first, "Water containers per week", "count", answers.get("containers", 0.0))
        size = ask(second, "Litres per container", "size",
                   rates["DEFAULT_water_container"], 1.0)
        value, unit = estimates.water_from_containers(count, size), "m³"
    else:
        count = ask(first, "Waste bags per week", "count", answers.get("bags", 0.0))
        weight = ask(second, "Kg per bag", "weight", rates["DEFAULT_waste_bag"], 0.5)
        value, unit = estimates.waste_from_bags(count, weight), "kg"
    st.caption(f"Estimate: about {value:,.0f} {unit} per month. The default price and sizes "
               "are assumptions: change them to local values.")
    return value, True


def loan_form() -> dict:
    example = st.selectbox("Start from an example", list(EXAMPLES))
    d = EXAMPLES[example]
    rates = estimates.load_conversions()
    key = lambda name: f"{example}-{name}"  # noqa: E731
    a = {}
    left, right = st.columns(2)

    def pick(title, field, options, show=label):
        return st.selectbox(title, options, options.index(d[field]), format_func=show,
                            key=key(field))

    def number(title, field, minimum, maximum=None, step=None):
        cast = float if isinstance(minimum, float) else int
        return st.number_input(title, minimum, maximum, cast(d[field]), step, key=key(field))

    with left:
        st.subheader("Borrower and loan")
        a["employment_sector"] = pick("Sector", "employment_sector", contract.SECTORS)
        a["product_code"] = pick("Loan product", "product_code", list(contract.PRODUCTS),
                                 contract.PRODUCTS.get)
        a["loan_purpose"] = pick("Purpose", "loan_purpose", contract.PURPOSES)
        a["collateral_type"] = pick("Collateral", "collateral_type", contract.COLLATERAL)
        a["payment_frequency"] = pick("Payment frequency", "payment_frequency",
                                      contract.FREQUENCIES, str)
        a["amount_usd"] = number("Loan amount (USD)", "amount_usd", 1.0, step=50.0)
        a["term_months"] = number("Term (months)", "term_months", 1, 48)
        a["monthly_income_usd"] = number("Owner monthly income (USD)", "monthly_income_usd",
                                         1.0, step=10.0)
        a["existing_obligations"] = number("Other active loans", "existing_obligations", 0)
        a["months_at_employer"] = number("Months in current work", "months_at_employer", 0)
        a["num_dependents"] = number("Dependents", "num_dependents", 0)
    with right:
        st.subheader("Resource use (monthly)")
        a["revenue_usd"] = number("Project revenue per month (USD)", "revenue_usd", 1.0,
                                  step=100.0)
        used_estimate = False
        for title, field in (("Electricity from all sources (kWh)", "energy_kwh"),
                             ("Water (m³)", "water_m3"), ("Waste (kg)", "waste_kg")):
            a[field], estimated = resource_input(title, field, example, d, rates)
            used_estimate |= estimated
        a["recycled_pct"] = float(st.slider("Waste recycled (%)", 0, 100,
                                            int(d["recycled_pct"]), key=key("recycled")))
        a["renewable_pct"] = float(st.slider("Renewable share of power (%)", 0, 100,
                                             int(d["renewable_pct"]), key=key("renewable")))
        verified = used_estimate and st.checkbox(
            "A loan officer verified the estimated values", key=key("verified"))
        unknown = any(a[f] is None for f in contract.OPTIONAL_VALUES)
        a["estimated"] = bool((used_estimate and not verified) or (unknown and not verified))
    return a


def reason(inputs: dict, out: dict) -> str:
    unknown = sum(inputs[f] is None for f in contract.OPTIONAL_VALUES)
    if out["repayment_probability"] < scoring.MIN_REPAYMENT:
        return "Repayment risk is high, so a loan officer decides."
    if unknown >= 2:
        return "Too many resource values are unknown, so a loan officer reviews the case."
    if inputs["estimated"] or unknown:
        return ("The values are estimated or incomplete. A discount needs verification, "
                "and a low estimate alone does not reject the applicant.")
    return {"green_discount": "Eligible for a discounted interest rate.",
            "standard_rate": "Standard rate with a resource improvement plan.",
            "human_review": "A loan officer reviews the case and the improvement plan."
            }[out["decision"]]


def show_result(inputs: dict, out: dict) -> None:
    st.divider()
    first, second, third = st.columns(3)
    first.metric("GreenCredit Score", f"{out['greencredit_score']:.0f} / 100")
    second.metric("Estimated repayment probability", f"{out['repayment_probability']:.0%}")
    third.metric("Green Score", f"{out['green_score']:.0f} / 100")
    title, box = DECISION_STYLE[out["decision"]]
    box(f"**{title}.** {reason(inputs, out)}")
    if inputs["estimated"]:
        st.caption("Estimated result: not verified.")

    known = {k: v for k, v in out["green_parts"].items() if v is not None}
    parts = pd.DataFrame({"Area": [PART_NAMES[k] for k in known], "Score": list(known.values())})
    chart = px.bar(parts, x="Score", y="Area", orientation="h", range_x=[0, 108],
                   title="Green Score breakdown", text_auto=".0f",
                   color_discrete_sequence=[GREEN])
    chart.update_traces(textposition="outside")
    chart.update_yaxes(autorange="reversed", title=None)
    chart.update_layout(height=320)
    st.plotly_chart(chart)
    unknown = [PART_NAMES[k] for k, v in out["green_parts"].items() if v is None]
    if unknown:
        st.caption("Unknown, not scored: " + ", ".join(unknown))
    if out["recommendations"]:
        st.subheader("Improvement plan")
        for text in out["recommendations"]:
            st.write(f"- {text}")


def score_page() -> None:
    inputs = loan_form()
    if st.button("Evaluate", type="primary"):
        try:
            st.session_state["result"] = (inputs, service.evaluate(inputs))
        except (ValueError, FileNotFoundError) as exc:
            st.session_state.pop("result", None)
            st.error(str(exc))
    if "result" in st.session_state:
        used, out = st.session_state["result"]
        if used == inputs:
            show_result(used, out)
        else:
            st.info("The inputs changed. Press Evaluate to update the result.")


def bills_section() -> None:
    st.subheader("Utility bills")
    st.caption("CSV columns: " + ", ".join(contract.BILL_COLUMNS))
    upload = st.file_uploader("Upload bills CSV (or use the sample)", type="csv", key="bills")
    tolerance = st.slider("Flag usage above the usual level by (%)", 5, 50, 20)
    if upload is None:
        st.caption("Showing the sample file: made-up demo data.")
    try:
        bills = waste.check_bills(pd.read_csv(upload or DATA_DIR / "sample_bills.csv"),
                                  tolerance / 100)
    except ValueError as exc:
        st.error(f"Could not read this file. {exc}")
        return
    st.metric("Estimated excess cost to check", f"USD {bills['excess_cost_usd'].sum():,.0f}")
    bills["Status"] = bills["flag"].map({True: "Unusual", False: "Usual"})
    for utility, group in bills.groupby("utility"):
        chart = px.bar(group, x="month", y="usage", color="Status", title=str(utility),
                       color_discrete_map={"Unusual": RED, "Usual": GREY})
        st.plotly_chart(chart)
    flagged = bills[bills["flag"]]
    if flagged.empty:
        st.success("No unusual months found.")
    else:
        table = flagged[contract.BILL_COLUMNS + ["baseline", "excess_cost_usd"]]
        st.dataframe(table.assign(month=table["month"].dt.strftime("%Y-%m")), hide_index=True)


def purchases_section() -> None:
    st.subheader("Procurement")
    st.caption("CSV columns: " + ", ".join(contract.PURCHASE_COLUMNS))
    upload = st.file_uploader("Upload purchases CSV (or use the sample)", type="csv", key="buys")
    if upload is None:
        st.caption("Showing the sample file: made-up demo data.")
    try:
        purchases = waste.check_purchases(
            pd.read_csv(upload or DATA_DIR / "sample_purchases.csv"))
    except ValueError as exc:
        st.error(f"Could not read this file. {exc}")
        return
    flagged = purchases[purchases["issue"] != ""]
    st.metric("Potential saving to review",
              f"USD {flagged['potential_saving_usd'].sum():,.0f}")
    if flagged.empty:
        st.success("No overpriced or repeated purchases found.")
    else:
        st.dataframe(flagged.assign(date=flagged["date"].dt.strftime("%Y-%m-%d")),
                     hide_index=True)


def sector_chart() -> None:
    st.subheader("1. Which loan sectors default more?")
    table = insights.default_rate_by(loan_data(), "employment_sector")
    table["Sector"] = table["employment_sector"].map(label)
    table["Default rate (%)"] = table["default_rate"] * 100
    chart = px.bar(table, x="Default rate (%)", y="Sector", orientation="h", text_auto=".1f",
                   hover_data=["loans"], color_discrete_sequence=[BLUE], height=480)
    chart.update_yaxes(title=None)
    st.plotly_chart(chart)
    st.caption("Synthetic Zimbabwe data. A difference between groups is not proof of cause.")


def projects_chart() -> None:
    st.subheader("2. Same method, different projects")
    rows = []
    for name, example in EXAMPLES.items():
        inputs = {f: example[f] for f in contract.INPUT_FIELDS}
        if "modes" in example:  # use the same estimates as the form
            rates = estimates.load_conversions()
            inputs.update(
                energy_kwh=estimates.energy_from_spend(
                    example["answers"]["spend"], rates["DEFAULT_electricity_price"]),
                water_m3=estimates.water_from_containers(
                    example["answers"]["containers"], rates["DEFAULT_water_container"]),
                waste_kg=None, estimated=True)
        out = service.evaluate(inputs)
        rows.append({"Project": name, "Part": "Repayment",
                     "Points": scoring.REPAYMENT_WEIGHT * out["repayment_probability"] * 100})
        rows.append({"Project": name, "Part": "Green",
                     "Points": scoring.GREEN_WEIGHT * out["green_score"]})
    chart = px.bar(pd.DataFrame(rows), x="Project", y="Points", color="Part",
                   range_y=[0, 100], text_auto=".0f",
                   color_discrete_map={"Repayment": BLUE, "Green": GREEN})
    chart.update_traces(marker_line_color=BACKGROUND, marker_line_width=2, textangle=0)
    st.plotly_chart(chart)
    st.caption("All projects are illustrative.")


def scenario_chart() -> None:
    st.subheader("3. What could a lender save?")
    first, second, third = st.columns(3)
    cut = first.slider("Review loans with repayment below (%)", 40, 90, 60)
    loss = second.slider("Loss when a loan defaults (%)", 10, 100, 60)
    margin = third.slider("Profit on a repaid loan (%)", 1, 40, 15)
    result = portfolio.simulate(holdout(), cut / 100, loss / 100, margin / 100)
    money = pd.DataFrame({"Item": ["Losses avoided", "Profit given up", "Net effect"],
                          "USD": [result["avoided_loss"], -result["forgone_margin"],
                                  result["net"]]})
    chart = px.bar(money, x="Item", y="USD", text_auto=",.0f", color_discrete_sequence=[BLUE])
    chart.update_xaxes(title=None)
    st.plotly_chart(chart)
    st.write(f"{result['held']:,} of {result['loans']:,} test loans held for review: "
             f"{result['bad_held']:,} would have defaulted, {result['good_held']:,} would "
             f"have repaid. Default rate on the rest: {result['default_rate_after']:.1%} "
             f"(was {result['default_rate_before']:.1%}).")
    st.caption("Scenario on synthetic loans the model did not train on. It assumes every held "
               "loan is declined. The loss and profit rates are assumptions. Repayment rule "
               "only: the Green Score is not part of this scenario.")


def country_map() -> None:
    st.subheader("4. Country context: Africa and South Asia")
    if st.button("Download latest World Bank and IMF data"):
        with st.spinner("Contacting World Bank and IMF..."):
            _, errors = country_data.download()
        if errors:
            failed = ", ".join(e.split(":")[0] for e in errors)
            st.warning(f"Could not download: {failed}. Check the connection and try again.")
    table = country_data.load()
    if table.empty:
        st.info("No country data saved yet. Press the download button.")
        return
    choice = st.selectbox("Indicator", sorted(table["indicator"].unique()))
    rows = table[table["indicator"] == choice]
    world = px.choropleth(rows, locations="iso3", color="value", hover_name="country",
                          hover_data={"year": True, "iso3": False},
                          color_continuous_scale="Reds", labels={"value": choice})
    # Countries without data stay dark grey, so they differ from low (light) values.
    world.update_geos(fitbounds="locations", showcountries=True, showland=True,
                      landcolor="#262730", showocean=True, oceancolor=BACKGROUND,
                      showlakes=False, bgcolor=BACKGROUND, countrycolor=GREY,
                      coastlinecolor=GREY)
    st.plotly_chart(world)
    st.dataframe(rows[["country", "value", "year", "source"]], hide_index=True)
    st.caption("Years differ by country. Country indicators are context only and are not "
               "model inputs.")


def model_page(metrics: dict) -> None:
    st.subheader("Test set performance (20% hold-out)")
    st.dataframe(pd.DataFrame(metrics).T.round(3))
    st.markdown(f"""
**Score** = 60 × repayment probability + 40% of the Green Score. Below
{scoring.MIN_REPAYMENT:.0%} repayment probability, a person always reviews the case.

**Limits**
- The loan data is synthetic and covers Zimbabwe only. It must be retrained on real lender data.
- Predictive power is moderate (see ROC-AUC).
- The Green Score is a written rule, not a trained model. The sector benchmarks and
  estimate conversions are assumptions.
- The loan data has no environmental fields, so we do not claim green loans default less.
- Gender, marital status, age and province are not model inputs. Other inputs can still
  carry bias, so fairness must be tested before any real use.

**Data:** Zimbabwe Loan Default Prediction Dataset by Shannon Tafadzwa Sikadi, CC BY 4.0,
https://github.com/ShannonT20/Zim_Loan_Default_Dataset
""")


st.title("🌱 GreenCredit AI")
st.caption("Responsible lending for SDG 12. Prototype trained on synthetic loan data "
           "(Zimbabwe): it supports a loan officer and does not make lending decisions.")
try:
    _, model_metrics = prepare()
except (OSError, subprocess.SubprocessError, ValueError) as exc:
    st.error("Could not load the loan data. Run `python scripts/get_data.py`, then reload. "
             f"Details: {exc}")
    st.stop()

score_tab, waste_tab, insight_tab, model_tab = st.tabs(
    ["Loan score", "Waste detection", "Insights", "Model and limits"])
with score_tab:
    score_page()
with waste_tab:
    bills_section()
    purchases_section()
with insight_tab:
    sector_chart()
    projects_chart()
    scenario_chart()
    country_map()
with model_tab:
    model_page(model_metrics)
