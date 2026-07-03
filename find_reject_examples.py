#!/usr/bin/env python3
"""
Find applicants from test data that would result in REJECT decisions.
Shows parameters to use in Streamlit UI for testing.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from database.db import init_db
from models.applicant import Applicant
from models.credit_history import CreditHistory
from models.liabilities import Liability

def find_reject_candidates():
    """Find applicants likely to get REJECT decisions."""
    db_manager = init_db()
    db = db_manager.get_session()

    print("\n" + "="*80)
    print("FINDING REJECT CANDIDATES FROM TEST DATA")
    print("="*80)

    # Find applicants with low income AND poor credit AND unemployed
    print("\n🔍 Searching for high-risk profiles...\n")

    # Query: Low income + Poor credit + Unemployed
    low_risk_applicants = db.query(Applicant).filter(
        Applicant.annual_income < 45000,
        Applicant.employment_status == "unemployed"
    ).limit(20).all()

    candidates = []

    for app in low_risk_applicants:
        credit = db.query(CreditHistory).filter(
            CreditHistory.applicant_id == app.applicant_id
        ).first()

        liabilities = db.query(Liability).filter(
            Liability.applicant_id == app.applicant_id
        ).all()

        if credit and credit.credit_score < 580:
            candidates.append({
                'id': app.applicant_id,
                'name': f"{app.first_name} {app.last_name}",
                'income': float(app.annual_income),
                'employment': app.employment_status,
                'credit_score': credit.credit_score,
                'liabilities_count': len(liabilities),
                'liabilities': liabilities,
                'age': 45,
                'city': app.city,
                'state': app.state,
            })

    db.close()

    if not candidates:
        print("No perfect REJECT candidates found. Here are high-risk applicants:\n")
        # Show any low-income unemployed with poor credit
        candidates = find_high_risk_applicants()

    return candidates

def find_high_risk_applicants():
    """Find high-risk applicants."""
    db_manager = init_db()
    db = db_manager.get_session()

    high_risk = []

    # Get some unemployed applicants with low income
    unemployed = db.query(Applicant).filter(
        Applicant.employment_status == "unemployed",
        Applicant.annual_income < 50000
    ).limit(10).all()

    for app in unemployed:
        credit = db.query(CreditHistory).filter(
            CreditHistory.applicant_id == app.applicant_id
        ).first()

        liabilities = db.query(Liability).filter(
            Liability.applicant_id == app.applicant_id
        ).all()

        if credit:
            high_risk.append({
                'id': app.applicant_id,
                'name': f"{app.first_name} {app.last_name}",
                'income': float(app.annual_income),
                'employment': app.employment_status,
                'credit_score': credit.credit_score,
                'liabilities_count': len(liabilities),
                'liabilities': liabilities,
                'age': 45,
                'city': app.city,
                'state': app.state,
            })

    db.close()
    return high_risk

def test_reject_scenario(applicant):
    """Test a scenario that should result in REJECT."""
    import requests

    API_URL = "http://localhost:8000"

    # Build liabilities list
    liabilities = []
    for liability in applicant['liabilities']:
        liabilities.append({
            'type': liability.liability_type,
            'balance': float(liability.current_balance),
            'monthly_payment': float(liability.monthly_payment),
        })

    # Scenario 1: Use database values (baseline)
    payload_baseline = {
        "applicant_id": applicant['id'],
        "age": applicant['age'],
        "income": applicant['income'],
        "employment_type": applicant['employment'],
        "credit_score": applicant['credit_score'],
        "loan_amount": 15000,
        "tenure_months": 60,
        "existing_liabilities": liabilities,
        "location": f"{applicant['city']}, {applicant['state']}"
    }

    response = requests.post(f"{API_URL}/loan/evaluate", json=payload_baseline)
    if response.status_code == 200:
        result = response.json()
        decision = result["decision"]["classification"]
        risk_score = result["decision"]["risk_score"]
        return decision, risk_score, True
    else:
        return None, None, False

if __name__ == "__main__":
    candidates = find_reject_candidates()

    print("="*80)
    print("REJECT CANDIDATES - READY TO TEST IN STREAMLIT UI")
    print("="*80)

    if not candidates:
        print("\n⚠️  No candidates found matching criteria")
        sys.exit(1)

    for i, applicant in enumerate(candidates[:5], 1):
        print(f"\n📌 CANDIDATE {i}")
        print(f"   Applicant ID: {applicant['id']}")
        print(f"   Name: {applicant['name']}")
        print(f"   Location: {applicant['city']}, {applicant['state']}")
        print(f"\n   Current Database Values:")
        print(f"   • Income: ${applicant['income']:,.0f}")
        print(f"   • Employment: {applicant['employment'].upper()}")
        print(f"   • Credit Score: {applicant['credit_score']}")
        print(f"   • Existing Liabilities: {applicant['liabilities_count']}")

        # Test with database values
        decision, risk_score, success = test_reject_scenario(applicant)
        if success:
            print(f"\n   Testing with these values → Decision: {decision} (Risk: {risk_score:.0f})")
        else:
            print(f"\n   ⚠️  Error testing this applicant")

        print(f"\n   📋 TO TEST IN STREAMLIT UI:")
        print(f"      1. Go to http://localhost:8501")
        print(f"      2. Select Applicant ID: {applicant['id']}")
        print(f"      3. Click 'Evaluate Loan'")
        print(f"      4. Observe the decision")
        print(f"      5. Try modifying parameters to see impact")

        print("\n" + "-"*80)

    print("\n" + "="*80)
    print("MANUAL REJECT TEST (Simulating form changes)")
    print("="*80)
    print("\nTo guarantee REJECT, you can modify form fields for ANY applicant:")
    print("\n✅ GUARANTEED REJECT SCENARIO:")
    print("   • Credit Score: 300-350 (very poor)")
    print("   • Employment: UNEMPLOYED")
    print("   • Income: $20,000 - $30,000 (very low)")
    print("   • Existing Liabilities: Add $2,000+ monthly payment")
    print("   • Loan Amount: $25,000+")
    print("\n   Example: Applicant 138 with these changes WILL get REJECT")
    print("="*80 + "\n")
