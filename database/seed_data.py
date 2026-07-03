import logging
from datetime import datetime, timedelta
from typing import List
from decimal import Decimal
import random
import string

from sqlalchemy.orm import Session

from database.db import init_db, get_db
from models.applicant import Applicant
from models.credit_history import CreditHistory
from models.liabilities import Liability
from models.loan_application import LoanApplication

logger = logging.getLogger(__name__)


class DataGenerator:
    """Generate realistic test data."""

    FIRST_NAMES = [
        "James", "Mary", "Robert", "Patricia", "Michael", "Jennifer", "William", "Linda",
        "David", "Barbara", "Richard", "Susan", "Joseph", "Jessica", "Thomas", "Sarah",
        "Charles", "Karen", "Christopher", "Nancy", "Daniel", "Elizabeth", "Matthew", "Lisa",
    ]

    LAST_NAMES = [
        "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
        "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson",
        "Thomas", "Taylor", "Moore", "Jackson", "Martin", "Lee", "Perez", "Thompson",
    ]

    EMPLOYERS = [
        "Google", "Microsoft", "Apple", "Amazon", "Meta", "Tesla", "Netflix", "Adobe",
        "Salesforce", "Oracle", "IBM", "Intel", "Cisco", "VMware", "Stripe", "Databricks",
        "Square", "Slack", "Zoom", "Uber", "Lyft", "DoorDash", "SpaceX", "Airbnb",
    ]

    CITIES = [
        "New York", "Los Angeles", "Chicago", "Houston", "Phoenix", "Philadelphia",
        "San Antonio", "San Diego", "Dallas", "San Jose", "Austin", "Jacksonville",
        "Denver", "Boston", "Seattle", "Miami", "Atlanta", "Portland", "Vegas",
    ]

    STATES = [
        "NY", "CA", "IL", "TX", "AZ", "PA", "TX", "CA", "TX", "CA", "TX", "FL",
        "CO", "MA", "WA", "FL", "GA", "OR", "NV",
    ]

    LIABILITY_TYPES = [
        "credit_card", "auto_loan", "mortgage", "personal_loan", "student_loan",
    ]

    JOB_TITLES = [
        "Software Engineer", "Data Scientist", "Product Manager", "Business Analyst",
        "DevOps Engineer", "Frontend Developer", "Backend Developer", "Full Stack Developer",
        "QA Engineer", "Solutions Architect", "Technical Lead", "Engineering Manager",
        "Consultant", "Accountant", "Financial Analyst", "Marketing Manager",
    ]

    @staticmethod
    def generate_applicant_id() -> int:
        """Generate unique applicant ID."""
        return random.randint(10000, 99999)

    @staticmethod
    def generate_email(first_name: str, last_name: str) -> str:
        """Generate realistic email."""
        domains = ["gmail.com", "yahoo.com", "outlook.com", "company.com"]
        return f"{first_name.lower()}.{last_name.lower()}@{random.choice(domains)}"

    @staticmethod
    def generate_phone() -> str:
        """Generate realistic phone number."""
        return f"({random.randint(200, 999)})-{random.randint(200, 999)}-{random.randint(1000, 9999)}"

    @staticmethod
    def generate_zip_code() -> str:
        """Generate realistic zip code."""
        return ''.join(random.choices(string.digits, k=5))

    @staticmethod
    def generate_annual_income() -> Decimal:
        """Generate realistic annual income."""
        income = random.randint(30000, 250000)
        return Decimal(str(income))

    @staticmethod
    def generate_credit_score() -> int:
        """Generate realistic credit score."""
        return random.randint(350, 850)

    @staticmethod
    def generate_loan_amount() -> Decimal:
        """Generate realistic loan amount."""
        amount = random.randint(5000, 500000)
        return Decimal(str(amount))

    @staticmethod
    def generate_liability_balance() -> Decimal:
        """Generate realistic liability balance."""
        balance = random.randint(500, 50000)
        return Decimal(str(balance))

    @staticmethod
    def generate_monthly_payment() -> Decimal:
        """Generate realistic monthly payment."""
        payment = random.randint(50, 2000)
        return Decimal(str(payment))

    @staticmethod
    def generate_interest_rate() -> Decimal:
        """Generate realistic interest rate."""
        rate = random.uniform(2.5, 18.5)
        return Decimal(str(round(rate, 2)))


def create_applicants(db: Session, count: int = 50) -> List[Applicant]:
    """
    Create and insert applicants.

    Args:
        db: Database session
        count: Number of applicants to create

    Returns:
        List of created applicants
    """
    applicants = []
    generator = DataGenerator()

    logger.info(f"Creating {count} applicants...")

    for i in range(count):
        first_name = random.choice(generator.FIRST_NAMES)
        last_name = random.choice(generator.LAST_NAMES)

        applicant = Applicant(
            first_name=first_name,
            last_name=last_name,
            email=generator.generate_email(first_name, last_name),
            phone=generator.generate_phone(),
            date_of_birth=datetime.now().date() - timedelta(days=random.randint(10000, 30000)),
            street_address=f"{random.randint(100, 9999)} Main Street",
            city=random.choice(generator.CITIES),
            state=random.choice(generator.STATES),
            zip_code=generator.generate_zip_code(),
            country="USA",
            annual_income=generator.generate_annual_income(),
            employment_status=random.choice(["employed", "self_employed", "retired"]),
            employer_name=random.choice(generator.EMPLOYERS) if random.random() > 0.2 else None,
            job_title=random.choice(generator.JOB_TITLES),
            created_by="system",
            updated_by="system",
        )
        applicants.append(applicant)
        db.add(applicant)

        if (i + 1) % 10 == 0:
            logger.info(f"  Created {i + 1}/{count} applicants")

    db.commit()
    logger.info(f"Successfully created {count} applicants")
    return applicants


def create_credit_histories(db: Session, applicants: List[Applicant], count: int = 100) -> List[CreditHistory]:
    """
    Create and insert credit history records.

    Args:
        db: Database session
        applicants: List of applicants
        count: Number of credit history records to create

    Returns:
        List of created credit history records
    """
    credit_histories = []
    generator = DataGenerator()

    logger.info(f"Creating {count} credit history records...")

    for i in range(count):
        applicant = random.choice(applicants)

        credit_history = CreditHistory(
            applicant_id=applicant.applicant_id,
            credit_score=generator.generate_credit_score(),
            report_date=datetime.now().date() - timedelta(days=random.randint(1, 180)),
            credit_bureau=random.choice(["Equifax", "Experian", "TransUnion"]),
            inquiry_count=random.randint(0, 10),
            accounts_count=random.randint(2, 15),
            delinquency_status=random.choice([None, "None", "30 days", "60 days"]),
            created_by="system",
            updated_by="system",
        )
        credit_histories.append(credit_history)
        db.add(credit_history)

        if (i + 1) % 20 == 0:
            logger.info(f"  Created {i + 1}/{count} credit history records")

    db.commit()
    logger.info(f"Successfully created {count} credit history records")
    return credit_histories


def create_liabilities(db: Session, applicants: List[Applicant], count: int = 100) -> List[Liability]:
    """
    Create and insert liabilities.

    Args:
        db: Database session
        applicants: List of applicants
        count: Number of liabilities to create

    Returns:
        List of created liabilities
    """
    liabilities = []
    generator = DataGenerator()

    logger.info(f"Creating {count} liabilities...")

    for i in range(count):
        applicant = random.choice(applicants)

        liability = Liability(
            applicant_id=applicant.applicant_id,
            liability_type=random.choice(generator.LIABILITY_TYPES),
            creditor_name=random.choice(generator.EMPLOYERS),
            current_balance=generator.generate_liability_balance(),
            monthly_payment=generator.generate_monthly_payment(),
            interest_rate=generator.generate_interest_rate(),
            status=random.choice(["active", "closed", "paid_off"]),
            opened_date=datetime.now().date() - timedelta(days=random.randint(100, 2000)),
            created_by="system",
            updated_by="system",
        )
        liabilities.append(liability)
        db.add(liability)

        if (i + 1) % 20 == 0:
            logger.info(f"  Created {i + 1}/{count} liabilities")

    db.commit()
    logger.info(f"Successfully created {count} liabilities")
    return liabilities


def create_loan_applications(db: Session, applicants: List[Applicant], count: int = 50) -> List[LoanApplication]:
    """
    Create and insert loan applications.

    Args:
        db: Database session
        applicants: List of applicants
        count: Number of loan applications to create

    Returns:
        List of created loan applications
    """
    loan_applications = []
    generator = DataGenerator()

    logger.info(f"Creating {count} loan applications...")

    for i, applicant in enumerate(applicants[:count]):
        loan_amount = generator.generate_loan_amount()
        approved = random.random() > 0.3

        loan_app = LoanApplication(
            applicant_id=applicant.applicant_id,
            application_date=datetime.now().date() - timedelta(days=random.randint(1, 30)),
            loan_amount=loan_amount,
            loan_term_months=random.choice([12, 24, 36, 60, 84, 120]),
            loan_type=random.choice(["personal", "home", "auto", "business", "education"]),
            requested_rate=generator.generate_interest_rate(),
            approved_amount=loan_amount if approved else None,
            approved_rate=generator.generate_interest_rate() if approved else None,
            status=random.choice(["submitted", "under_review", "approved", "rejected", "closed"]),
            rejection_reason="High DTI ratio" if random.random() > 0.8 else None,
            approved_date=datetime.now().date() if approved else None,
            funding_date=datetime.now().date() + timedelta(days=5) if approved else None,
            created_by="system",
            updated_by="system",
        )
        loan_applications.append(loan_app)
        db.add(loan_app)

        if (i + 1) % 10 == 0:
            logger.info(f"  Created {i + 1}/{count} loan applications")

    db.commit()
    logger.info(f"Successfully created {count} loan applications")
    return loan_applications


def seed_database() -> None:
    """Seed database with test data."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )

    try:
        logger.info("Initializing database...")
        init_db()

        db_manager = init_db()
        db: Session = db_manager.get_session()

        logger.info("Starting database seeding...")

        applicants = create_applicants(db, count=50)

        credit_histories = create_credit_histories(db, applicants, count=100)

        liabilities = create_liabilities(db, applicants, count=100)

        loan_applications = create_loan_applications(db, applicants, count=50)

        logger.info("=" * 60)
        logger.info("Database seeding completed successfully!")
        logger.info("=" * 60)
        logger.info(f"Created {len(applicants)} applicants")
        logger.info(f"Created {len(credit_histories)} credit history records")
        logger.info(f"Created {len(liabilities)} liabilities")
        logger.info(f"Created {len(loan_applications)} loan applications")
        logger.info("=" * 60)

        db.close()

    except Exception as e:
        logger.error(f"Error seeding database: {str(e)}", exc_info=True)
        raise


if __name__ == "__main__":
    seed_database()
