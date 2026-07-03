from decimal import Decimal
from datetime import datetime
from sqlalchemy import Column, Integer, Date, String, Enum, TIMESTAMP, ForeignKey, Index
from sqlalchemy.orm import relationship
from database.db import Base


class CreditHistory(Base):
    __tablename__ = "credit_history"

    credit_history_id: int = Column(Integer, primary_key=True, autoincrement=True)
    applicant_id: int = Column(
        Integer,
        ForeignKey("applicants.applicant_id", ondelete="CASCADE"),
        nullable=False
    )
    credit_score: int = Column(Integer, nullable=True)
    report_date: datetime = Column(Date, nullable=False)
    credit_bureau: str = Column(String(100), nullable=True)
    inquiry_count: int = Column(Integer, default=0, nullable=True)
    accounts_count: int = Column(Integer, default=0, nullable=True)
    delinquency_status: str = Column(String(50), nullable=True)
    created_at: datetime = Column(TIMESTAMP, default=datetime.utcnow, nullable=False)
    updated_at: datetime = Column(
        TIMESTAMP,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False
    )
    created_by: str = Column(String(100), nullable=True)
    updated_by: str = Column(String(100), nullable=True)

    applicant = relationship("Applicant", back_populates="credit_histories")

    __table_args__ = (
        Index("idx_applicant_id", "applicant_id"),
        Index("idx_report_date", "report_date"),
        Index("idx_credit_score", "credit_score"),
    )

    def __repr__(self) -> str:
        return f"<CreditHistory(credit_history_id={self.credit_history_id}, credit_score={self.credit_score})>"
