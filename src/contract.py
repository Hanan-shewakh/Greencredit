"""SHARED FILE. The agreement between ML, Data and App. See docs/contract.md.

Change it only when all three team members agree.
"""
SECTORS = ["Agriculture", "Manufacturing", "Retail_Trade", "Construction", "Transport",
           "Informal_Sector"]
PURPOSES = ["Working_Capital", "Stock_Purchase", "Equipment", "School_Fees", "Medical",
            "Home_Improvement", "Vehicle", "Farming_Inputs", "Livestock", "Rent",
            "Debt_Consolidation", "Wedding", "Funeral", "Business_Expansion", "Personal"]
COLLATERAL = ["None", "Guarantor", "Property", "Savings", "Vehicle", "Livestock"]
FREQUENCIES = ["Monthly", "Bi-Weekly", "Weekly"]
PRODUCTS = {0: "Personal", 1: "SME", 2: "Agriculture", 3: "Salary based",
            4: "Asset finance", 5: "Emergency"}

INPUT_FIELDS = [
    "product_code", "loan_purpose", "employment_sector", "collateral_type",
    "payment_frequency", "amount_usd", "term_months", "monthly_income_usd",
    "existing_obligations", "months_at_employer", "num_dependents", "revenue_usd",
    "energy_kwh", "water_m3", "waste_kg", "recycled_pct", "renewable_pct", "estimated",
]
# These may be None when the applicant does not know them.
OPTIONAL_VALUES = ["energy_kwh", "water_m3", "waste_kg"]
OUTPUT_FIELDS = ["repayment_probability", "green_score", "green_parts", "greencredit_score",
                 "decision", "recommendations"]
GREEN_PARTS = ["energy", "water", "waste", "renewable"]
DECISIONS = ["green_discount", "standard_rate", "human_review"]

BILL_COLUMNS = ["month", "utility", "usage", "cost_usd"]
PURCHASE_COLUMNS = ["date", "supplier", "item", "quantity", "unit_price_usd"]

EXAMPLE_INPUT = {
    "product_code": 1, "loan_purpose": "Equipment", "employment_sector": "Retail_Trade",
    "collateral_type": "Savings", "payment_frequency": "Monthly", "amount_usd": 800.0,
    "term_months": 12, "monthly_income_usd": 900.0, "existing_obligations": 0,
    "months_at_employer": 48, "num_dependents": 2, "revenue_usd": 3000.0,
    "energy_kwh": 300.0, "water_m3": 15.0, "waste_kg": 60.0, "recycled_pct": 60.0,
    "renewable_pct": 85.0, "estimated": False,
}
