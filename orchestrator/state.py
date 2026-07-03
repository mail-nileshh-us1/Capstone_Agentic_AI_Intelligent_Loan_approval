from typing import TypedDict, List, Optional, Dict, Any
from datetime import datetime


class LoanInput(TypedDict):
    """Input structure for loan processing."""
    applicant_id: int
    loan_application_id: int
    timestamp: str
    age: int
    income: float
    employment_type: str
    credit_score: int
    loan_amount: float
    tenure_months: int
    existing_liabilities: List[dict]
    location: str


class ActionItem(TypedDict):
    """Action item structure."""
    action_type: str
    description: str
    timestamp: str
    status: str


class AnomalyFinding(TypedDict):
    """Anomaly finding structure."""
    rule_id: int
    rule_name: str
    detected: bool
    severity: str
    description: str


class ProfileResult(TypedDict):
    """Result from applicant profile agent."""
    income_stability_score: float
    employment_risk: str
    credit_history_summary: str
    application_complete: bool
    timestamp: str


class RiskResult(TypedDict):
    """Result from financial risk agent."""
    debt_to_income_ratio: float
    credit_score_risk_level: str
    loan_amount_risk: str
    anomalies_detected: List[AnomalyFinding]
    overall_risk_level: str
    reasoning: str
    timestamp: str


class DecisionResult(TypedDict):
    """Result from loan decision agent."""
    classification: str
    risk_score: float
    confidence_level: float
    key_decision_factors: List[str]
    explanation: str
    timestamp: str


class AuditTrail(TypedDict):
    """Audit trail structure."""
    case_id: str
    timestamp: str
    decision_classification: str
    risk_score: float
    confidence_level: float
    number_of_actions: int
    actions_by_status: Dict[str, int]
    actions_by_type: Dict[str, int]
    key_decision_factors: List[str]
    explanation_preview: str
    compliance_status: str


class NotificationResult(TypedDict):
    """Result from compliance notification agent."""
    case_id: str
    timestamp: str
    notification_status: str
    actions_taken: List[ActionItem]
    summary: str
    audit_trail: AuditTrail


class ErrorInfo(TypedDict):
    """Error information structure."""
    step: str
    error_message: str
    timestamp: str
    severity: str
    traceback: Optional[str]


class OrchestratorState(TypedDict):
    """Main orchestrator state for loan approval workflow."""
    loan_input: LoanInput
    profile_result: Optional[ProfileResult]
    risk_result: Optional[RiskResult]
    decision_result: Optional[DecisionResult]
    notification_result: Optional[NotificationResult]
    errors: List[ErrorInfo]
    workflow_status: str
    workflow_start_time: str
    workflow_end_time: Optional[str]
    execution_trace: List[Dict[str, Any]]
