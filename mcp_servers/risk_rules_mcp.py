import json
from typing import Optional, List
from datetime import datetime, date
from decimal import Decimal
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
import logging
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastmcp import FastMCP

from models.credit_score_rule import CreditScoreRule
from models.dti_rule import DTIRule
from models.loan_rule import LoanAmountRule
from models.anomaly_rule import AnomalyRule

logger = logging.getLogger(__name__)

mcp = FastMCP("RiskRulesDB Server")


class RiskRulesDBManager:
    """Manages RiskRulesDB connection."""

    def __init__(self) -> None:
        import os
        self.host: str = os.getenv("MYSQL_HOST", "localhost")
        self.port: int = int(os.getenv("MYSQL_PORT", "3306"))
        self.username: str = os.getenv("MYSQL_USERNAME", "root")
        self.password: str = os.getenv("MYSQL_PASSWORD", "")
        self.database: str = "RiskRulesDB"
        self.engine = None
        self.SessionLocal = None
        self._init_db()

    def get_connection_url(self) -> str:
        """Generate MySQL connection URL for RiskRulesDB."""
        if self.password:
            return f"mysql+pymysql://{self.username}:{self.password}@{self.host}:{self.port}/{self.database}"
        return f"mysql+pymysql://{self.username}@{self.host}:{self.port}/{self.database}"

    def _init_db(self) -> None:
        """Initialize RiskRulesDB connection."""
        try:
            db_url = self.get_connection_url()
            self.engine = create_engine(
                db_url,
                pool_size=20,
                max_overflow=40,
                pool_pre_ping=True,
                pool_recycle=3600,
                echo=False,
                connect_args={
                    "charset": "utf8mb4",
                    "connect_timeout": 30,
                },
            )
            self.SessionLocal = sessionmaker(
                autocommit=False,
                autoflush=False,
                bind=self.engine
            )
            logger.info(f"RiskRulesDB connection initialized: {self.host}:{self.port}/{self.database}")
        except Exception as e:
            logger.error(f"Failed to initialize RiskRulesDB: {str(e)}")
            raise

    def get_session(self) -> Session:
        """Get a database session."""
        if not self.SessionLocal:
            raise RuntimeError("RiskRulesDB not initialized")
        return self.SessionLocal()


_risk_db_manager: Optional[RiskRulesDBManager] = None


def get_risk_db_manager() -> RiskRulesDBManager:
    """Get or create the global RiskRulesDB manager."""
    global _risk_db_manager
    if _risk_db_manager is None:
        _risk_db_manager = RiskRulesDBManager()
    return _risk_db_manager


def json_serializer(obj):
    """JSON serializer for objects not serializable by default json code."""
    if isinstance(obj, Decimal):
        return float(obj)
    elif isinstance(obj, datetime):
        return obj.isoformat()
    elif isinstance(obj, date):
        return obj.isoformat()
    elif isinstance(obj, bool):
        return obj
    raise TypeError(f"Type {type(obj)} not serializable")


@mcp.tool()
def get_credit_rule(rule_id: int) -> str:
    """
    Retrieve credit score rule by ID.

    Args:
        rule_id: The ID of the credit score rule

    Returns:
        JSON string containing credit score rule details
    """
    db_manager = get_risk_db_manager()
    db: Session = db_manager.get_session()

    try:
        rule = db.query(CreditScoreRule).filter(
            CreditScoreRule.rule_id == rule_id
        ).first()

        if not rule:
            return json.dumps(
                {"error": f"Credit score rule with ID {rule_id} not found"},
                default=json_serializer
            )

        rule_data = {
            "rule_id": rule.rule_id,
            "min_score": rule.min_score,
            "max_score": rule.max_score,
            "risk_level": rule.risk_level,
            "approval_recommendation": rule.approval_recommendation,
            "interest_rate_adjustment": rule.interest_rate_adjustment,
            "is_active": rule.is_active,
            "created_at": rule.created_at,
            "updated_at": rule.updated_at,
            "created_by": rule.created_by,
            "updated_by": rule.updated_by,
        }

        logger.info(f"Retrieved credit score rule: {rule_id}")
        return json.dumps(rule_data, default=json_serializer)

    except Exception as e:
        logger.error(f"Error retrieving credit score rule {rule_id}: {str(e)}")
        return json.dumps(
            {"error": f"Database error: {str(e)}"},
            default=json_serializer
        )
    finally:
        db.close()


@mcp.tool()
def get_dti_rule(rule_id: int) -> str:
    """
    Retrieve DTI rule by ID.

    Args:
        rule_id: The ID of the DTI rule

    Returns:
        JSON string containing DTI rule details
    """
    db_manager = get_risk_db_manager()
    db: Session = db_manager.get_session()

    try:
        rule = db.query(DTIRule).filter(
            DTIRule.rule_id == rule_id
        ).first()

        if not rule:
            return json.dumps(
                {"error": f"DTI rule with ID {rule_id} not found"},
                default=json_serializer
            )

        rule_data = {
            "rule_id": rule.rule_id,
            "min_dti": rule.min_dti,
            "max_dti": rule.max_dti,
            "risk_level": rule.risk_level,
            "approval_recommendation": rule.approval_recommendation,
            "loan_amount_limit": rule.loan_amount_limit,
            "is_active": rule.is_active,
            "created_at": rule.created_at,
            "updated_at": rule.updated_at,
            "created_by": rule.created_by,
            "updated_by": rule.updated_by,
        }

        logger.info(f"Retrieved DTI rule: {rule_id}")
        return json.dumps(rule_data, default=json_serializer)

    except Exception as e:
        logger.error(f"Error retrieving DTI rule {rule_id}: {str(e)}")
        return json.dumps(
            {"error": f"Database error: {str(e)}"},
            default=json_serializer
        )
    finally:
        db.close()


@mcp.tool()
def get_loan_amount_rule(rule_id: int) -> str:
    """
    Retrieve loan amount rule by ID.

    Args:
        rule_id: The ID of the loan amount rule

    Returns:
        JSON string containing loan amount rule details
    """
    db_manager = get_risk_db_manager()
    db: Session = db_manager.get_session()

    try:
        rule = db.query(LoanAmountRule).filter(
            LoanAmountRule.rule_id == rule_id
        ).first()

        if not rule:
            return json.dumps(
                {"error": f"Loan amount rule with ID {rule_id} not found"},
                default=json_serializer
            )

        rule_data = {
            "rule_id": rule.rule_id,
            "min_amount": rule.min_amount,
            "max_amount": rule.max_amount,
            "loan_type": rule.loan_type,
            "min_credit_score_required": rule.min_credit_score_required,
            "max_dti_allowed": rule.max_dti_allowed,
            "approval_recommendation": rule.approval_recommendation,
            "is_active": rule.is_active,
            "created_at": rule.created_at,
            "updated_at": rule.updated_at,
            "created_by": rule.created_by,
            "updated_by": rule.updated_by,
        }

        logger.info(f"Retrieved loan amount rule: {rule_id}")
        return json.dumps(rule_data, default=json_serializer)

    except Exception as e:
        logger.error(f"Error retrieving loan amount rule {rule_id}: {str(e)}")
        return json.dumps(
            {"error": f"Database error: {str(e)}"},
            default=json_serializer
        )
    finally:
        db.close()


@mcp.tool()
def get_anomaly_rule(rule_id: int) -> str:
    """
    Retrieve anomaly rule by ID.

    Args:
        rule_id: The ID of the anomaly rule

    Returns:
        JSON string containing anomaly rule details
    """
    db_manager = get_risk_db_manager()
    db: Session = db_manager.get_session()

    try:
        rule = db.query(AnomalyRule).filter(
            AnomalyRule.rule_id == rule_id
        ).first()

        if not rule:
            return json.dumps(
                {"error": f"Anomaly rule with ID {rule_id} not found"},
                default=json_serializer
            )

        rule_data = {
            "rule_id": rule.rule_id,
            "rule_name": rule.rule_name,
            "rule_type": rule.rule_type,
            "description": rule.description,
            "threshold_value": rule.threshold_value,
            "risk_level": rule.risk_level,
            "is_active": rule.is_active,
            "created_at": rule.created_at,
            "updated_at": rule.updated_at,
            "created_by": rule.created_by,
            "updated_by": rule.updated_by,
        }

        logger.info(f"Retrieved anomaly rule: {rule_id}")
        return json.dumps(rule_data, default=json_serializer)

    except Exception as e:
        logger.error(f"Error retrieving anomaly rule {rule_id}: {str(e)}")
        return json.dumps(
            {"error": f"Database error: {str(e)}"},
            default=json_serializer
        )
    finally:
        db.close()


def start_server() -> None:
    """Start the RiskRulesDB MCP server."""
    logger.info("Starting RiskRulesDB MCP Server")
    mcp.run()


if __name__ == "__main__":
    start_server()
