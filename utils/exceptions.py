from typing import Optional, Dict, Any


class LoanApprovalException(Exception):
    """Base exception for Loan Approval System."""

    def __init__(
        self,
        message: str,
        error_code: str = "INTERNAL_ERROR",
        status_code: int = 500,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        self.message = message
        self.error_code = error_code
        self.status_code = status_code
        self.details = details or {}
        super().__init__(self.message)

    def to_dict(self) -> Dict[str, Any]:
        """Convert exception to dictionary."""
        return {
            "error": self.error_code,
            "message": self.message,
            "status_code": self.status_code,
            "details": self.details,
        }


class ValidationException(LoanApprovalException):
    """Raised when request validation fails."""

    def __init__(
        self,
        message: str,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(
            message=message,
            error_code="VALIDATION_ERROR",
            status_code=422,
            details=details,
        )


class DatabaseException(LoanApprovalException):
    """Raised when database operation fails."""

    def __init__(
        self,
        message: str,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(
            message=message,
            error_code="DATABASE_ERROR",
            status_code=500,
            details=details,
        )


class WorkflowException(LoanApprovalException):
    """Raised when workflow orchestration fails."""

    def __init__(
        self,
        message: str,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(
            message=message,
            error_code="WORKFLOW_ERROR",
            status_code=500,
            details=details,
        )


class ExternalServiceException(LoanApprovalException):
    """Raised when external service (MCP, Claude) call fails."""

    def __init__(
        self,
        message: str,
        service_name: str = "external_service",
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        detail_dict = {"service": service_name}
        if details:
            detail_dict.update(details)

        super().__init__(
            message=message,
            error_code="EXTERNAL_SERVICE_ERROR",
            status_code=502,
            details=detail_dict,
        )


class ApplicantNotFoundException(LoanApprovalException):
    """Raised when applicant is not found."""

    def __init__(self, applicant_id: int) -> None:
        super().__init__(
            message=f"Applicant with ID {applicant_id} not found",
            error_code="APPLICANT_NOT_FOUND",
            status_code=404,
            details={"applicant_id": applicant_id},
        )


class LoanApplicationNotFoundException(LoanApprovalException):
    """Raised when loan application is not found."""

    def __init__(self, loan_application_id: int) -> None:
        super().__init__(
            message=f"Loan application with ID {loan_application_id} not found",
            error_code="LOAN_APPLICATION_NOT_FOUND",
            status_code=404,
            details={"loan_application_id": loan_application_id},
        )


class InvalidRequestException(LoanApprovalException):
    """Raised when request format is invalid."""

    def __init__(
        self,
        message: str,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(
            message=message,
            error_code="INVALID_REQUEST",
            status_code=400,
            details=details,
        )


class TimeoutException(LoanApprovalException):
    """Raised when operation times out."""

    def __init__(
        self,
        message: str,
        timeout_seconds: int = 0,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        detail_dict = {}
        if timeout_seconds > 0:
            detail_dict["timeout_seconds"] = timeout_seconds
        if details:
            detail_dict.update(details)

        super().__init__(
            message=message,
            error_code="TIMEOUT_ERROR",
            status_code=504,
            details=detail_dict,
        )


class ConfigurationException(LoanApprovalException):
    """Raised when configuration is invalid."""

    def __init__(
        self,
        message: str,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(
            message=message,
            error_code="CONFIGURATION_ERROR",
            status_code=500,
            details=details,
        )
