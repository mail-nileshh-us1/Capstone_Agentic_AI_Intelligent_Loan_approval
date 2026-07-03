#!/usr/bin/env python3
"""
Find real applicant IDs from database that would result in REJECT decisions.
Looks for applicants with low income, poor credit, unemployment, and liabilities.
"""

import sys
sys.path.insert(0, '/home/ubuntu/Desktop/Loan_Approval_System')

from database.db import init_db
from models.applicant import Applicant
from models.credit_history import CreditHistory
from models.liabilities import Liability

print("\n" + "="*80)
print("FINDING REAL APPLICANT IDS THAT WILL BE REJECTED")
print("="*80)

try:
    db_manager = init_db()
    db = db_manager.get_session()

    # Strategy: Find applicants with characteristics that lead to REJECT
    # 1. Low income (< $45K)
    # 2. Unemployed or poor employment
    # 3. Poor credit (< 600)
    # 4. Have existing liabilities

    print("\n🔍 Searching for high-risk applicants...\n")

    # Get low-income unemployed applicants
    low_risk_applicants = db.query(Applicant).filter(
        Applicant.annual_income < 45000,
        Applicant.employment_status == "unemployed"
    ).all()

    candidates = []

    for app in low_risk_applicants[:50]:  # Check first 50
        # Get credit history
        credit = db.query(CreditHistory).filter(
            CreditHistory.applicant_id == app.applicant_id
        ).first()

        # Get liabilities
        liabilities = db.query(Liability).filter(
            Liability.applicant_id == app.applicant_id
        ).all()

        # Check if this is a good REJECT candidate
        if credit and credit.credit_score < 600 and liabilities:
            candidates.append({
                'id': app.applicant_id,
                'name': f"{app.first_name} {app.last_name}",
                'income': float(app.annual_income),
                'employment': app.employment_status,
                'credit_score': credit.credit_score,
                'liabilities_count': len(liabilities),
                'total_liability_balance': sum(float(l.current_balance) for l in liabilities),
                'total_monthly_payment': sum(float(l.monthly_payment) for l in liabilities),
            })

    if not candidates:
        print("❌ No perfect candidates found. Trying broader search...\n")

        # Broader search: Just low income + unemployed
        unemployed = db.query(Applicant).filter(
            Applicant.employment_status == "unemployed",
            Applicant.annual_income < 50000
        ).limit(20).all()

        for app in unemployed:
            credit = db.query(CreditHistory).filter(
                CreditHistory.applicant_id == app.applicant_id
            ).first()

            liabilities = db.query(Liability).filter(
                Liability.applicant_id == app.applicant_id
            ).all()

            if credit:
                candidates.append({
                    'id': app.applicant_id,
                    'name': f"{app.first_name} {app.last_name}",
                    'income': float(app.annual_income),
                    'employment': app.employment_status,
                    'credit_score': credit.credit_score,
                    'liabilities_count': len(liabilities),
                    'total_liability_balance': sum(float(l.current_balance) for l in liabilities) if liabilities else 0,
                    'total_monthly_payment': sum(float(l.monthly_payment) for l in liabilities) if liabilities else 0,
                })

    db.close()

    if not candidates:
        print("⚠️  No candidates found matching REJECT profile")
        sys.exit(1)

    # Sort by how likely to reject (low income + poor credit + unemployed + debt)
    candidates_sorted = sorted(
        candidates,
        key=lambda x: (
            x['employment'] == 'unemployed',
            -x['income'],
            x['credit_score'],
            -x['total_monthly_payment']
        ),
        reverse=True
    )

    print("="*80)
    print("✅ FOUND REJECT CANDIDATES")
    print("="*80)

    for i, app in enumerate(candidates_sorted[:5], 1):
        dti = (app['total_monthly_payment'] / (app['income'] / 12)) * 100 if app['income'] > 0 else 0

        print(f"\n🎯 CANDIDATE {i}:")
        print(f"   Applicant ID: {app['id']}")
        print(f"   Name: {app['name']}")
        print(f"   Income: ${app['income']:,.0f}")
        print(f"   Employment: {app['employment'].upper()}")
        print(f"   Credit Score: {app['credit_score']}")
        print(f"   Liabilities: {app['liabilities_count']} (${app['total_liability_balance']:,.0f} total)")
        print(f"   Monthly Payments: ${app['total_monthly_payment']:,.0f}")
        print(f"   DTI Ratio: {dti:.1f}%")
        print(f"\n   ➜ Likelihood of REJECT: HIGH ❌")

    print("\n" + "="*80)
    print("TOP 2 RECOMMENDED FOR TESTING")
    print("="*80)

    top_2 = candidates_sorted[:2]

    for idx, app in enumerate(top_2, 1):
        dti = (app['total_monthly_payment'] / (app['income'] / 12)) * 100 if app['income'] > 0 else 0

        print(f"\n📌 APPLICATION #{idx}")
        print(f"   Applicant ID: {app['id']}")
        print(f"   Name: {app['name']}")
        print(f"   Income: ${app['income']:,.0f}")
        print(f"   Employment: {app['employment'].upper()}")
        print(f"   Credit Score: {app['credit_score']}")
        print(f"   Existing Liabilities: {app['liabilities_count']}")
        print(f"   Total Monthly Payments: ${app['total_monthly_payment']:,.0f}")
        print(f"   Estimated DTI: {dti:.1f}%")

        print(f"\n   📋 HOW TO TEST IN STREAMLIT:")
        print(f"      1. Open: http://localhost:8501")
        print(f"      2. Select Applicant ID: {app['id']}")
        print(f"      3. Click 'Evaluate Loan'")
        print(f"      4. Expected Result: ❌ REJECT (already high-risk profile)")
        print(f"      5. OR modify to make even worse (lower credit, add debt)")

    print("\n" + "="*80)
    print("✅ TEST THESE TWO APPLICATION IDs FOR REJECT")
    print("="*80)
    print(f"\nApp ID 1: {top_2[0]['id']} - {top_2[0]['name']}")
    print(f"App ID 2: {top_2[1]['id']} - {top_2[1]['name']}")
    print("\n" + "="*80 + "\n")

except Exception as e:
    print(f"❌ Error: {str(e)}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
