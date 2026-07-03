from decimal import Decimal
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, Numeric, Boolean, Enum, TIMESTAMP, Index
from database.db import Base


class AnomalyRule(Base):
    __tablename__ = "anomaly_rules"

    rule_id: int = Column(Integer, primary_key=True, autoincrement=True)
    rule_name: str = Column(String(255), unique=True, nullable=False)
    rule_type: str = Column(
        Enum("pattern", "threshold", "behavioral"),
        nullable=False
    )
    description: str = Column(Text, nullable=True)
    threshold_value: Decimal = Column(Numeric(12, 2), nullable=True)
    risk_level: str = Column(
        Enum("low", "medium", "high", "critical"),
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
        Index("idx_rule_type", "rule_type"),
        Index("idx_risk_level", "risk_level"),
        Index("idx_is_active", "is_active"),
    )

    def __repr__(self) -> str:
        return f"<AnomalyRule(rule_id={self.rule_id}, rule_name={self.rule_name})>"
