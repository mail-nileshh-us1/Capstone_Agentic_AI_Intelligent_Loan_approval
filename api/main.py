import logging
import os
import sys
from datetime import datetime
from typing import Dict, Optional, List

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI, HTTPException, status, Depends, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import ValidationError, Field

from database.db import init_db, shutdown_db, get_db
from schemas.loan_request import LoanRequest, LoanRequestResponse, NewApplicantRequest
from orchestrator.loan_graph import create_orchestrator
from services.claude_service import generate_explanation
from utils.exceptions import (
    LoanApprovalException,
    ValidationException,
    WorkflowException,
    ExternalServiceException,
    InvalidRequestException,
)

logger = logging.getLogger(__name__)

app = FastAPI(
    title="Intelligent Loan Approval System",
    description="AI-powered loan approval workflow with LangGraph orchestration",
    version="1.0.0",
)


@app.exception_handler(LoanApprovalException)
async def loan_approval_exception_handler(request: Request, exc: LoanApprovalException) -> JSONResponse:
    """Handle custom loan approval exceptions."""
    logger.error(f"LoanApprovalException: {exc.message}", extra=exc.details)
    return JSONResponse(
        status_code=exc.status_code,
        content=exc.to_dict(),
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """Handle Pydantic validation errors."""
    logger.error(f"Validation error: {str(exc)}")
    errors = exc.errors()
    return JSONResponse(
        status_code=422,
        content={
            "error": "VALIDATION_ERROR",
            "message": "Request validation failed",
            "status_code": 422,
            "details": {"validation_errors": [{"field": str(e["loc"]), "message": e["msg"]} for e in errors]},
        },
    )


@app.on_event("startup")
async def startup_event() -> None:
    """Initialize database and services on startup."""
    try:
        logger.info("Starting Intelligent Loan Approval System")
        init_db()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Startup error: {str(e)}")
        raise


@app.on_event("shutdown")
async def shutdown_event() -> None:
    """Cleanup on shutdown."""
    try:
        logger.info("Shutting down Intelligent Loan Approval System")
        shutdown_db()
        logger.info("Shutdown completed successfully")
    except Exception as e:
        logger.error(f"Shutdown error: {str(e)}")


@app.get("/health", tags=["Health"])
async def health_check() -> Dict[str, str]:
    """
    Health check endpoint.

    Returns:
        Health status
    """
    return {
        "status": "healthy",
        "service": "Intelligent Loan Approval System",
        "timestamp": datetime.utcnow().isoformat(),
    }


@app.post(
    "/loan/evaluate",
    response_model=Dict,
    status_code=status.HTTP_200_OK,
    tags=["Loan Evaluation"],
    summary="Evaluate loan application",
    description="Evaluate loan application using AI agents and return decision",
)
async def evaluate_loan(request: LoanRequest) -> Dict:
    """
    Evaluate loan application.

    Args:
        request: Loan request details

    Returns:
        Loan decision with comprehensive analysis

    Raises:
        HTTPException: If validation or processing fails
    """
    request_id = f"REQ-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}-{request.applicant_id}"

    try:
        logger.info(f"Received loan evaluation request: {request_id}, applicant_id={request.applicant_id}")

        validate_loan_request(request)

        orchestrator = create_orchestrator()

        logger.info(f"Invoking LangGraph orchestrator for {request_id}")
        workflow_result = orchestrator.process(
            applicant_id=request.applicant_id,
            loan_application_id=request.applicant_id,
            age=request.age,
            income=request.income,
            employment_type=request.employment_type,
            credit_score=request.credit_score,
            loan_amount=request.loan_amount,
            tenure_months=request.tenure_months,
            existing_liabilities=request.existing_liabilities,
            location=request.location,
        )

        if workflow_result.get("workflow_status") == "failed":
            logger.error(f"Workflow failed for {request_id}")
            errors = workflow_result.get("errors", [])
            error_messages = [e.get("error_message") for e in errors]
            raise WorkflowException(
                message=f"Workflow processing failed: {', '.join(error_messages)}",
                details={"errors": errors, "request_id": request_id},
            )

        decision_result = workflow_result.get("decision_result", {})
        profile_result = workflow_result.get("profile_result", {})
        risk_result = workflow_result.get("risk_result", {})
        notification_result = workflow_result.get("notification_result", {})

        business_explanation = ""
        try:
            business_explanation = generate_explanation(profile_result, risk_result, decision_result)
        except Exception as e:
            logger.warning(f"Failed to generate business explanation: {str(e)}")
            business_explanation = "Explanation generation unavailable"

        response = {
            "request_id": request_id,
            "applicant_id": request.applicant_id,
            "timestamp": datetime.utcnow().isoformat(),
            "workflow_status": workflow_result.get("workflow_status", "unknown"),
            "decision": {
                "classification": decision_result.get("classification", "REVIEW"),
                "risk_score": decision_result.get("risk_score", 0),
                "confidence_level": decision_result.get("confidence_level", 0),
                "key_factors": decision_result.get("key_decision_factors", []),
                "explanation": decision_result.get("explanation", ""),
                "business_explanation": business_explanation,
            },
            "profile_analysis": {
                "income_stability_score": profile_result.get("income_stability_score", 0),
                "employment_risk": profile_result.get("employment_risk", "unknown"),
                "credit_history_summary": profile_result.get("credit_history_summary", ""),
                "application_complete": profile_result.get("application_complete", False),
            },
            "financial_risk": {
                "debt_to_income_ratio": risk_result.get("debt_to_income_ratio", 0),
                "credit_score_risk_level": risk_result.get("credit_score_risk_level", "unknown"),
                "loan_amount_risk": risk_result.get("loan_amount_risk", "unknown"),
                "overall_risk_level": risk_result.get("overall_risk_level", "unknown"),
                "anomalies_detected": risk_result.get("anomalies_detected", []),
            },
            "compliance": {
                "case_id": notification_result.get("case_id", ""),
                "notification_status": notification_result.get("notification_status", ""),
                "actions_taken": notification_result.get("actions_taken", []),
            },
            "execution_trace": workflow_result.get("execution_trace", []),
        }

        logger.info(
            f"Loan evaluation completed: {request_id}, decision={response['decision']['classification']}"
        )

        return response

    except LoanApprovalException:
        raise

    except ValidationError as e:
        logger.error(f"Validation error for {request_id}: {str(e)}")
        raise ValidationException(
            message="Request validation failed",
            details={"validation_error": str(e), "request_id": request_id},
        )

    except Exception as e:
        logger.error(f"Unexpected error processing {request_id}: {str(e)}", exc_info=True)
        raise ExternalServiceException(
            message=f"Loan evaluation failed: {str(e)}",
            service_name="loan_evaluation",
            details={"request_id": request_id},
        )


def validate_loan_request(request: LoanRequest) -> None:
    """
    Validate loan request details.

    Args:
        request: Loan request to validate

    Raises:
        InvalidRequestException: If validation fails
    """
    if request.applicant_id <= 0:
        raise InvalidRequestException(
            message="Applicant ID must be positive",
            details={"field": "applicant_id", "value": request.applicant_id},
        )

    if request.age < 18 or request.age > 100:
        raise InvalidRequestException(
            message="Applicant age must be between 18 and 100",
            details={"field": "age", "value": request.age},
        )

    if request.income <= 0:
        raise InvalidRequestException(
            message="Income must be positive",
            details={"field": "income", "value": request.income},
        )

    if request.credit_score < 300 or request.credit_score > 850:
        raise InvalidRequestException(
            message="Credit score must be between 300 and 850",
            details={"field": "credit_score", "value": request.credit_score},
        )

    if request.loan_amount <= 0:
        raise InvalidRequestException(
            message="Loan amount must be positive",
            details={"field": "loan_amount", "value": request.loan_amount},
        )

    if request.tenure_months <= 0 or request.tenure_months > 600:
        raise InvalidRequestException(
            message="Loan tenure must be between 1 and 600 months",
            details={"field": "tenure_months", "value": request.tenure_months},
        )

    if not request.location:
        raise InvalidRequestException(
            message="Location is required",
            details={"field": "location"},
        )

    debt_to_income_ratio = (
        request.loan_amount / (request.income / 12)
        if request.income > 0
        else 0
    )
    if debt_to_income_ratio > 5:
        raise InvalidRequestException(
            message=f"Proposed loan exceeds 5x monthly income",
            details={"field": "loan_amount", "dti_ratio": debt_to_income_ratio, "max_allowed": 5},
        )


@app.get("/applicants", tags=["Applicants"])
async def get_applicants(skip: int = 0, limit: int = 1000) -> Dict:
    """
    Get all applicants from database.

    Args:
        skip: Number of applicants to skip
        limit: Maximum number to return

    Returns:
        List of applicants with basic info
    """
    try:
        from database.db import init_db
        from models.applicant import Applicant

        db_manager = init_db()
        db = db_manager.get_session()

        applicants = db.query(Applicant).offset(skip).limit(limit).all()

        applicant_list = []
        for app in applicants:
            applicant_list.append({
                "id": app.applicant_id,
                "name": f"{app.first_name} {app.last_name}",
                "income": float(app.annual_income),
                "employment": app.employment_status,
                "city": app.city,
                "state": app.state,
            })

        db.close()
        return {"applicants": applicant_list, "total": len(applicant_list)}

    except Exception as e:
        raise LoanApprovalException(
            message=f"Failed to fetch applicants: {str(e)}",
            error_code="APPLICANT_FETCH_ERROR",
        )


@app.get("/applicants/{applicant_id}", tags=["Applicants"])
async def get_applicant_details(applicant_id: int) -> Dict:
    """
    Get applicant details including credit and liabilities.

    Args:
        applicant_id: The applicant ID

    Returns:
        Applicant details with credit history and liabilities
    """
    try:
        from database.db import init_db
        from models.applicant import Applicant
        from models.credit_history import CreditHistory
        from models.liabilities import Liability
        from datetime import datetime

        db_manager = init_db()
        db = db_manager.get_session()

        applicant = db.query(Applicant).filter(
            Applicant.applicant_id == applicant_id
        ).first()

        if not applicant:
            db.close()
            raise LoanApprovalException(
                message=f"Applicant {applicant_id} not found",
                error_code="APPLICANT_NOT_FOUND",
            )

        credit = db.query(CreditHistory).filter(
            CreditHistory.applicant_id == applicant_id
        ).first()

        liabilities = db.query(Liability).filter(
            Liability.applicant_id == applicant_id
        ).all()

        today = datetime.now().date()
        age = (today - applicant.date_of_birth).days // 365

        result = {
            "id": applicant.applicant_id,
            "name": f"{applicant.first_name} {applicant.last_name}",
            "age": age,
            "income": float(applicant.annual_income),
            "employment": applicant.employment_status,
            "city": applicant.city,
            "state": applicant.state,
            "credit_score": credit.credit_score if credit else 650,
            "liabilities": [
                {
                    "type": l.liability_type,
                    "balance": float(l.current_balance),
                    "monthly_payment": float(l.monthly_payment),
                }
                for l in liabilities
            ],
        }

        db.close()
        return result

    except LoanApprovalException:
        raise
    except Exception as e:
        raise LoanApprovalException(
            message=f"Failed to fetch applicant details: {str(e)}",
            error_code="APPLICANT_DETAIL_ERROR",
        )


@app.post("/applicants/create", tags=["Applicants"])
async def create_new_applicant(request: NewApplicantRequest) -> Dict:
    """
    Create a new applicant with auto-generated ID.

    Returns:
        New applicant record with generated ID
    """
    try:
        from datetime import datetime
        from models.applicant import Applicant
        from models.credit_history import CreditHistory
        from models.liabilities import Liability
        from models.loan_application import LoanApplication

        db_manager = init_db()
        db = db_manager.get_session()

        # Find next available applicant ID
        max_id = db.query(Applicant).count()
        new_applicant_id = max_id + 1

        # Calculate DOB from age
        today = datetime.now().date()
        dob = today.replace(year=today.year - request.age)

        # Parse location (format: "City, State")
        location_parts = request.location.split(',')
        city = location_parts[0].strip() if len(location_parts) > 0 else "Unknown"
        state = location_parts[1].strip() if len(location_parts) > 1 else "XX"

        # Create Applicant record
        new_applicant = Applicant(
            first_name="Applicant",
            last_name=f"ID{new_applicant_id}",
            email=f"applicant{new_applicant_id}@loansystem.com",
            phone=f"555-{new_applicant_id:06d}",
            date_of_birth=dob,
            street_address="N/A",
            city=city,
            state=state,
            zip_code="00000",
            country="USA",
            annual_income=request.income,
            employment_status=request.employment_type,
            employer_name="Self",
            job_title="Applicant",
            created_by="system",
            updated_by="system"
        )
        db.add(new_applicant)
        db.flush()

        # Create CreditHistory record
        credit_history = CreditHistory(
            applicant_id=new_applicant.applicant_id,
            credit_score=request.credit_score,
            report_date=today,
            accounts_count=0,
            inquiry_count=0,
            delinquency_status="None",
            created_by="system",
            updated_by="system"
        )
        db.add(credit_history)

        # Create LoanApplication record
        loan_app = LoanApplication(
            applicant_id=new_applicant.applicant_id,
            loan_amount=request.loan_amount,
            loan_term_months=request.tenure_months,
            loan_type="personal",
            status="submitted",
            application_date=today,
            created_by="system",
            updated_by="system"
        )
        db.add(loan_app)

        # Create Liabilities if provided
        for liability in request.existing_liabilities:
            new_liability = Liability(
                applicant_id=new_applicant.applicant_id,
                liability_type=liability.get('type', 'other'),
                current_balance=liability.get('balance', 0),
                monthly_payment=liability.get('monthly_payment', 0),
                created_by="system",
                updated_by="system"
            )
            db.add(new_liability)

        db.commit()

        logger.info(f"Created new applicant: ID={new_applicant.applicant_id}")

        result = {
            "applicant_id": new_applicant.applicant_id,
            "name": f"Applicant ID{new_applicant_id}",
            "income": float(new_applicant.annual_income),
            "employment": new_applicant.employment_status,
            "credit_score": request.credit_score,
            "city": city,
            "state": state,
            "message": f"✅ New applicant created with ID: {new_applicant.applicant_id}"
        }

        db.close()
        return result

    except Exception as e:
        logger.error(f"Error creating applicant: {str(e)}", exc_info=True)
        raise LoanApprovalException(
            message=f"Failed to create applicant: {str(e)}",
            error_code="APPLICANT_CREATE_ERROR",
            status_code=500
        )


@app.get("/", tags=["Root"])
async def root() -> Dict[str, str]:
    """
    Root endpoint.

    Returns:
        Welcome message
    """
    return {
        "message": "Welcome to Intelligent Loan Approval System",
        "version": "1.0.0",
        "docs_url": "/docs",
    }


if __name__ == "__main__":
    import uvicorn

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )

    host = os.getenv("FASTAPI_HOST", "0.0.0.0")
    port = int(os.getenv("FASTAPI_PORT", "8000"))

    logger.info(f"Starting FastAPI server on {host}:{port}")

    uvicorn.run(
        app,
        host=host,
        port=port,
        log_level="info",
    )
