from typing import Optional, List
from pydantic import BaseModel, Field, field_validator, model_validator
from enum import Enum


class EmploymentType(str, Enum):
    """Employment type enumeration."""
    EMPLOYED = "employed"
    SELF_EMPLOYED = "self_employed"
    UNEMPLOYED = "unemployed"
    RETIRED = "retired"


class LoanRequest(BaseModel):
    """Loan request schema."""

    applicant_id: int = Field(
        ...,
        gt=0,
        description="Unique applicant identifier"
    )
    age: int = Field(
        ...,
        ge=18,
        le=100,
        description="Age of applicant in years"
    )
    income: float = Field(
        ...,
        gt=0,
        description="Annual income in currency units"
    )
    employment_type: EmploymentType = Field(
        ...,
        description="Type of employment: employed, self_employed, unemployed, retired"
    )
    credit_score: int = Field(
        ...,
        ge=300,
        le=850,
        description="Credit score between 300 and 850"
    )
    loan_amount: float = Field(
        ...,
        gt=0,
        description="Requested loan amount in currency units"
    )
    tenure_months: int = Field(
        ...,
        gt=0,
        le=600,
        description="Loan tenure in months (1-600)"
    )
    existing_liabilities: List[dict] = Field(
        default_factory=list,
        description="List of existing liabilities"
    )
    location: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Applicant's location/address"
    )

    class Config:
        """Pydantic config."""
        use_enum_values = True
        schema_extra = {
            "example": {
                "applicant_id": 12345,
                "age": 35,
                "income": 75000.00,
                "employment_type": "employed",
                "credit_score": 720,
                "loan_amount": 50000.00,
                "tenure_months": 60,
                "existing_liabilities": [
                    {
                        "type": "credit_card",
                        "balance": 5000.00,
                        "monthly_payment": 250.00
                    }
                ],
                "location": "New York, NY"
            }
        }

    @field_validator("income")
    @classmethod
    def validate_income(cls, v: float) -> float:
        """Validate income is reasonable."""
        if v > 10000000:
            raise ValueError("Income exceeds maximum reasonable threshold")
        return round(v, 2)

    @field_validator("loan_amount")
    @classmethod
    def validate_loan_amount(cls, v: float) -> float:
        """Validate loan amount is reasonable."""
        if v > 50000000:
            raise ValueError("Loan amount exceeds maximum reasonable threshold")
        return round(v, 2)

    @field_validator("existing_liabilities")
    @classmethod
    def validate_liabilities(cls, v: List[dict]) -> List[dict]:
        """Validate existing liabilities structure."""
        for liability in v:
            if not isinstance(liability, dict):
                raise ValueError("Each liability must be a dictionary")
            if "type" not in liability or "balance" not in liability:
                raise ValueError("Each liability must have 'type' and 'balance'")
            if not isinstance(liability["balance"], (int, float)):
                raise ValueError("Liability balance must be numeric")
            if liability["balance"] < 0:
                raise ValueError("Liability balance cannot be negative")
        return v

    @model_validator(mode="after")
    def validate_loan_to_income_ratio(self) -> "LoanRequest":
        """Validate loan amount is reasonable relative to income."""
        if self.income > 0:
            if self.loan_amount > self.income * 5:
                raise ValueError(
                    f"Loan amount ({self.loan_amount}) exceeds 5x annual income ({self.income})"
                )
        return self


class LoanRequestResponse(BaseModel):
    """Response model for loan request submission."""

    request_id: str = Field(
        ...,
        description="Unique request identifier"
    )
    applicant_id: int = Field(
        ...,
        description="Applicant ID"
    )
    status: str = Field(
        ...,
        description="Request status: SUBMITTED, PROCESSING, APPROVED, REJECTED"
    )
    timestamp: str = Field(
        ...,
        description="ISO 8601 timestamp of request submission"
    )
    message: Optional[str] = Field(
        None,
        description="Status message or error details"
    )

    class Config:
        """Pydantic config."""
        schema_extra = {
            "example": {
                "request_id": "REQ-20240702-ABC123",
                "applicant_id": 12345,
                "status": "SUBMITTED",
                "timestamp": "2024-07-02T08:30:00Z",
                "message": "Loan request submitted successfully"
            }
        }


class LoanRequestBatch(BaseModel):
    """Batch loan request schema."""

    requests: List[LoanRequest] = Field(
        ...,
        min_items=1,
        max_items=100,
        description="List of loan requests (1-100)"
    )
    batch_id: Optional[str] = Field(
        None,
        description="Optional batch identifier"
    )

    class Config:
        """Pydantic config."""
        schema_extra = {
            "example": {
                "requests": [
                    {
                        "applicant_id": 12345,
                        "age": 35,
                        "income": 75000.00,
                        "employment_type": "employed",
                        "credit_score": 720,
                        "loan_amount": 50000.00,
                        "tenure_months": 60,
                        "existing_liabilities": [],
                        "location": "New York, NY"
                    }
                ],
                "batch_id": "BATCH-20240702-001"
            }
        }


class NewApplicantRequest(BaseModel):
    """Request schema for creating a new applicant with auto-generated ID."""

    age: int = Field(
        ...,
        ge=18,
        le=100,
        description="Age of applicant in years"
    )
    income: float = Field(
        ...,
        gt=0,
        description="Annual income in currency units"
    )
    employment_type: EmploymentType = Field(
        ...,
        description="Type of employment: employed, self_employed, unemployed, retired"
    )
    credit_score: int = Field(
        ...,
        ge=300,
        le=850,
        description="Credit score between 300 and 850"
    )
    loan_amount: float = Field(
        ...,
        gt=0,
        description="Requested loan amount in currency units"
    )
    tenure_months: int = Field(
        ...,
        gt=0,
        le=600,
        description="Loan tenure in months (1-600)"
    )
    existing_liabilities: List[dict] = Field(
        default_factory=list,
        description="List of existing liabilities"
    )
    location: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Applicant's location/address"
    )

    class Config:
        """Pydantic config."""
        use_enum_values = True
        schema_extra = {
            "example": {
                "age": 35,
                "income": 75000.00,
                "employment_type": "employed",
                "credit_score": 720,
                "loan_amount": 50000.00,
                "tenure_months": 60,
                "existing_liabilities": [],
                "location": "New York, NY"
            }
        }

    @field_validator("income")
    @classmethod
    def validate_income(cls, v: float) -> float:
        """Validate income is reasonable."""
        if v > 10000000:
            raise ValueError("Income exceeds maximum reasonable threshold")
        return round(v, 2)

    @field_validator("loan_amount")
    @classmethod
    def validate_loan_amount(cls, v: float) -> float:
        """Validate loan amount is reasonable."""
        if v > 50000000:
            raise ValueError("Loan amount exceeds maximum reasonable threshold")
        return round(v, 2)

    @field_validator("existing_liabilities")
    @classmethod
    def validate_liabilities(cls, v: List[dict]) -> List[dict]:
        """Validate existing liabilities structure."""
        for liability in v:
            if not isinstance(liability, dict):
                raise ValueError("Each liability must be a dictionary")
            if "type" not in liability or "balance" not in liability:
                raise ValueError("Each liability must have 'type' and 'balance'")
            if not isinstance(liability["balance"], (int, float)):
                raise ValueError("Liability balance must be numeric")
            if liability["balance"] < 0:
                raise ValueError("Liability balance cannot be negative")
        return v

    @model_validator(mode="after")
    def validate_loan_to_income_ratio(self) -> "NewApplicantRequest":
        """Validate loan amount is reasonable relative to income."""
        if self.income > 0:
            if self.loan_amount > self.income * 5:
                raise ValueError(
                    f"Loan amount ({self.loan_amount}) exceeds 5x annual income ({self.income})"
                )
        return self
