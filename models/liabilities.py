from decimal import Decimal
from datetime import datetime
from sqlalchemy import Column, Integer, String, Date, Numeric, Enum, TIMESTAMP, ForeignKey, Index
from sqlalchemy.orm import relationship
from database.db import Base


class Liability(Base):
    __tablename__ = "liabilities"

    liability_id: int = Column(Integer, primary_key=True, autoincrement=True)
    applicant_id: int = Column(
        Integer,
        ForeignKey("applicants.applicant_id", ondelete="CASCADE"),
        nullable=False
    )
    liability_type: str = Column(
        Enum("credit_card", "auto_loan", "mortgage", "personal_loan", "student_loan", "other"),
        nullable=False
    )
    creditor_name: str = Column(String(255), nullable=True)
    current_balance: Decimal = Column(Numeric(12, 2), nullable=True)
    monthly_payment: Decimal = Column(Numeric(10, 2), nullable=True)
    interest_rate: Decimal = Column(Numeric(5, 2), nullable=True)
    status: str = Column(
        Enum("active", "closed", "paid_off", "delinquent"),
        default="active",
        nullable=True
    )
    opened_date: datetime = Column(Date, nullable=True)
    created_at: datetime = Column(TIMESTAMP, default=datetime.utcnow, nullable=False)
    updated_at: datetime = Column(
        TIMESTAMP,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False
    )
    created_by: str = Column(String(100), nullable=True)
    updated_by: str = Column(String(100), nullable=True)

    applicant = relationship("Applicant", back_populates="liabilities")

    __table_args__ = (
        Index("idx_applicant_id", "applicant_id"),
        Index("idx_liability_type", "liability_type"),
        Index("idx_status", "status"),
    )

    def __repr__(self) -> str:
        return f"<Liability(liability_id={self.liability_id}, liability_type={self.liability_type})>"
