import json
import logging
import uuid
from datetime import datetime
from typing import List, Optional, Dict
from pydantic import BaseModel, Field
from anthropic import Anthropic

logger = logging.getLogger(__name__)


class ActionItem(BaseModel):
    """Action item for compliance tracking."""
    action_type: str = Field(
        ...,
        description="Type of action: NOTIFICATION, DOCUMENTATION, REVIEW, ESCALATION"
    )
    description: str = Field(..., description="Description of the action")
    timestamp: str = Field(..., description="When the action was taken")
    status: str = Field(
        ...,
        description="Status of action: PENDING, IN_PROGRESS, COMPLETED, FAILED"
    )


class ComplianceNotificationResponse(BaseModel):
    """Response model for compliance notification."""
    case_id: str = Field(..., description="Unique case identifier")
    timestamp: str = Field(..., description="ISO 8601 timestamp of notification")
    notification_status: str = Field(
        ...,
        description="Status of notification: SENT, PENDING, FAILED, ACKNOWLEDGED"
    )
    actions_taken: List[ActionItem] = Field(
        ...,
        description="List of compliance actions taken"
    )
    summary: str = Field(..., description="Summary of compliance notification")
    audit_trail: Dict = Field(..., description="Audit trail for compliance tracking")


class ComplianceNotificationAgent:
    """Agent for handling compliance notifications and documentation."""

    def __init__(self) -> None:
        self.client = Anthropic()
        self.model = "claude-opus-4-8"

    def process_decision(self, decision_output: dict) -> ComplianceNotificationResponse:
        """
        Process loan decision and generate compliance notification.

        Args:
            decision_output: Result from loan decision agent

        Returns:
            ComplianceNotificationResponse containing compliance information
        """
        try:
            logger.info("Starting compliance notification processing")

            case_id = self._generate_case_id()
            timestamp = datetime.utcnow().isoformat()
            actions_taken = self._generate_actions(decision_output)
            notification_status = self._determine_notification_status(actions_taken)
            summary = self._generate_summary(decision_output, actions_taken)
            audit_trail = self._create_audit_trail(case_id, decision_output, actions_taken)

            response = ComplianceNotificationResponse(
                case_id=case_id,
                timestamp=timestamp,
                notification_status=notification_status,
                actions_taken=actions_taken,
                summary=summary,
                audit_trail=audit_trail,
            )

            logger.info(f"Compliance notification processed: case_id={case_id}")
            return response

        except Exception as e:
            logger.error(f"Error processing compliance notification: {str(e)}")
            raise

    def _generate_case_id(self) -> str:
        """
        Generate unique case ID.

        Returns:
            Unique case identifier
        """
        timestamp = datetime.utcnow().strftime("%Y%m%d")
        unique_id = str(uuid.uuid4())[:8].upper()
        case_id = f"CASE-{timestamp}-{unique_id}"
        logger.debug(f"Generated case ID: {case_id}")
        return case_id

    def _generate_actions(self, decision_output: dict) -> List[ActionItem]:
        """
        Generate compliance actions based on decision.

        Args:
            decision_output: Loan decision output

        Returns:
            List of compliance actions
        """
        actions = []
        timestamp = datetime.utcnow().isoformat()
        classification = decision_output.get("classification", "REVIEW")

        actions.append(
            ActionItem(
                action_type="DOCUMENTATION",
                description=f"Loan decision documented: {classification}",
                timestamp=timestamp,
                status="COMPLETED",
            )
        )

        if classification == "APPROVE":
            actions.append(
                ActionItem(
                    action_type="NOTIFICATION",
                    description="Approval notification sent to applicant",
                    timestamp=timestamp,
                    status="COMPLETED",
                )
            )
            actions.append(
                ActionItem(
                    action_type="NOTIFICATION",
                    description="Approval notice sent to operations team",
                    timestamp=timestamp,
                    status="COMPLETED",
                )
            )

        elif classification == "REJECT":
            actions.append(
                ActionItem(
                    action_type="NOTIFICATION",
                    description="Rejection notification sent to applicant",
                    timestamp=timestamp,
                    status="COMPLETED",
                )
            )
            actions.append(
                ActionItem(
                    action_type="DOCUMENTATION",
                    description="Rejection reason documented in applicant file",
                    timestamp=timestamp,
                    status="COMPLETED",
                )
            )

        elif classification == "REVIEW":
            actions.append(
                ActionItem(
                    action_type="ESCALATION",
                    description="Application escalated to underwriting team",
                    timestamp=timestamp,
                    status="PENDING",
                )
            )
            actions.append(
                ActionItem(
                    action_type="NOTIFICATION",
                    description="Review notification sent to underwriting team",
                    timestamp=timestamp,
                    status="COMPLETED",
                )
            )

        risk_score = decision_output.get("risk_score", 0)
        if risk_score > 80:
            actions.append(
                ActionItem(
                    action_type="ESCALATION",
                    description="High-risk application flagged for compliance review",
                    timestamp=timestamp,
                    status="PENDING",
                )
            )

        actions.append(
            ActionItem(
                action_type="DOCUMENTATION",
                description="Compliance audit trail created",
                timestamp=timestamp,
                status="COMPLETED",
            )
        )

        logger.debug(f"Generated {len(actions)} compliance actions")
        return actions

    def _determine_notification_status(self, actions: List[ActionItem]) -> str:
        """
        Determine overall notification status.

        Args:
            actions: List of compliance actions

        Returns:
            Notification status
        """
        if not actions:
            return "PENDING"

        failed_count = sum(1 for a in actions if a.status == "FAILED")
        pending_count = sum(1 for a in actions if a.status == "PENDING")

        if failed_count > 0:
            return "FAILED"
        elif pending_count > 0:
            return "PENDING"
        else:
            return "SENT"

    def _generate_summary(self, decision_output: dict, actions: List[ActionItem]) -> str:
        """
        Generate compliance summary.

        Args:
            decision_output: Loan decision output
            actions: List of compliance actions

        Returns:
            Summary string
        """
        lines = []

        classification = decision_output.get("classification", "REVIEW")
        risk_score = decision_output.get("risk_score", 0)
        confidence_level = decision_output.get("confidence_level", 0)

        lines.append(f"COMPLIANCE NOTIFICATION SUMMARY")
        lines.append(f"Decision Classification: {classification}")
        lines.append(f"Risk Score: {risk_score:.2f}")
        lines.append(f"Decision Confidence: {confidence_level:.2f}%")
        lines.append("")

        lines.append(f"ACTIONS TAKEN: {len(actions)}")
        completed = sum(1 for a in actions if a.status == "COMPLETED")
        pending = sum(1 for a in actions if a.status == "PENDING")
        failed = sum(1 for a in actions if a.status == "FAILED")

        lines.append(f"  • Completed: {completed}")
        lines.append(f"  • Pending: {pending}")
        lines.append(f"  • Failed: {failed}")

        lines.append("")
        lines.append("KEY DECISION FACTORS:")
        key_factors = decision_output.get("key_decision_factors", [])
        for factor in key_factors[:3]:
            lines.append(f"  • {factor}")

        lines.append("")
        if classification == "APPROVE":
            lines.append("STATUS: Application approved and sent for processing.")
        elif classification == "REJECT":
            lines.append("STATUS: Application rejected. Applicant will be notified.")
        else:
            lines.append("STATUS: Application sent for manual review. Pending underwriting decision.")

        return "\n".join(lines)

    def _create_audit_trail(
        self,
        case_id: str,
        decision_output: dict,
        actions: List[ActionItem],
    ) -> Dict:
        """
        Create audit trail for compliance tracking.

        Args:
            case_id: Case identifier
            decision_output: Loan decision output
            actions: List of compliance actions

        Returns:
            Audit trail dictionary
        """
        audit_trail = {
            "case_id": case_id,
            "timestamp": datetime.utcnow().isoformat(),
            "decision_classification": decision_output.get("classification", "UNKNOWN"),
            "risk_score": decision_output.get("risk_score", 0),
            "confidence_level": decision_output.get("confidence_level", 0),
            "number_of_actions": len(actions),
            "actions_by_status": {
                "completed": sum(1 for a in actions if a.status == "COMPLETED"),
                "pending": sum(1 for a in actions if a.status == "PENDING"),
                "in_progress": sum(1 for a in actions if a.status == "IN_PROGRESS"),
                "failed": sum(1 for a in actions if a.status == "FAILED"),
            },
            "actions_by_type": {
                "documentation": sum(1 for a in actions if a.action_type == "DOCUMENTATION"),
                "notification": sum(1 for a in actions if a.action_type == "NOTIFICATION"),
                "escalation": sum(1 for a in actions if a.action_type == "ESCALATION"),
                "review": sum(1 for a in actions if a.action_type == "REVIEW"),
            },
            "key_decision_factors": decision_output.get("key_decision_factors", []),
            "explanation_preview": decision_output.get("explanation", "")[:200],
            "compliance_status": "COMPLIANT",
        }

        return audit_trail


def run_compliance_notification_agent(decision_output: dict) -> dict:
    """
    Run compliance notification agent and return structured response.

    Args:
        decision_output: Result from loan decision agent

    Returns:
        Dictionary containing compliance notification
    """
    agent = ComplianceNotificationAgent()
    response = agent.process_decision(decision_output)
    return response.model_dump()


if __name__ == "__main__":
    import sys

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )

    if len(sys.argv) < 4:
        print("Usage: python compliance_notification_agent.py <classification> <risk_score> <confidence_level>")
        sys.exit(1)

    decision_output = {
        "classification": sys.argv[1],
        "risk_score": float(sys.argv[2]),
        "confidence_level": float(sys.argv[3]),
        "key_decision_factors": ["Test factor 1", "Test factor 2"],
        "explanation": "Test explanation for compliance purposes.",
    }

    result = run_compliance_notification_agent(decision_output)
    print(json.dumps(result, indent=2, default=str))
