from decimal import Decimal
from datetime import datetime
from sqlalchemy import Column, Integer, String, Numeric, Boolean, Enum, TIMESTAMP, Index, UniqueConstraint
from database.db import Base


class CreditScoreRule(Base):
    __tablename__ = "credit_score_rules"

    rule_id: int = Column(Integer, primary_key=True, autoincrement=True)
    min_score: int = Column(Integer, nullable=False)
    max_score: int = Column(Integer, nullable=False)
    risk_level: str = Column(
        Enum("low", "medium", "high"),
        nullable=False
    )
    approval_recommendation: str = Column(
        Enum("approve", "review", "reject"),
        nullable=False
    )
    interest_rate_adjustment: Decimal = Column(Numeric(5, 2), nullable=True)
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
        UniqueConstraint("min_score", "max_score", name="unique_credit_range"),
        Index("idx_risk_level", "risk_level"),
        Index("idx_is_active", "is_active"),
    )

    def __repr__(self) -> str:
        return f"<CreditScoreRule(rule_id={self.rule_id}, min_score={self.min_score}, max_score={self.max_score})>"
