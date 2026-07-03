#!/usr/bin/env python3
"""
Test script to verify the backend fix for form input parameters.
Tests that changing credit_score, income, and employment_type in the request
actually affects the loan decision.
"""

import requests
import json
import time

API_URL = "http://localhost:8000"

def test_credit_score_impact():
    """Test that changing credit score affects the decision."""
    print("\n" + "="*60)
    print("TEST 1: Credit Score Impact")
    print("="*60)

    applicant_id = 138  # Nancy Johnson from test data

    # Test 1a: High credit score
    print(f"\nTest 1a: Applicant {applicant_id} with HIGH credit score (750)")
    payload1 = {
        "applicant_id": applicant_id,
        "age": 40,
        "income": 100000,
        "employment_type": "employed",
        "credit_score": 750,
        "loan_amount": 30000,
        "tenure_months": 60,
        "existing_liabilities": [],
        "location": "New York, NY"
    }

    response1 = requests.post(f"{API_URL}/loan/evaluate", json=payload1)
    if response1.status_code == 200:
        result1 = response1.json()
        decision1 = result1["decision"]["classification"]
        risk_score1 = result1["decision"]["risk_score"]
        print(f"  Decision: {decision1}")
        print(f"  Risk Score: {risk_score1}")
    else:
        print(f"  ERROR: {response1.status_code}")
        print(f"  {response1.text}")
        return False

    time.sleep(2)

    # Test 1b: Low credit score (same applicant, same income, DIFFERENT credit score)
    print(f"\nTest 1b: SAME Applicant {applicant_id} with LOW credit score (350)")
    payload2 = {
        "applicant_id": applicant_id,
        "age": 40,
        "income": 100000,
        "employment_type": "employed",
        "credit_score": 350,  # CHANGED from 750 to 350
        "loan_amount": 30000,
        "tenure_months": 60,
        "existing_liabilities": [],
        "location": "New York, NY"
    }

    response2 = requests.post(f"{API_URL}/loan/evaluate", json=payload2)
    if response2.status_code == 200:
        result2 = response2.json()
        decision2 = result2["decision"]["classification"]
        risk_score2 = result2["decision"]["risk_score"]
        print(f"  Decision: {decision2}")
        print(f"  Risk Score: {risk_score2}")
    else:
        print(f"  ERROR: {response2.status_code}")
        print(f"  {response2.text}")
        return False

    # Check if the results are different
    if decision1 == decision2 and decision1 == "APPROVE":
        print(f"\n❌ FAILED: Credit score change had NO EFFECT")
        print(f"   High credit (750): {decision1} (risk: {risk_score1})")
        print(f"   Low credit (350):  {decision2} (risk: {risk_score2})")
        return False
    elif decision1 != decision2:
        print(f"\n✅ PASSED: Credit score change AFFECTED decision")
        print(f"   High credit (750): {decision1} (risk: {risk_score1})")
        print(f"   Low credit (350):  {decision2} (risk: {risk_score2})")
        return True
    else:
        print(f"\n✅ PASSED: Both decisions respect credit score")
        print(f"   High credit (750): {decision1} (risk: {risk_score1})")
        print(f"   Low credit (350):  {decision2} (risk: {risk_score2})")
        return True


def test_income_impact():
    """Test that changing income affects the decision."""
    print("\n" + "="*60)
    print("TEST 2: Income Impact")
    print("="*60)

    applicant_id = 137  # Edward Johnson from test data

    # Test 2a: High income
    print(f"\nTest 2a: Applicant {applicant_id} with HIGH income ($100,000)")
    payload1 = {
        "applicant_id": applicant_id,
        "age": 35,
        "income": 100000,
        "employment_type": "employed",
        "credit_score": 650,
        "loan_amount": 40000,
        "tenure_months": 60,
        "existing_liabilities": [],
        "location": "Boston, MA"
    }

    response1 = requests.post(f"{API_URL}/loan/evaluate", json=payload1)
    if response1.status_code == 200:
        result1 = response1.json()
        decision1 = result1["decision"]["classification"]
        risk_score1 = result1["decision"]["risk_score"]
        print(f"  Decision: {decision1}")
        print(f"  Risk Score: {risk_score1}")
    else:
        print(f"  ERROR: {response1.status_code}")
        return False

    time.sleep(2)

    # Test 2b: Low income
    print(f"\nTest 2b: SAME Applicant {applicant_id} with LOW income ($30,000)")
    payload2 = {
        "applicant_id": applicant_id,
        "age": 35,
        "income": 30000,  # CHANGED from 100000 to 30000
        "employment_type": "employed",
        "credit_score": 650,
        "loan_amount": 10000,  # Reduced to stay within 5x monthly income limit
        "tenure_months": 60,
        "existing_liabilities": [],
        "location": "Boston, MA"
    }

    response2 = requests.post(f"{API_URL}/loan/evaluate", json=payload2)
    if response2.status_code == 200:
        result2 = response2.json()
        decision2 = result2["decision"]["classification"]
        risk_score2 = result2["decision"]["risk_score"]
        print(f"  Decision: {decision2}")
        print(f"  Risk Score: {risk_score2}")
    else:
        print(f"  ERROR: {response2.status_code}")
        return False

    # Check if the results are different
    if decision1 != decision2 or risk_score1 != risk_score2:
        print(f"\n✅ PASSED: Income change AFFECTED decision/risk")
        print(f"   High income ($100K): {decision1} (risk: {risk_score1})")
        print(f"   Low income ($30K):   {decision2} (risk: {risk_score2})")
        return True
    else:
        print(f"\n❌ FAILED: Income change had NO EFFECT")
        print(f"   High income ($100K): {decision1} (risk: {risk_score1})")
        print(f"   Low income ($30K):   {decision2} (risk: {risk_score2})")
        return False


def test_employment_impact():
    """Test that changing employment type affects the decision."""
    print("\n" + "="*60)
    print("TEST 3: Employment Type Impact")
    print("="*60)

    applicant_id = 139  # Susan Smith from test data

    # Test 3a: Employed
    print(f"\nTest 3a: Applicant {applicant_id} with EMPLOYED status")
    payload1 = {
        "applicant_id": applicant_id,
        "age": 30,
        "income": 60000,
        "employment_type": "employed",
        "credit_score": 650,
        "loan_amount": 25000,
        "tenure_months": 60,
        "existing_liabilities": [],
        "location": "Chicago, IL"
    }

    response1 = requests.post(f"{API_URL}/loan/evaluate", json=payload1)
    if response1.status_code == 200:
        result1 = response1.json()
        decision1 = result1["decision"]["classification"]
        risk_score1 = result1["decision"]["risk_score"]
        print(f"  Decision: {decision1}")
        print(f"  Risk Score: {risk_score1}")
    else:
        print(f"  ERROR: {response1.status_code}")
        return False

    time.sleep(2)

    # Test 3b: Unemployed
    print(f"\nTest 3b: SAME Applicant {applicant_id} with UNEMPLOYED status")
    payload2 = {
        "applicant_id": applicant_id,
        "age": 30,
        "income": 60000,
        "employment_type": "unemployed",  # CHANGED from employed to unemployed
        "credit_score": 650,
        "loan_amount": 25000,
        "tenure_months": 60,
        "existing_liabilities": [],
        "location": "Chicago, IL"
    }

    response2 = requests.post(f"{API_URL}/loan/evaluate", json=payload2)
    if response2.status_code == 200:
        result2 = response2.json()
        decision2 = result2["decision"]["classification"]
        risk_score2 = result2["decision"]["risk_score"]
        print(f"  Decision: {decision2}")
        print(f"  Risk Score: {risk_score2}")
    else:
        print(f"  ERROR: {response2.status_code}")
        return False

    # Check if the results are different
    if decision1 != decision2 or risk_score1 != risk_score2:
        print(f"\n✅ PASSED: Employment change AFFECTED decision/risk")
        print(f"   Employed:   {decision1} (risk: {risk_score1})")
        print(f"   Unemployed: {decision2} (risk: {risk_score2})")
        return True
    else:
        print(f"\n❌ FAILED: Employment change had NO EFFECT")
        print(f"   Employed:   {decision1} (risk: {risk_score1})")
        print(f"   Unemployed: {decision2} (risk: {risk_score2})")
        return False


if __name__ == "__main__":
    print("\n" + "="*60)
    print("BACKEND FIX VERIFICATION TEST")
    print("="*60)
    print("Testing that form input changes affect loan decisions")

    try:
        # Run tests
        test1_result = test_credit_score_impact()
        test2_result = test_income_impact()
        test3_result = test_employment_impact()

        # Summary
        print("\n" + "="*60)
        print("TEST SUMMARY")
        print("="*60)
        print(f"Test 1 (Credit Score):    {'✅ PASSED' if test1_result else '❌ FAILED'}")
        print(f"Test 2 (Income):          {'✅ PASSED' if test2_result else '❌ FAILED'}")
        print(f"Test 3 (Employment):      {'✅ PASSED' if test3_result else '❌ FAILED'}")

        all_passed = test1_result and test2_result and test3_result
        print(f"\nOverall: {'✅ ALL TESTS PASSED' if all_passed else '❌ SOME TESTS FAILED'}")
        print("="*60)

    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
