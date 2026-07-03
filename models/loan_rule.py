from decimal import Decimal
from datetime import datetime
from sqlalchemy import Column, Integer, String, Numeric, Boolean, Enum, TIMESTAMP, Index, UniqueConstraint
from database.db import Base


class LoanAmountRule(Base):
    __tablename__ = "loan_amount_rules"

    rule_id: int = Column(Integer, primary_key=True, autoincrement=True)
    min_amount: Decimal = Column(Numeric(12, 2), nullable=False)
    max_amount: Decimal = Column(Numeric(12, 2), nullable=False)
    loan_type: str = Column(
        Enum("personal", "home", "auto", "business", "education"),
        nullable=False
    )
    min_credit_score_required: int = Column(Integer, nullable=True)
    max_dti_allowed: Decimal = Column(Numeric(5, 2), nullable=True)
    approval_recommendation: str = Column(
        Enum("approve", "review", "reject"),
        nullable=False
    )
    is_active: bool = Column(Boolean, default=True, nullable=False)
    created_at: datetime = Column(TIMESTAMP, default=datetime.utcnow, nullable=False)
    updated_at: datetime = Column(
        TIMESTAMP,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False
    )
    created_by: str = Column(String(100), nullable=True)
    updated_by: str = Column(String(100), nullable=True)

    __table_args__ = (
        UniqueConstraint("min_amount", "max_amount", "loan_type", name="unique_amount_loan_type"),
        Index("idx_loan_type", "loan_type"),
        Index("idx_is_active", "is_active"),
    )

    def __repr__(self) -> str:
        return f"<LoanAmountRule(rule_id={self.rule_id}, loan_type={self.loan_type})>"
