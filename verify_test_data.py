#!/usr/bin/env python3
"""
Verify that 1000 test records were generated correctly.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database.db import init_db
from models.applicant import Applicant
from models.credit_history import CreditHistory
from models.liabilities import Liability
from models.loan_application import LoanApplication
from sqlalchemy import func

def verify_test_data():
    """Verify test data integrity."""
    print("\n" + "="*70)
    print("TEST DATA VERIFICATION")
    print("="*70)

    db_manager = init_db()
    db = db_manager.get_session()

    try:
        # Count records
        applicant_count = db.query(Applicant).count()
        credit_history_count = db.query(CreditHistory).count()
        liability_count = db.query(Liability).count()
        loan_app_count = db.query(LoanApplication).count()

        print(f"\n📊 Record Counts:")
        print(f"  • Applicants: {applicant_count}")
        print(f"  • Credit Histories: {credit_history_count}")
        print(f"  • Liabilities: {liability_count}")
        print(f"  • Loan Applications: {loan_app_count}")
        print(f"  • Total Records: {applicant_count + credit_history_count + liability_count + loan_app_count}")

        # Verify counts match expectations
        checks = {
            "Applicants (expect 1000)": applicant_count == 1000,
            "Credit Histories (expect 1000)": credit_history_count == 1000,
            "Liabilities (expect ~950)": 900 <= liability_count <= 1000,
            "Loan Applications (expect 1000)": loan_app_count == 1000,
        }

        print(f"\n✓ Data Volume Checks:")
        all_passed = True
        for check, passed in checks.items():
            status = "✓ PASS" if passed else "✗ FAIL"
            print(f"  {status}: {check}")
            if not passed:
                all_passed = False

        # Analyze income distribution
        print(f"\n💰 Income Distribution Analysis:")
        high_income = db.query(func.count(Applicant.applicant_id)).filter(
            Applicant.annual_income >= 80000
        ).scalar()
        low_income = db.query(func.count(Applicant.applicant_id)).filter(
            Applicant.annual_income < 45000
        ).scalar()
        mid_income = db.query(func.count(Applicant.applicant_id)).filter(
            Applicant.annual_income >= 45000,
            Applicant.annual_income < 80000
        ).scalar()

        print(f"  • High Income (≥$80K): {high_income} applicants")
        print(f"  • Low Income (<$45K): {low_income} applicants")
        print(f"  • Mid Income ($45K-$80K): {mid_income} applicants")

        # Analyze credit score distribution
        print(f"\n📈 Credit Score Distribution:")
        excellent = db.query(func.count(CreditHistory.credit_history_id)).filter(
            CreditHistory.credit_score >= 700
        ).scalar()
        good = db.query(func.count(CreditHistory.credit_history_id)).filter(
            CreditHistory.credit_score >= 600,
            CreditHistory.credit_score < 700
        ).scalar()
        fair = db.query(func.count(CreditHistory.credit_history_id)).filter(
            CreditHistory.credit_score >= 500,
            CreditHistory.credit_score < 600
        ).scalar()
        poor = db.query(func.count(CreditHistory.credit_history_id)).filter(
            CreditHistory.credit_score < 500
        ).scalar()

        print(f"  • Excellent (700+): {excellent} applicants")
        print(f"  • Good (600-699): {good} applicants")
        print(f"  • Fair (500-599): {fair} applicants")
        print(f"  • Poor (<500): {poor} applicants")

        # Analyze employment distribution
        print(f"\n👔 Employment Distribution:")
        employed = db.query(func.count(Applicant.applicant_id)).filter(
            Applicant.employment_status == "employed"
        ).scalar()
        self_employed = db.query(func.count(Applicant.applicant_id)).filter(
            Applicant.employment_status == "self_employed"
        ).scalar()
        retired = db.query(func.count(Applicant.applicant_id)).filter(
            Applicant.employment_status == "retired"
        ).scalar()
        unemployed = db.query(func.count(Applicant.applicant_id)).filter(
            Applicant.employment_status == "unemployed"
        ).scalar()

        print(f"  • Employed: {employed} applicants")
        print(f"  • Self-Employed: {self_employed} applicants")
        print(f"  • Retired: {retired} applicants")
        print(f"  • Unemployed: {unemployed} applicants")

        # Verify unique emails and phones
        print(f"\n🔐 Data Uniqueness Checks:")
        unique_emails = db.query(func.count(func.distinct(Applicant.email))).scalar()
        unique_phones = db.query(func.count(func.distinct(Applicant.phone))).scalar()

        email_check = unique_emails == applicant_count
        phone_check = unique_phones == applicant_count

        print(f"  {'✓' if email_check else '✗'} Unique Emails: {unique_emails}/{applicant_count}")
        print(f"  {'✓' if phone_check else '✗'} Unique Phones: {unique_phones}/{applicant_count}")

        if not (email_check and phone_check):
            all_passed = False

        # Verify age range
        print(f"\n🎂 Age Analysis:")
        applicants = db.query(Applicant).all()
        ages = []
        for app in applicants:
            from datetime import datetime
            age = (datetime.now().date() - app.date_of_birth).days // 365
            ages.append(age)

        if ages:
            print(f"  • Min Age: {min(ages)} years")
            print(f"  • Max Age: {max(ages)} years")
            print(f"  • Average Age: {sum(ages)//len(ages)} years")

        # Data completeness
        print(f"\n✅ Data Completeness Checks:")
        all_with_credit = applicant_count == credit_history_count
        all_with_loan = applicant_count == loan_app_count
        most_with_liability = liability_count > (applicant_count * 0.3)

        print(f"  {'✓' if all_with_credit else '✗'} All applicants have credit history: {all_with_credit}")
        print(f"  {'✓' if all_with_loan else '✗'} All applicants have loan application: {all_with_loan}")
        print(f"  {'✓' if most_with_liability else '✗'} ~40% have liabilities: {most_with_liability}")

        if not (all_with_credit and all_with_loan and most_with_liability):
            all_passed = False

        # Final verdict
        print(f"\n" + "="*70)
        if all_passed:
            print("✅ ALL VERIFICATION CHECKS PASSED")
            print("="*70)
            print("\nThe 1000 test records are ready for evaluation!")
            print("\nNext steps:")
            print("  1. Start API: python api/main.py")
            print("  2. Start UI: streamlit run ui/app.py")
            print("  3. Run evaluations on test data")
            print("  4. Analyze APPROVE/REJECT/REVIEW outcomes")
            print("="*70)
            return 0
        else:
            print("⚠️  SOME VERIFICATION CHECKS FAILED")
            print("="*70)
            return 1

    except Exception as e:
        print(f"\n✗ Error during verification: {str(e)}")
        return 1
    finally:
        db.close()


if __name__ == "__main__":
    sys.exit(verify_test_data())
