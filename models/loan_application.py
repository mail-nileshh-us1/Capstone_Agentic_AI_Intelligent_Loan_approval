from decimal import Decimal
from datetime import datetime
from sqlalchemy import Column, Integer, Date, String, Numeric, Enum, TIMESTAMP, ForeignKey, Index
from sqlalchemy.orm import relationship
from database.db import Base


class LoanApplication(Base):
    __tablename__ = "loan_applications"

    loan_application_id: int = Column(Integer, primary_key=True, autoincrement=True)
    applicant_id: int = Column(
        Integer,
        ForeignKey("applicants.applicant_id", ondelete="CASCADE"),
        nullable=False
    )
    application_date: datetime = Column(Date, nullable=False)
    loan_amount: Decimal = Column(Numeric(12, 2), nullable=False)
    loan_term_months: int = Column(Integer, nullable=False)
    loan_type: str = Column(
        Enum("personal", "home", "auto", "business", "education"),
        nullable=False
    )
    requested_rate: Decimal = Column(Numeric(5, 2), nullable=True)
    approved_amount: Decimal = Column(Numeric(12, 2), nullable=True)
    approved_rate: Decimal = Column(Numeric(5, 2), nullable=True)
    status: str = Column(
        Enum("submitted", "under_review", "approved", "rejected", "closed"),
        default="submitted",
        nullable=True
    )
    rejection_reason: str = Column(String(500), nullable=True)
    approved_date: datetime = Column(Date, nullable=True)
    funding_date: datetime = Column(Date, nullable=True)
    created_at: datetime = Column(TIMESTAMP, default=datetime.utcnow, nullable=False)
    updated_at: datetime = Column(
        TIMESTAMP,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False
    )
    created_by: str = Column(String(100), nullable=True)
    updated_by: str = Column(String(100), nullable=True)

    applicant = relationship("Applicant", back_populates="loan_applications")

    __table_args__ = (
        Index("idx_applicant_id", "applicant_id"),
        Index("idx_application_date", "application_date"),
        Index("idx_loan_type", "loan_type"),
        Index("idx_status", "status"),
        Index("idx_approved_date", "approved_date"),
    )

    def __repr__(self) -> str:
        return f"<LoanApplication(loan_application_id={self.loan_application_id}, status={self.status})>"
