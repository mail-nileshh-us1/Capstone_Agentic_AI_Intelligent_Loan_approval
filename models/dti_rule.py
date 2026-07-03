from decimal import Decimal
from datetime import datetime
from sqlalchemy import Column, Integer, String, Numeric, Boolean, Enum, TIMESTAMP, Index, UniqueConstraint
from database.db import Base


class DTIRule(Base):
    __tablename__ = "dti_rules"

    rule_id: int = Column(Integer, primary_key=True, autoincrement=True)
    min_dti: Decimal = Column(Numeric(5, 2), nullable=False)
    max_dti: Decimal = Column(Numeric(5, 2), nullable=False)
    risk_level: str = Column(
        Enum("low", "medium", "high"),
        nullable=False
    )
    approval_recommendation: str = Column(
        Enum("approve", "review", "reject"),
        nullable=False
    )
    loan_amount_limit: Decimal = Column(Numeric(12, 2), nullable=True)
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
        UniqueConstraint("min_dti", "max_dti", name="unique_dti_range"),
        Index("idx_risk_level", "risk_level"),
        Index("idx_is_active", "is_active"),
    )

    def __repr__(self) -> str:
        return f"<DTIRule(rule_id={self.rule_id}, min_dti={self.min_dti}, max_dti={self.max_dti})>"
