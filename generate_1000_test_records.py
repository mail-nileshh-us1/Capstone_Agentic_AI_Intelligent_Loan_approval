#!/usr/bin/env python3
"""
Generate 1000 test records to populate the Loan Approval System database.
Produces varied outcomes: APPROVE, REJECT, REVIEW
"""

import logging
import sys
import os
from datetime import datetime, timedelta
from decimal import Decimal
import random
from typing import List, Tuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy.orm import Session
from database.db import init_db
from models.applicant import Applicant
from models.credit_history import CreditHistory
from models.liabilities import Liability
from models.loan_application import LoanApplication

logger = logging.getLogger(__name__)


class TestDataGenerator:
    """Generate 1000 test records with varied outcomes."""

    FIRST_NAMES = [
        "James", "Mary", "Robert", "Patricia", "Michael", "Jennifer", "William", "Linda",
        "David", "Barbara", "Richard", "Susan", "Joseph", "Jessica", "Thomas", "Sarah",
        "Charles", "Karen", "Christopher", "Nancy", "Daniel", "Elizabeth", "Matthew", "Lisa",
        "Mark", "Jennifer", "Donald", "Barbara", "George", "Nancy", "Kenneth", "Lisa",
        "Steven", "Sarah", "Paul", "Karen", "Andrew", "Nancy", "Joshua", "Lisa",
        "Kevin", "Jessica", "Ronald", "Sarah", "George", "Patricia", "Edward", "Jennifer",
    ]

    LAST_NAMES = [
        "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
        "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson",
        "Thomas", "Taylor", "Moore", "Jackson", "Martin", "Lee", "Perez", "Thompson",
        "White", "Harris", "Sanchez", "Clark", "Ramirez", "Lewis", "Robinson", "Young",
        "Allen", "King", "Wright", "Scott", "Torres", "Peterson", "Phillips", "Campbell",
    ]

    EMPLOYERS = [
        "Google", "Microsoft", "Apple", "Amazon", "Meta", "Tesla", "Netflix", "Adobe",
        "Salesforce", "Oracle", "IBM", "Intel", "Cisco", "VMware", "Stripe", "Databricks",
        "Square", "Slack", "Zoom", "Uber", "Lyft", "DoorDash", "SpaceX", "Airbnb",
        "Bank of America", "JPMorgan Chase", "Wells Fargo", "Citibank", "Goldman Sachs",
        "Morgan Stanley", "Merrill Lynch", "Vanguard", "Fidelity", "Charles Schwab",
    ]

    CITIES = [
        "New York", "Los Angeles", "Chicago", "Houston", "Phoenix", "Philadelphia",
        "San Antonio", "San Diego", "Dallas", "San Jose", "Austin", "Jacksonville",
        "Denver", "Boston", "Seattle", "Miami", "Atlanta", "Portland", "Vegas", "Nashville",
        "Charlotte", "Detroit", "Cleveland", "Washington", "Memphis", "Minneapolis",
    ]

    STATES = [
        "NY", "CA", "IL", "TX", "AZ", "PA", "TX", "CA", "TX", "CA", "TX", "FL",
        "CO", "MA", "WA", "FL", "GA", "OR", "NV", "TN", "NC", "MI", "OH", "DC", "MN",
    ]

    LIABILITY_TYPES = [
        "credit_card", "auto_loan", "mortgage", "personal_loan", "student_loan",
    ]

    JOB_TITLES = [
        "Software Engineer", "Data Scientist", "Product Manager", "Business Analyst",
        "DevOps Engineer", "Frontend Developer", "Backend Developer", "Full Stack Developer",
        "QA Engineer", "Solutions Architect", "Technical Lead", "Engineering Manager",
        "Consultant", "Accountant", "Financial Analyst", "Marketing Manager",
        "Sales Executive", "HR Manager", "Operations Manager", "Project Manager",
    ]

    @staticmethod
    def generate_applicant_id() -> int:
        """Generate unique applicant ID."""
        return random.randint(100000, 999999)

    @staticmethod
    def generate_email(first_name: str, last_name: str, index: int = 0) -> str:
        """Generate realistic email with uniqueness."""
        domains = ["gmail.com", "yahoo.com", "outlook.com", "company.com", "email.com"]
        base_email = f"{first_name.lower()}.{last_name.lower()}"
        if index > 0:
            base_email = f"{base_email}{index}"
        return f"{base_email}@{random.choice(domains)}"

    @staticmethod
    def generate_phone() -> str:
        """Generate realistic phone number."""
        return f"({random.randint(200, 999)})-{random.randint(200, 999)}-{random.randint(1000, 9999)}"

    @staticmethod
    def generate_zip_code() -> str:
        """Generate realistic zip code."""
        return ''.join([str(random.randint(0, 9)) for _ in range(5)])

    @staticmethod
    def generate_income(profile: str) -> Decimal:
        """Generate income based on profile."""
        profiles = {
            "approved": random.randint(80000, 250000),          # Higher income -> Approved
            "rejected": random.randint(15000, 45000),          # Lower income -> Rejected
            "review": random.randint(45000, 85000),            # Medium income -> Review
            "random": random.randint(30000, 250000),
        }
        return Decimal(str(profiles.get(profile, profiles["random"])))

    @staticmethod
    def generate_credit_score(profile: str) -> int:
        """Generate credit score based on profile."""
        profiles = {
            "approved": random.randint(700, 850),              # Excellent -> Approved
            "rejected": random.randint(300, 580),              # Poor -> Rejected
            "review": random.randint(580, 700),                # Fair -> Review
            "random": random.randint(350, 850),
        }
        return profiles.get(profile, profiles["random"])

    @staticmethod
    def generate_loan_amount(income: Decimal, profile: str) -> Decimal:
        """Generate loan amount relative to income."""
        monthly_income = float(income) / 12
        profiles = {
            "approved": Decimal(str(int(monthly_income * 3 * 12))),    # 3x annual -> Approved
            "rejected": Decimal(str(int(monthly_income * 10 * 12))),   # 10x annual -> Rejected
            "review": Decimal(str(int(monthly_income * 5 * 12))),      # 5x annual -> Review
            "random": Decimal(str(random.randint(5000, 500000))),
        }
        return profiles.get(profile, profiles["random"])

    @staticmethod
    def generate_employment_status(profile: str) -> str:
        """Generate employment status based on profile."""
        profiles = {
            "approved": random.choice(["employed", "self_employed"] * 9 + ["retired"]),
            "rejected": random.choice(["unemployed", "unemployed", "unemployed", "employed"]),
            "review": random.choice(["employed", "self_employed"]),
            "random": random.choice(["employed", "self_employed", "retired", "unemployed"]),
        }
        return profiles.get(profile, profiles["random"])

    @staticmethod
    def generate_liability_balance() -> Decimal:
        """Generate realistic liability balance."""
        return Decimal(str(random.randint(500, 50000)))

    @staticmethod
    def generate_monthly_payment() -> Decimal:
        """Generate realistic monthly payment."""
        return Decimal(str(random.randint(50, 2000)))

    @staticmethod
    def generate_interest_rate() -> Decimal:
        """Generate realistic interest rate."""
        rate = random.uniform(2.5, 18.5)
        return Decimal(str(round(rate, 2)))


def create_test_applicants(db: Session, count: int = 1000) -> Tuple[List[Applicant], dict]:
    """Create applicants distributed across outcome profiles."""
    applicants = []
    generator = TestDataGenerator()
    stats = {"approved": 0, "rejected": 0, "review": 0}

    profiles_per_outcome = count // 3  # ~333 per outcome
    remaining = count % 3

    logger.info(f"Creating {count} test applicants...")
    print(f"\n{'='*70}")
    print(f"GENERATING TEST APPLICANTS")
    print(f"{'='*70}")
    print(f"Target: {count} applicants")
    print(f"  • ~{profiles_per_outcome} for APPROVED outcomes")
    print(f"  • ~{profiles_per_outcome} for REJECTED outcomes")
    print(f"  • ~{profiles_per_outcome + remaining} for REVIEW outcomes")

    profile_names = ["approved"] * profiles_per_outcome + \
                    ["rejected"] * profiles_per_outcome + \
                    ["review"] * (profiles_per_outcome + remaining)
    random.shuffle(profile_names)

    for i, profile in enumerate(profile_names):
        first_name = random.choice(generator.FIRST_NAMES)
        last_name = random.choice(generator.LAST_NAMES)

        applicant = Applicant(
            first_name=first_name,
            last_name=last_name,
            email=generator.generate_email(first_name, last_name, i),
            phone=generator.generate_phone(),
            date_of_birth=datetime.now().date() - timedelta(days=random.randint(10000, 25000)),
            street_address=f"{random.randint(100, 9999)} Main Street",
            city=random.choice(generator.CITIES),
            state=random.choice(generator.STATES),
            zip_code=generator.generate_zip_code(),
            country="USA",
            annual_income=generator.generate_income(profile),
            employment_status=generator.generate_employment_status(profile),
            employer_name=random.choice(generator.EMPLOYERS) if random.random() > 0.15 else None,
            job_title=random.choice(generator.JOB_TITLES),
            created_by="system",
            updated_by="system",
        )
        applicants.append(applicant)
        db.add(applicant)
        stats[profile] += 1

        if (i + 1) % 100 == 0:
            print(f"  ✓ Created {i + 1}/{count} applicants")

    db.commit()
    print(f"\n✓ Successfully created {count} applicants")
    print(f"  • APPROVED profile: {stats['approved']}")
    print(f"  • REJECTED profile: {stats['rejected']}")
    print(f"  • REVIEW profile: {stats['review']}")
    return applicants, stats


def create_test_credit_histories(db: Session, applicants: List[Applicant], count: int = 1000) -> int:
    """Create credit history records aligned with applicant profiles."""
    generator = TestDataGenerator()

    logger.info(f"Creating {count} credit history records...")
    print(f"\n{'='*70}")
    print(f"GENERATING CREDIT HISTORIES")
    print(f"{'='*70}")
    print(f"Target: {count} records (1 per applicant)")

    applicant_profiles = {}
    for i, applicant in enumerate(applicants):
        if i < len(applicants) // 3:
            applicant_profiles[applicant.applicant_id] = "approved"
        elif i < (2 * len(applicants)) // 3:
            applicant_profiles[applicant.applicant_id] = "rejected"
        else:
            applicant_profiles[applicant.applicant_id] = "review"

    created = 0
    for applicant in applicants:
        profile = applicant_profiles.get(applicant.applicant_id, "random")

        credit_history = CreditHistory(
            applicant_id=applicant.applicant_id,
            credit_score=generator.generate_credit_score(profile),
            report_date=datetime.now().date() - timedelta(days=random.randint(1, 180)),
            credit_bureau=random.choice(["Equifax", "Experian", "TransUnion"]),
            inquiry_count=random.randint(0, 10),
            accounts_count=random.randint(2, 15),
            delinquency_status=random.choice([None, None, "None"]) if profile != "rejected" else random.choice(["30 days", "60 days"]),
            created_by="system",
            updated_by="system",
        )
        db.add(credit_history)
        created += 1

        if created % 100 == 0:
            db.commit()
            print(f"  ✓ Created {created}/{count} credit histories")

    db.commit()
    print(f"\n✓ Successfully created {created} credit history records")
    return created


def create_test_liabilities(db: Session, applicants: List[Applicant]) -> int:
    """Create liabilities for ~40% of applicants."""
    generator = TestDataGenerator()

    logger.info("Creating liability records...")
    print(f"\n{'='*70}")
    print(f"GENERATING LIABILITIES")
    print(f"{'='*70}")

    liability_percentage = 0.4
    applicants_with_liabilities = random.sample(applicants, max(1, int(len(applicants) * liability_percentage)))

    print(f"Target: {len(applicants_with_liabilities)} applicants with liabilities (~{liability_percentage*100}%)")

    created = 0
    for applicant in applicants_with_liabilities:
        num_liabilities = random.randint(1, 4)

        for _ in range(num_liabilities):
            liability = Liability(
                applicant_id=applicant.applicant_id,
                liability_type=random.choice(generator.LIABILITY_TYPES),
                creditor_name=random.choice(generator.EMPLOYERS),
                current_balance=generator.generate_liability_balance(),
                monthly_payment=generator.generate_monthly_payment(),
                interest_rate=generator.generate_interest_rate(),
                status=random.choice(["active", "active", "closed", "paid_off"]),
                opened_date=datetime.now().date() - timedelta(days=random.randint(100, 2000)),
                created_by="system",
                updated_by="system",
            )
            db.add(liability)
            created += 1

        if created % 100 == 0:
            db.commit()

    db.commit()
    print(f"\n✓ Successfully created {created} liability records")
    return created


def create_test_loan_applications(db: Session, applicants: List[Applicant]) -> int:
    """Create loan applications for all applicants."""
    generator = TestDataGenerator()

    logger.info(f"Creating loan applications for {len(applicants)} applicants...")
    print(f"\n{'='*70}")
    print(f"GENERATING LOAN APPLICATIONS")
    print(f"{'='*70}")
    print(f"Target: {len(applicants)} applications (1 per applicant)")

    created = 0
    for i, applicant in enumerate(applicants):
        loan_amount = generator.generate_loan_amount(applicant.annual_income, "random")

        loan_app = LoanApplication(
            applicant_id=applicant.applicant_id,
            application_date=datetime.now().date() - timedelta(days=random.randint(1, 90)),
            loan_amount=loan_amount,
            loan_term_months=random.choice([12, 24, 36, 60, 84, 120]),
            loan_type=random.choice(["personal", "home", "auto", "business", "education"]),
            requested_rate=generator.generate_interest_rate(),
            approved_amount=None,
            approved_rate=None,
            status="submitted",
            rejection_reason=None,
            approved_date=None,
            funding_date=None,
            created_by="system",
            updated_by="system",
        )
        db.add(loan_app)
        created += 1

        if created % 100 == 0:
            db.commit()
            print(f"  ✓ Created {created}/{len(applicants)} loan applications")

    db.commit()
    print(f"\n✓ Successfully created {created} loan applications")
    return created


def generate_test_data(applicant_count: int = 1000) -> dict:
    """Generate complete test dataset."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )

    print("\n" + "="*70)
    print("LOAN APPROVAL SYSTEM - TEST DATA GENERATOR")
    print("="*70)
    print(f"Generating {applicant_count} complete test records")
    print("Expected Outcomes: APPROVED, REJECTED, MANUAL REVIEW")
    print("="*70)

    try:
        logger.info("Initializing database connection...")
        db_manager = init_db()
        db: Session = db_manager.get_session()
        logger.info("✓ Database connection established")

        # Step 1: Create applicants
        applicants, applicant_stats = create_test_applicants(db, count=applicant_count)

        # Step 2: Create credit histories
        credit_history_count = create_test_credit_histories(db, applicants, count=applicant_count)

        # Step 3: Create liabilities
        liability_count = create_test_liabilities(db, applicants)

        # Step 4: Create loan applications
        loan_app_count = create_test_loan_applications(db, applicants)

        # Summary
        print("\n" + "="*70)
        print("TEST DATA GENERATION COMPLETE ✓")
        print("="*70)
        print("\nSummary Statistics:")
        print(f"  • Total Applicants: {len(applicants)}")
        print(f"    - APPROVED Profile: {applicant_stats['approved']}")
        print(f"    - REJECTED Profile: {applicant_stats['rejected']}")
        print(f"    - REVIEW Profile: {applicant_stats['review']}")
        print(f"\n  • Credit History Records: {credit_history_count}")
        print(f"  • Liability Records: {liability_count}")
        print(f"  • Loan Applications: {loan_app_count}")
        print("\n" + "="*70)
        print("Expected Outcomes When Running Loan Evaluations:")
        print("="*70)
        print("✓ APPROVED: Applicants with high income, good credit, low DTI")
        print("✗ REJECTED: Applicants with low income, poor credit, unemployed")
        print("⚠ REVIEW: Applicants with moderate income/credit needing manual review")
        print("="*70)

        db.close()

        return {
            "applicants": len(applicants),
            "credit_histories": credit_history_count,
            "liabilities": liability_count,
            "loan_applications": loan_app_count,
            "profiles": applicant_stats,
        }

    except Exception as e:
        logger.error(f"Error generating test data: {str(e)}", exc_info=True)
        print(f"\n✗ ERROR: {str(e)}")
        raise


if __name__ == "__main__":
    try:
        result = generate_test_data(applicant_count=1000)
        print("\n✓ All test data generated successfully!")
        sys.exit(0)
    except Exception as e:
        print(f"\n✗ Failed to generate test data: {str(e)}")
        sys.exit(1)
