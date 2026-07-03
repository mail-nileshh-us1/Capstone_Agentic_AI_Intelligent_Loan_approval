import json
from typing import Optional, List
from datetime import datetime, date
from decimal import Decimal
from sqlalchemy.orm import Session
from fastmcp import FastMCP
from fastmcp.tools import Tool
import logging
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db import get_db, init_db
from models.applicant import Applicant
from models.credit_history import CreditHistory
from models.liabilities import Liability
from models.loan_application import LoanApplication

logger = logging.getLogger(__name__)

mcp = FastMCP("ApplicantDB Server")


def json_serializer(obj):
    """JSON serializer for objects not serializable by default json code."""
    if isinstance(obj, Decimal):
        return float(obj)
    elif isinstance(obj, datetime):
        return obj.isoformat()
    elif isinstance(obj, date):
        return obj.isoformat()
    raise TypeError(f"Type {type(obj)} not serializable")


@mcp.tool()
def get_applicant(applicant_id: int) -> str:
    """
    Retrieve applicant information by ID.

    Args:
        applicant_id: The ID of the applicant to retrieve

    Returns:
        JSON string containing applicant details
    """
    db_manager = init_db()
    db: Session = db_manager.get_session()

    try:
        applicant = db.query(Applicant).filter(
            Applicant.applicant_id == applicant_id
        ).first()

        if not applicant:
            return json.dumps(
                {"error": f"Applicant with ID {applicant_id} not found"},
                default=json_serializer
            )

        applicant_data = {
            "applicant_id": applicant.applicant_id,
            "first_name": applicant.first_name,
            "last_name": applicant.last_name,
            "email": applicant.email,
            "phone": applicant.phone,
            "date_of_birth": applicant.date_of_birth,
            "street_address": applicant.street_address,
            "city": applicant.city,
            "state": applicant.state,
            "zip_code": applicant.zip_code,
            "country": applicant.country,
            "annual_income": applicant.annual_income,
            "employment_status": applicant.employment_status,
            "employer_name": applicant.employer_name,
            "job_title": applicant.job_title,
            "created_at": applicant.created_at,
            "updated_at": applicant.updated_at,
            "created_by": applicant.created_by,
            "updated_by": applicant.updated_by,
        }

        logger.info(f"Retrieved applicant: {applicant_id}")
        return json.dumps(applicant_data, default=json_serializer)

    except Exception as e:
        logger.error(f"Error retrieving applicant {applicant_id}: {str(e)}")
        return json.dumps(
            {"error": f"Database error: {str(e)}"},
            default=json_serializer
        )
    finally:
        db.close()


@mcp.tool()
def get_credit_history(applicant_id: int) -> str:
    """
    Retrieve credit history for an applicant.

    Args:
        applicant_id: The ID of the applicant

    Returns:
        JSON string containing credit history records
    """
    db_manager = init_db()
    db: Session = db_manager.get_session()

    try:
        credit_histories = db.query(CreditHistory).filter(
            CreditHistory.applicant_id == applicant_id
        ).order_by(CreditHistory.report_date.desc()).all()

        if not credit_histories:
            return json.dumps(
                {"applicant_id": applicant_id, "credit_histories": []},
                default=json_serializer
            )

        credit_history_list = [
            {
                "credit_history_id": ch.credit_history_id,
                "applicant_id": ch.applicant_id,
                "credit_score": ch.credit_score,
                "report_date": ch.report_date,
                "credit_bureau": ch.credit_bureau,
                "inquiry_count": ch.inquiry_count,
                "accounts_count": ch.accounts_count,
                "delinquency_status": ch.delinquency_status,
                "created_at": ch.created_at,
                "updated_at": ch.updated_at,
            }
            for ch in credit_histories
        ]

        result = {
            "applicant_id": applicant_id,
            "credit_histories": credit_history_list,
            "total_records": len(credit_history_list)
        }

        logger.info(f"Retrieved {len(credit_history_list)} credit history records for applicant {applicant_id}")
        return json.dumps(result, default=json_serializer)

    except Exception as e:
        logger.error(f"Error retrieving credit history for applicant {applicant_id}: {str(e)}")
        return json.dumps(
            {"error": f"Database error: {str(e)}"},
            default=json_serializer
        )
    finally:
        db.close()


@mcp.tool()
def get_liabilities(applicant_id: int) -> str:
    """
    Retrieve liabilities for an applicant.

    Args:
        applicant_id: The ID of the applicant

    Returns:
        JSON string containing liability records
    """
    db_manager = init_db()
    db: Session = db_manager.get_session()

    try:
        liabilities = db.query(Liability).filter(
            Liability.applicant_id == applicant_id
        ).all()

        if not liabilities:
            return json.dumps(
                {"applicant_id": applicant_id, "liabilities": []},
                default=json_serializer
            )

        liabilities_list = [
            {
                "liability_id": li.liability_id,
                "applicant_id": li.applicant_id,
                "liability_type": li.liability_type,
                "creditor_name": li.creditor_name,
                "current_balance": li.current_balance,
                "monthly_payment": li.monthly_payment,
                "interest_rate": li.interest_rate,
                "status": li.status,
                "opened_date": li.opened_date,
                "created_at": li.created_at,
                "updated_at": li.updated_at,
            }
            for li in liabilities
        ]

        total_balance = sum(
            li.current_balance for li in liabilities if li.current_balance
        )
        total_monthly_payment = sum(
            li.monthly_payment for li in liabilities if li.monthly_payment
        )

        result = {
            "applicant_id": applicant_id,
            "liabilities": liabilities_list,
            "total_records": len(liabilities_list),
            "total_balance": total_balance,
            "total_monthly_payment": total_monthly_payment,
        }

        logger.info(f"Retrieved {len(liabilities_list)} liability records for applicant {applicant_id}")
        return json.dumps(result, default=json_serializer)

    except Exception as e:
        logger.error(f"Error retrieving liabilities for applicant {applicant_id}: {str(e)}")
        return json.dumps(
            {"error": f"Database error: {str(e)}"},
            default=json_serializer
        )
    finally:
        db.close()


@mcp.tool()
def get_loan_application(loan_application_id: int) -> str:
    """
    Retrieve loan application details by ID.

    Args:
        loan_application_id: The ID of the loan application

    Returns:
        JSON string containing loan application details
    """
    db_manager = init_db()
    db: Session = db_manager.get_session()

    try:
        loan_app = db.query(LoanApplication).filter(
            LoanApplication.loan_application_id == loan_application_id
        ).first()

        if not loan_app:
            return json.dumps(
                {"error": f"Loan application with ID {loan_application_id} not found"},
                default=json_serializer
            )

        loan_data = {
            "loan_application_id": loan_app.loan_application_id,
            "applicant_id": loan_app.applicant_id,
            "application_date": loan_app.application_date,
            "loan_amount": loan_app.loan_amount,
            "loan_term_months": loan_app.loan_term_months,
            "loan_type": loan_app.loan_type,
            "requested_rate": loan_app.requested_rate,
            "approved_amount": loan_app.approved_amount,
            "approved_rate": loan_app.approved_rate,
            "status": loan_app.status,
            "rejection_reason": loan_app.rejection_reason,
            "approved_date": loan_app.approved_date,
            "funding_date": loan_app.funding_date,
            "created_at": loan_app.created_at,
            "updated_at": loan_app.updated_at,
            "created_by": loan_app.created_by,
            "updated_by": loan_app.updated_by,
        }

        logger.info(f"Retrieved loan application: {loan_application_id}")
        return json.dumps(loan_data, default=json_serializer)

    except Exception as e:
        logger.error(f"Error retrieving loan application {loan_application_id}: {str(e)}")
        return json.dumps(
            {"error": f"Database error: {str(e)}"},
            default=json_serializer
        )
    finally:
        db.close()


def start_server() -> None:
    """Start the ApplicantDB MCP server."""
    logger.info("Starting ApplicantDB MCP Server")
    mcp.run()


if __name__ == "__main__":
    start_server()
