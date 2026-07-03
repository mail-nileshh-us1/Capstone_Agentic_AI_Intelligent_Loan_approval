from datetime import datetime
from decimal import Decimal
from sqlalchemy import Column, Integer, String, Date, Numeric, Enum, TIMESTAMP, Index
from sqlalchemy.orm import relationship
from database.db import Base


class Applicant(Base):
    __tablename__ = "applicants"

    applicant_id: int = Column(Integer, primary_key=True, autoincrement=True)
    first_name: str = Column(String(100), nullable=False)
    last_name: str = Column(String(100), nullable=False)
    email: str = Column(String(255), unique=True, nullable=False)
    phone: str = Column(String(20), nullable=True)
    date_of_birth: datetime = Column(Date, nullable=False)
    street_address: str = Column(String(255), nullable=True)
    city: str = Column(String(100), nullable=True)
    state: str = Column(String(50), nullable=True)
    zip_code: str = Column(String(20), nullable=True)
    country: str = Column(String(100), nullable=True)
    annual_income: Decimal = Column(Numeric(12, 2), nullable=True)
    employment_status: str = Column(
        Enum("employed", "self_employed", "unemployed", "retired"),
        nullable=False
    )
    employer_name: str = Column(String(255), nullable=True)
    job_title: str = Column(String(100), nullable=True)
    created_at: datetime = Column(TIMESTAMP, default=datetime.utcnow, nullable=False)
    updated_at: datetime = Column(
        TIMESTAMP,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False
    )
    created_by: str = Column(String(100), nullable=True)
    updated_by: str = Column(String(100), nullable=True)

    credit_histories = relationship(
        "CreditHistory",
        back_populates="applicant",
        cascade="all, delete-orphan"
    )
    liabilities = relationship(
        "Liability",
        back_populates="applicant",
        cascade="all, delete-orphan"
    )
    loan_applications = relationship(
        "LoanApplication",
        back_populates="applicant",
        cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("idx_email", "email"),
        Index("idx_applicant_name", "last_name", "first_name"),
        Index("idx_created_at", "created_at"),
    )

    def __repr__(self) -> str:
        return f"<Applicant(applicant_id={self.applicant_id}, email={self.email})>"
