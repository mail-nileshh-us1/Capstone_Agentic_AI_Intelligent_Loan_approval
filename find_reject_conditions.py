#!/usr/bin/env python3
"""
Find what conditions result in REJECT for applicant 138.
"""

import requests
import json

API_URL = "http://localhost:8000"
APPLICANT_ID = 138

def test_scenario(description, age, income, employment, credit_score, loan_amount, liabilities):
    """Test a specific scenario."""
    payload = {
        "applicant_id": APPLICANT_ID,
        "age": age,
        "income": income,
        "employment_type": employment,
        "credit_score": credit_score,
        "loan_amount": loan_amount,
        "tenure_months": 60,
        "existing_liabilities": liabilities,
        "location": "San Diego, CA"
    }

    response = requests.post(f"{API_URL}/loan/evaluate", json=payload)
    if response.status_code == 200:
        result = response.json()
        decision = result["decision"]["classification"]
        risk_score = result["decision"]["risk_score"]
        dti = result.get("financial_risk", {}).get("debt_to_income_ratio", 0)
        return True, decision, risk_score, dti
    else:
        return False, None, None, None

print("\n" + "="*80)
print("TESTING CONDITIONS FOR REJECT DECISION - Applicant 138")
print("="*80)

scenarios = [
    ("Baseline (current)", 40, 83141, "employed", 670, 30000, []),

    ("Low credit score", 40, 83141, "employed", 300, 30000, []),

    ("Very low income", 40, 25000, "employed", 670, 10000, []),

    ("Unemployed status", 40, 83141, "unemployed", 670, 30000, []),

    ("High debt-to-income (liabilities)", 40, 83141, "employed", 670, 30000, [
        {"type": "credit_card", "balance": 20000, "monthly_payment": 800},
        {"type": "car_loan", "balance": 25000, "monthly_payment": 500},
    ]),

    ("Very high debt load", 40, 83141, "employed", 670, 30000, [
        {"type": "credit_card", "balance": 50000, "monthly_payment": 2000},
        {"type": "mortgage", "balance": 200000, "monthly_payment": 2000},
        {"type": "car_loan", "balance": 30000, "monthly_payment": 600},
    ]),

    ("Poor credit + unemployed", 40, 83141, "unemployed", 300, 30000, []),

    ("Poor credit + low income + high debt", 40, 30000, "employed", 300, 20000, [
        {"type": "credit_card", "balance": 15000, "monthly_payment": 500},
        {"type": "personal_loan", "balance": 10000, "monthly_payment": 300},
    ]),

    ("Low income + unemployed + poor credit", 40, 25000, "unemployed", 300, 15000, [
        {"type": "credit_card", "balance": 10000, "monthly_payment": 400},
    ]),
]

found_reject = False

for description, age, income, employment, credit_score, loan_amount, liabilities in scenarios:
    success, decision, risk_score, dti = test_scenario(
        description, age, income, employment, credit_score, loan_amount, liabilities
    )

    if success:
        dti_str = f"{dti:.1f}%" if dti else "0%"
        liabilities_str = f"{len(liabilities)} liabilities" if liabilities else "No liabilities"

        status = "❌" if decision == "REJECT" else ("⚠️" if decision == "REVIEW" else "✅")

        print(f"\n{status} {description}")
        print(f"   Income: ${income:,} | Credit: {credit_score} | Employment: {employment}")
        print(f"   Loan: ${loan_amount:,} | {liabilities_str} | DTI: {dti_str}")
        print(f"   Decision: {decision} (Risk: {risk_score:.0f})")

        if decision == "REJECT":
            found_reject = True
    else:
        print(f"\n❌ ERROR: {description}")

print("\n" + "="*80)
if found_reject:
    print("✅ REJECT CONDITIONS FOUND ABOVE")
else:
    print("ℹ️  NOTE: For applicant 138, REJECT is difficult to achieve because:")
    print("   • Good income level ($83,141)")
    print("   • Employed status")
    print("   • In the system, rejection typically requires:")
    print("     - BOTH poor credit (300-400) AND high debt-to-income ratio (>50%)")
    print("     - OR multiple severe risk factors combined")

print("="*80)
