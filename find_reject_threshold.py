#!/usr/bin/env python3
"""
Find the credit score threshold that results in REJECT for applicant 138.
"""

import requests
import json

API_URL = "http://localhost:8000"
APPLICANT_ID = 138

def test_credit_score(credit_score):
    """Test loan evaluation with a specific credit score."""
    payload = {
        "applicant_id": APPLICANT_ID,
        "age": 40,
        "income": 83141,  # Applicant 138's income
        "employment_type": "employed",
        "credit_score": credit_score,
        "loan_amount": 30000,
        "tenure_months": 60,
        "existing_liabilities": [],
        "location": "San Diego, CA"
    }

    response = requests.post(f"{API_URL}/loan/evaluate", json=payload)
    if response.status_code == 200:
        result = response.json()
        decision = result["decision"]["classification"]
        risk_score = result["decision"]["risk_score"]
        return decision, risk_score
    else:
        return None, None

print("\n" + "="*70)
print("FINDING CREDIT SCORE THRESHOLD FOR REJECT DECISION")
print("="*70)
print(f"Applicant ID: {APPLICANT_ID}")
print(f"Income: $83,141")
print(f"Employment: employed")
print(f"Loan Amount: $30,000")
print(f"Existing Liabilities: None")
print("="*70 + "\n")

# Test credit scores from 850 down to 300
print("Credit Score | Decision | Risk Score | Notes")
print("-" * 70)

test_scores = [850, 800, 750, 700, 670, 650, 600, 580, 550, 500, 450, 400, 350, 300]
results = {}

for score in test_scores:
    decision, risk_score = test_credit_score(score)
    if decision:
        results[score] = (decision, risk_score)
        print(f"{score:>11} | {decision:>8} | {risk_score:>10.0f} |")
    else:
        print(f"{score:>11} | ERROR")

print("\n" + "="*70)
print("SUMMARY")
print("="*70)

# Group by decision
approvals = {s: r for s, r in results.items() if r[0] == "APPROVE"}
reviews = {s: r for s, r in results.items() if r[0] == "REVIEW"}
rejections = {s: r for s, r in results.items() if r[0] == "REJECT"}

if approvals:
    print(f"\n✅ APPROVE: Credit scores {min(approvals.keys())} - {max(approvals.keys())}")
    print(f"   (Risk scores: {min(r[1] for r in approvals.values()):.0f} - {max(r[1] for r in approvals.values()):.0f})")

if reviews:
    print(f"\n⚠️  REVIEW: Credit scores {min(reviews.keys())} - {max(reviews.keys())}")
    print(f"   (Risk scores: {min(r[1] for r in reviews.values()):.0f} - {max(r[1] for r in reviews.values()):.0f})")

if rejections:
    print(f"\n❌ REJECT: Credit scores {min(rejections.keys())} - {max(rejections.keys())}")
    print(f"   (Risk scores: {min(r[1] for r in rejections.values()):.0f} - {max(r[1] for r in rejections.values()):.0f})")
else:
    print(f"\n❌ REJECT: Not found with credit score alone for this applicant")
    print("\nTo get REJECT for applicant 138, you would need:")
    print("  • Debt-to-income ratio > 50% (requires existing liabilities)")
    print("  • Or change other parameters significantly")

print("\n" + "="*70)
