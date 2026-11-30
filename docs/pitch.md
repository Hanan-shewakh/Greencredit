# Pitch

Owner: Stella (Pitch and Demo). One block = one slide. Numbers come from the code in this
repo: if the code or data changes, check them again.

## 1. Problem
- Small projects in Africa and South Asia need finance but often have little formal data.
- Lenders have to judge repayment risk, and rarely see how a project uses energy, water and materials.
- Waste in bills and purchases quietly takes money the business could use to repay.
- SDG 12: responsible consumption and production.

## 2. Solution: GreenCredit AI
- Score = 60% repayment probability + 40% resource efficiency.
- A clear decision, reasons and an improvement plan.
- Waste checks on bills and purchases.

    Applicant data -> repayment model --\
                                          -> GreenCredit Score -> decision + plan
    Energy, water, waste -> Green Score --/

## 3. Fair to people with little data
- Estimate from money spent, water containers or waste bags, or answer "I don't know".
- Unknown never counts as zero.
- A low estimate alone does not reject anyone. A discount needs verification.
- High repayment risk always goes to a person.

## 4. Live demo
See `demo.md`.

## 5. What the data shows (synthetic loans, 38,932 records)
- Default rate: 24.1% overall; 36.7% informal sector, 29.8% agriculture (`charts/1_sector.png`).
- Monthly income up to USD 200: 36.8% default; over USD 1,000: 15.5% (`charts/2_income.png`).
- Repayment over 50% of income: 29.0% default; up to 20%: 14.4% (`charts/3_burden.png`).
- These are associations, not causes. The groups at higher risk are the ones who need
  finance, so we send hard cases to a person instead of refusing automatically.

## 6. Model
- Gradient boosting, tested on 20% unseen loans: ROC-AUC 0.688 (baseline 0.680).
- Flagging loans riskier than average catches 60% of defaults; 36% of flagged loans default.
- Moderate accuracy: this is why it supports a loan officer.

## 7. Impact scenario
Rule: review loans with repayment probability under 60%. Assumptions: every reviewed loan is
declined, a default loses 60% of the amount, a repaid loan earns 15%.
- 745 of 7,787 test loans held: 398 would have defaulted, 347 would have repaid.
- Losses avoided about USD 402,000; profit given up about USD 85,000; net about USD 317,000.
- Default rate on the other loans: 24.1% to 21.0%.
- Repayment rule only. This does not show any effect of the Green Score.

## 8. Limits
- Synthetic data, Zimbabwe only.
- Benchmarks and conversions are assumptions; sample bills and purchases are made up.
- No environmental history in the loan data.
- Fairness not yet tested.

## 9. Next steps and team
- Pilot with a lender's real data; sourced sector and country benchmarks; local prices and
  languages; fairness testing; check whether efficiency relates to repayment.
- Hanan (AI & Data Analyst), Difi (Software Engineer), Stella (Pitch and Demo).

## Public voting post
> Small businesses need fair finance, and the planet needs less waste. Our prototype,
> GreenCredit AI, scores repayment risk and resource efficiency together, works even when
> data is incomplete, and flags waste in bills and purchases. A person keeps the final say.
> #SDG12 #10Alytics

## Before submitting
- [ ] Check the official requirements (slides, video, length, deadline)
- [ ] Everyone reviews the numbers and the limits
