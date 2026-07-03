#!/usr/bin/env python3
"""
Find REJECT examples by testing various applicants via the API.
"""

import requests
import json
import time

API_URL = "http://localhost:8000"

def test_scenario(applicant_id, age, income, employment, credit_score, loan_amount, liabilities):
    """Test a loan evaluation scenario."""
    payload = {
        "applicant_id": applicant_id,
        "age": age,
        "income": income,
        "employment_type": employment,
        "credit_score": credit_score,
        "loan_amount": loan_amount,
        "tenure_months": 60,
        "existing_liabilities": liabilities,
        "location": "Test City, ST"
    }

    try:
        response = requests.post(f"{API_URL}/loan/evaluate", json=payload, timeout=30)
        if response.status_code == 200:
            result = response.json()
            decision = result["decision"]["classification"]
            risk_score = result["decision"]["risk_score"]
            return decision, risk_score, True
        else:
            return None, None, False
    except:
        return None, None, False

print("\n" + "="*80)
print("TESTING SCENARIOS TO FIND REJECT CONDITIONS")
print("="*80)

# Get list of available applicants first
response = requests.get(f"{API_URL}/applicants?limit=20")
if response.status_code == 200:
    applicants_list = response.json()["applicants"]
    print(f"\n📊 Found {len(applicants_list)} test applicants")

print("\n" + "="*80)
print("SCENARIO TESTING")
print("="*80)

reject_scenarios = []
review_scenarios = []
approve_scenarios = []

scenarios = [
    # (description, applicant_id, age, income, employment, credit_score, loan_amount, liabilities)

    # High risk scenarios
    ("Very low income + Unemployed + Poor credit + High debt", 136, 35, 20000, "unemployed", 300, 10000, [
        {"type": "credit_card", "balance": 10000, "monthly_payment": 400},
        {"type": "personal_loan", "balance": 5000, "monthly_payment": 200},
    ]),

    ("Low income + Unemployed + Poor credit", 136, 35, 30000, "unemployed", 350, 15000, []),

    ("Very high existing debt (DTI > 50%)", 136, 35, 40000, "employed", 600, 20000, [
        {"type": "mortgage", "balance": 200000, "monthly_payment": 2000},
        {"type": "credit_card", "balance": 30000, "monthly_payment": 1000},
    ]),

    ("Poor credit + Multiple liabilities", 137, 35, 50000, "employed", 400, 25000, [
        {"type": "credit_card", "balance": 25000, "monthly_payment": 800},
        {"type": "car_loan", "balance": 20000, "monthly_payment": 500},
        {"type": "personal_loan", "balance": 10000, "monthly_payment": 300},
    ]),

    ("Unemployed with heavy debt load", 138, 35, 60000, "unemployed", 650, 30000, [
        {"type": "credit_card", "balance": 40000, "monthly_payment": 1500},
    ]),

    # Medium risk
    ("Moderate income + Fair credit + Some debt", 139, 35, 60000, "employed", 600, 25000, [
        {"type": "credit_card", "balance": 10000, "monthly_payment": 400},
    ]),

    # Low risk
    ("Good income + Good credit + No debt", 140, 35, 100000, "employed", 750, 50000, []),

    ("Very poor credit + Very low income", 136, 35, 25000, "employed", 300, 10000, []),
]

print("\n")
for description, app_id, age, income, employment, credit_score, loan_amount, liabilities in scenarios:
    decision, risk_score, success = test_scenario(
        app_id, age, income, employment, credit_score, loan_amount, liabilities
    )

    if success:
        icon = "❌" if decision == "REJECT" else ("⚠️" if decision == "REVIEW" else "✅")
        dti_percent = sum(l.get("monthly_payment", 0) for l in liabilities) / (income / 12) * 100 if income > 0 else 0

        print(f"{icon} {description}")
        print(f"   Income: ${income:,} | Credit: {credit_score} | Employment: {employment}")
        print(f"   Loan: ${loan_amount:,} | DTI: {dti_percent:.1f}% | Risk: {risk_score:.0f}")
        print(f"   Decision: {decision}")

        if decision == "REJECT":
            reject_scenarios.append({
                "description": description,
                "app_id": app_id,
                "age": age,
                "income": income,
                "employment": employment,
                "credit_score": credit_score,
                "loan_amount": loan_amount,
                "liabilities": liabilities,
                "risk_score": risk_score,
            })
        elif decision == "REVIEW":
            review_scenarios.append((description, app_id))
        else:
            approve_scenarios.append((description, app_id))

        print()
        time.sleep(1)  # Rate limiting
    else:
        print(f"❌ ERROR testing: {description}\n")

print("="*80)
print("RESULTS SUMMARY")
print("="*80)

if reject_scenarios:
    print(f"\n✅ FOUND {len(reject_scenarios)} REJECT SCENARIO(S)!")
    print("\n" + "-"*80)
    for scenario in reject_scenarios:
        print(f"\n🎯 REJECT EXAMPLE:")
        print(f"   Applicant ID: {scenario['app_id']}")
        print(f"   {scenario['description']}")
        print(f"\n   Form Field Values:")
        print(f"   • Income: ${scenario['income']:,}")
        print(f"   • Employment: {scenario['employment'].upper()}")
        print(f"   • Credit Score: {scenario['credit_score']}")
        print(f"   • Loan Amount: ${scenario['loan_amount']:,}")
        print(f"   • Age: {scenario['age']}")

        if scenario['liabilities']:
            print(f"\n   Existing Liabilities:")
            for liability in scenario['liabilities']:
                print(f"      • {liability['type']}: ${liability['balance']:,} balance, ${liability['monthly_payment']:,}/month payment")
        else:
            print(f"\n   Existing Liabilities: None")

        print(f"\n   ➜ Result: REJECT (Risk Score: {scenario['risk_score']:.0f})")
        print(f"\n   📋 HOW TO TEST IN STREAMLIT:")
        print(f"      1. Open http://localhost:8501")
        print(f"      2. Select Applicant: {scenario['app_id']}")
        print(f"      3. Modify form fields to match above values")
        print(f"      4. Click 'Evaluate Loan'")
        print(f"      5. Observe: ❌ REJECT decision")
        print("\n" + "-"*80)

else:
    print("\n⚠️  No REJECT scenarios found in basic tests")
    print("\nTo get REJECT, combine several risk factors:")
    print("  • Credit Score: 300-400 (very poor)")
    print("  • Income: $20,000-$40,000 (low)")
    print("  • Employment: UNEMPLOYED")
    print("  • Existing Liabilities: $2,000+ monthly payments")
    print("  • Loan Amount: $15,000-$30,000")

print("\n" + "="*80)
print("INTERACTIVE TESTING GUIDE")
print("="*80)
print("""
To test in Streamlit UI:

1. Start Streamlit:
   streamlit run ui/app.py

2. Open browser:
   http://localhost:8501

3. Select any applicant

4. Modify fields to test scenarios:

   ✅ EASY APPROVE:
      • Credit Score: 750+
      • Income: $80,000+
      • Employment: Employed
      • No liabilities
      Result: ✅ APPROVE

   ⚠️  EASY REVIEW:
      • Credit Score: 600-650
      • Income: $50,000-$80,000
      • Employment: Employed
      Result: ⚠️ REVIEW

   ❌ HARD REJECT (requires combination):
      • Credit Score: 300-350
      • Income: $20,000-$30,000
      • Employment: Unemployed
      • Add high liabilities: $1,500+ monthly
      Result: ❌ REJECT

5. Click "🔍 Evaluate Loan" to see results
""")
print("="*80 + "\n")
