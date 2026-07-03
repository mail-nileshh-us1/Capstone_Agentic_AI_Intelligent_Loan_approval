import json
import logging
from typing import List, Optional
from pydantic import BaseModel, Field
from anthropic import Anthropic

from agents.applicant_profile_agent import ApplicantProfileResponse, run_applicant_profile_agent
from agents.financial_risk_agent import FinancialRiskResponse, run_financial_risk_agent

logger = logging.getLogger(__name__)


class LoanDecisionResponse(BaseModel):
    """Response model for loan decision."""
    classification: str = Field(
        ...,
        description="Loan decision classification: APPROVE, REJECT, or REVIEW"
    )
    risk_score: float = Field(
        ...,
        ge=0,
        le=100,
        description="Overall risk score from 0 to 100"
    )
    confidence_level: float = Field(
        ...,
        ge=0,
        le=100,
        description="Confidence level in decision from 0 to 100"
    )
    key_decision_factors: List[str] = Field(
        ...,
        description="List of key factors that influenced the decision"
    )
    explanation: str = Field(
        ...,
        description="Detailed explanation of the decision"
    )


class LoanDecisionAgent:
    """Agent for making loan approval decisions."""

    def __init__(self) -> None:
        self.client = Anthropic()
        self.model = "claude-opus-4-8"

    def make_decision(
        self,
        applicant_profile: dict,
        financial_risk: dict,
    ) -> LoanDecisionResponse:
        """
        Make loan decision based on applicant profile and financial risk analysis.

        Args:
            applicant_profile: Result from applicant profile agent
            financial_risk: Result from financial risk agent

        Returns:
            LoanDecisionResponse containing decision and reasoning
        """
        try:
            logger.info("Starting loan decision analysis")

            key_factors = []
            decision_reasons = []

            application_complete = applicant_profile.get("application_complete", False)
            if not application_complete:
                key_factors.append("Application incomplete")
                decision_reasons.append("Application missing required information")
                classification = "REVIEW"
                risk_score = 75.0
                confidence_level = 85.0
            else:
                dti = financial_risk.get("debt_to_income_ratio", 0)
                credit_risk = financial_risk.get("credit_score_risk_level", "medium")
                anomalies = financial_risk.get("anomalies_detected", [])
                income_stability = applicant_profile.get("income_stability_score", 0)
                employment_risk = applicant_profile.get("employment_risk", "medium")
                overall_risk = financial_risk.get("overall_risk_level", "medium")

                if dti > 50:
                    key_factors.append(f"High DTI: {dti:.2f}%")
                    decision_reasons.append(f"Debt-to-income ratio exceeds 50% threshold ({dti:.2f}%)")
                    classification = "REJECT"
                    risk_score = 85.0
                    confidence_level = 90.0
                elif credit_risk == "high":
                    key_factors.append("High credit risk")
                    decision_reasons.append("Credit score risk level is high")
                    classification = "REVIEW"
                    risk_score = 70.0
                    confidence_level = 80.0
                elif anomalies:
                    key_factors.append(f"{len(anomalies)} anomalies detected")
                    for anomaly in anomalies:
                        decision_reasons.append(f"Anomaly: {anomaly.get('rule_name', 'Unknown')}")
                    classification = "REVIEW"
                    risk_score = 65.0
                    confidence_level = 75.0
                else:
                    classification = "APPROVE"
                    key_factors.append("Application meets approval criteria")
                    decision_reasons.append("All risk factors within acceptable thresholds")
                    risk_score = self._calculate_risk_score(
                        dti, credit_risk, employment_risk, income_stability, overall_risk
                    )
                    confidence_level = self._calculate_confidence_level(
                        income_stability, employment_risk, credit_risk, dti
                    )

            key_factors.extend([
                f"Income Stability: {applicant_profile.get('income_stability_score', 0):.0f}",
                f"Employment Risk: {applicant_profile.get('employment_risk', 'unknown')}",
                f"Overall Risk: {financial_risk.get('overall_risk_level', 'unknown')}",
            ])

            explanation = self._generate_explanation(
                classification,
                applicant_profile,
                financial_risk,
                decision_reasons,
            )

            response = LoanDecisionResponse(
                classification=classification,
                risk_score=risk_score,
                confidence_level=confidence_level,
                key_decision_factors=key_factors,
                explanation=explanation,
            )

            logger.info(f"Loan decision completed: {classification}")
            return response

        except Exception as e:
            logger.error(f"Error making loan decision: {str(e)}")
            raise

    def _calculate_risk_score(
        self,
        dti: float,
        credit_risk: str,
        employment_risk: str,
        income_stability: float,
        overall_risk: str,
    ) -> float:
        """Calculate overall risk score."""
        score = 0.0

        if dti < 20:
            score += 10
        elif dti < 36:
            score += 20
        elif dti < 50:
            score += 35
        else:
            score += 50

        if credit_risk == "low":
            score += 10
        elif credit_risk == "medium":
            score += 25
        else:
            score += 40

        if employment_risk == "low":
            score += 10
        elif employment_risk == "medium":
            score += 20
        else:
            score += 35

        income_factor = (100 - income_stability) / 5
        score += income_factor

        if overall_risk == "low":
            score = max(0, score - 20)
        elif overall_risk == "critical":
            score = min(100, score + 20)

        return min(100, max(0, score))

    def _calculate_confidence_level(
        self,
        income_stability: float,
        employment_risk: str,
        credit_risk: str,
        dti: float,
    ) -> float:
        """Calculate confidence level in decision."""
        confidence = 50.0

        if income_stability > 70:
            confidence += 15
        elif income_stability > 50:
            confidence += 10
        else:
            confidence -= 5

        if employment_risk == "low":
            confidence += 15
        elif employment_risk == "medium":
            confidence += 5
        else:
            confidence -= 10

        if credit_risk == "low":
            confidence += 15
        elif credit_risk == "medium":
            confidence += 5
        else:
            confidence -= 10

        if dti < 36:
            confidence += 10
        elif dti < 50:
            confidence += 5
        else:
            confidence -= 10

        return min(100, max(0, confidence))

    def _generate_explanation(
        self,
        classification: str,
        applicant_profile: dict,
        financial_risk: dict,
        decision_reasons: List[str],
    ) -> str:
        """Generate detailed explanation for decision."""
        lines = []

        lines.append(f"LOAN DECISION: {classification}")
        lines.append("")

        lines.append("DECISION REASONS:")
        for reason in decision_reasons:
            lines.append(f"  • {reason}")

        lines.append("")
        lines.append("APPLICANT PROFILE SUMMARY:")
        lines.append(
            f"  • Income Stability Score: {applicant_profile.get('income_stability_score', 0):.0f}/100"
        )
        lines.append(
            f"  • Employment Risk: {applicant_profile.get('employment_risk', 'Unknown')}"
        )
        lines.append(
            f"  • Application Complete: {'Yes' if applicant_profile.get('application_complete') else 'No'}"
        )
        lines.append(
            f"  • Credit History: {applicant_profile.get('credit_history_summary', 'N/A')[:100]}..."
        )

        lines.append("")
        lines.append("FINANCIAL RISK SUMMARY:")
        lines.append(
            f"  • Debt-to-Income Ratio: {financial_risk.get('debt_to_income_ratio', 0):.2f}%"
        )
        lines.append(
            f"  • Credit Score Risk: {financial_risk.get('credit_score_risk_level', 'Unknown')}"
        )
        lines.append(
            f"  • Loan Amount Risk: {financial_risk.get('loan_amount_risk', 'Unknown')}"
        )
        lines.append(
            f"  • Overall Risk Level: {financial_risk.get('overall_risk_level', 'Unknown')}"
        )

        anomalies = financial_risk.get("anomalies_detected", [])
        if anomalies:
            lines.append("")
            lines.append(f"ANOMALIES DETECTED ({len(anomalies)}):")
            for anomaly in anomalies:
                lines.append(
                    f"  • [{anomaly.get('severity', 'unknown').upper()}] "
                    f"{anomaly.get('rule_name', 'Unknown')}: "
                    f"{anomaly.get('description', 'N/A')}"
                )

        lines.append("")
        lines.append("RECOMMENDATION:")
        if classification == "APPROVE":
            lines.append("  ✓ Application approved. Proceed with loan origination.")
        elif classification == "REJECT":
            lines.append("  ✗ Application rejected. Does not meet lending criteria.")
        else:
            lines.append("  ⚠ Application requires manual review by underwriting team.")

        return "\n".join(lines)


def run_loan_decision_agent(
    applicant_profile: dict,
    financial_risk: dict,
) -> dict:
    """
    Run loan decision agent and return structured decision.

    Args:
        applicant_profile: Result from applicant profile agent
        financial_risk: Result from financial risk agent

    Returns:
        Dictionary containing loan decision
    """
    agent = LoanDecisionAgent()
    response = agent.make_decision(applicant_profile, financial_risk)
    return response.model_dump()


if __name__ == "__main__":
    import sys

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )

    if len(sys.argv) < 3:
        print("Usage: python loan_decision_agent.py <applicant_id> <loan_application_id>")
        sys.exit(1)

    applicant_id = int(sys.argv[1])
    loan_application_id = int(sys.argv[2])

    applicant_result = run_applicant_profile_agent(applicant_id)
    financial_result = run_financial_risk_agent(applicant_id, loan_application_id)

    result = run_loan_decision_agent(applicant_result, financial_result)
    print(json.dumps(result, indent=2))
