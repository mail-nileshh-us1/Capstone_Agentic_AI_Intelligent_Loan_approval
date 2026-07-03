import json
import logging
from typing import Optional, List
from pydantic import BaseModel, Field
from anthropic import Anthropic

from mcp_servers.applicant_mcp import (
    get_applicant,
    get_credit_history,
    get_liabilities,
    get_loan_application,
)
from mcp_servers.risk_rules_mcp import (
    get_credit_rule,
    get_dti_rule,
    get_loan_amount_rule,
    get_anomaly_rule,
)

logger = logging.getLogger(__name__)


class AnomalyFinding(BaseModel):
    """Anomaly detection finding."""
    rule_id: int = Field(..., description="Anomaly rule ID")
    rule_name: str = Field(..., description="Name of the anomaly rule")
    detected: bool = Field(..., description="Whether anomaly was detected")
    severity: str = Field(..., description="Severity level: low, medium, high, critical")
    description: str = Field(..., description="Description of the finding")


class FinancialRiskResponse(BaseModel):
    """Response model for financial risk analysis."""
    debt_to_income_ratio: float = Field(
        ...,
        ge=0,
        le=100,
        description="Debt to income ratio as percentage"
    )
    credit_score_risk_level: str = Field(
        ...,
        description="Risk level based on credit score: low, medium, or high"
    )
    loan_amount_risk: str = Field(
        ...,
        description="Risk level for loan amount: low, medium, or high"
    )
    anomalies_detected: List[AnomalyFinding] = Field(
        ...,
        description="List of detected anomalies"
    )
    overall_risk_level: str = Field(
        ...,
        description="Overall risk assessment: low, medium, high, or critical"
    )
    reasoning: str = Field(
        ...,
        description="Detailed reasoning for risk assessment"
    )


class FinancialRiskAgent:
    """Agent for analyzing financial risk of applicants."""

    def __init__(self) -> None:
        self.client = Anthropic()
        self.model = "claude-opus-4-8"

    def analyze_financial_risk(
        self,
        applicant_id: int,
        loan_application_id: int,
        credit_score: int,
        income: float,
        loan_amount: float,
        existing_liabilities: List[dict],
    ) -> FinancialRiskResponse:
        """
        Analyze financial risk for an applicant.

        Args:
            applicant_id: The ID of the applicant
            loan_application_id: The ID of the loan application
            credit_score: Credit score from request (not database)
            income: Annual income from request (not database)
            loan_amount: Loan amount from request (not database)
            existing_liabilities: Liabilities from request (not database)

        Returns:
            FinancialRiskResponse containing risk assessment
        """
        try:
            logger.info(
                f"Starting financial risk analysis for applicant_id: {applicant_id}, "
                f"credit_score: {credit_score}, income: {income}"
            )

            dti = self._calculate_debt_to_income_ratio_from_request(income, existing_liabilities)
            credit_risk = self._assess_credit_score_risk_from_request(credit_score)
            loan_risk = self._assess_loan_amount_risk_from_request(loan_amount)
            anomalies = self._detect_anomalies_from_request(income, loan_amount, existing_liabilities)
            overall_risk = self._determine_overall_risk(dti, credit_risk, loan_risk, anomalies)
            reasoning = self._generate_reasoning(dti, credit_risk, loan_risk, anomalies, overall_risk)

            response = FinancialRiskResponse(
                debt_to_income_ratio=dti,
                credit_score_risk_level=credit_risk,
                loan_amount_risk=loan_risk,
                anomalies_detected=anomalies,
                overall_risk_level=overall_risk,
                reasoning=reasoning,
            )

            logger.info(
                f"Financial risk analysis completed for applicant_id: {applicant_id}, "
                f"overall_risk: {overall_risk}"
            )
            return response

        except Exception as e:
            logger.error(f"Error analyzing financial risk: {str(e)}")
            raise

    def _fetch_applicant_data(self, applicant_id: int) -> Optional[dict]:
        """Fetch applicant data from MCP."""
        try:
            applicant_json = get_applicant(applicant_id)
            data = json.loads(applicant_json)
            return None if "error" in data else data
        except Exception as e:
            logger.error(f"Error fetching applicant data: {str(e)}")
            return None

    def _fetch_loan_application_data(self, loan_application_id: int) -> Optional[dict]:
        """Fetch loan application data from MCP."""
        try:
            loan_json = get_loan_application(loan_application_id)
            data = json.loads(loan_json)
            return None if "error" in data else data
        except Exception as e:
            logger.error(f"Error fetching loan application data: {str(e)}")
            return None

    def _fetch_credit_history(self, applicant_id: int) -> Optional[dict]:
        """Fetch credit history from MCP."""
        try:
            credit_json = get_credit_history(applicant_id)
            data = json.loads(credit_json)
            return None if "error" in data else data
        except Exception as e:
            logger.error(f"Error fetching credit history: {str(e)}")
            return None

    def _fetch_liabilities(self, applicant_id: int) -> Optional[dict]:
        """Fetch liabilities from MCP."""
        try:
            liabilities_json = get_liabilities(applicant_id)
            data = json.loads(liabilities_json)
            return None if "error" in data else data
        except Exception as e:
            logger.error(f"Error fetching liabilities: {str(e)}")
            return None

    def _calculate_debt_to_income_ratio_from_request(self, income: float, existing_liabilities: List[dict]) -> float:
        """
        Calculate debt to income ratio from request parameters.

        Args:
            income: Annual income
            existing_liabilities: List of liabilities from request

        Returns:
            Debt to income ratio as percentage
        """
        if income <= 0:
            return 0.0

        monthly_income = income / 12
        total_monthly_debt = 0.0

        for liability in existing_liabilities:
            monthly_payment = liability.get("monthly_payment", 0)
            if isinstance(monthly_payment, (int, float)):
                total_monthly_debt += float(monthly_payment)

        if monthly_income > 0:
            dti = (total_monthly_debt / monthly_income) * 100
            return min(100.0, dti)

        return 0.0

    def _calculate_debt_to_income_ratio(self, applicant_data: dict, liabilities_data: Optional[dict]) -> float:
        """
        Calculate debt to income ratio.

        Args:
            applicant_data: Applicant information
            liabilities_data: Liabilities information

        Returns:
            Debt to income ratio as percentage
        """
        annual_income = float(applicant_data.get("annual_income", 0))

        if annual_income <= 0:
            return 0.0

        monthly_income = annual_income / 12

        total_monthly_debt = 0.0
        if liabilities_data and "total_monthly_payment" in liabilities_data:
            total_monthly_debt = float(liabilities_data["total_monthly_payment"])

        if monthly_income > 0:
            dti = (total_monthly_debt / monthly_income) * 100
            return min(100.0, dti)

        return 0.0

    def _assess_credit_score_risk_from_request(self, credit_score: int) -> str:
        """
        Assess credit score risk level from request parameter.

        Args:
            credit_score: Credit score from request

        Returns:
            Risk level: "low", "medium", or "high"
        """
        if credit_score >= 750:
            return "low"
        elif credit_score >= 670:
            return "medium"
        else:
            return "high"

    def _assess_credit_score_risk(self, credit_data: Optional[dict]) -> str:
        """
        Assess credit score risk level.

        Args:
            credit_data: Credit history data

        Returns:
            Risk level: "low", "medium", or "high"
        """
        if not credit_data or not credit_data.get("credit_histories"):
            return "high"

        latest_credit = credit_data["credit_histories"][0]
        credit_score = latest_credit.get("credit_score")

        if not credit_score:
            return "high"

        if credit_score >= 750:
            return "low"
        elif credit_score >= 670:
            return "medium"
        else:
            return "high"

    def _assess_loan_amount_risk_from_request(self, loan_amount: float) -> str:
        """
        Assess loan amount risk level from request parameter.

        Args:
            loan_amount: Loan amount from request

        Returns:
            Risk level: "low", "medium", or "high"
        """
        if loan_amount <= 0:
            return "low"
        elif loan_amount <= 15000:
            return "low"
        elif loan_amount <= 50000:
            return "medium"
        else:
            return "high"

    def _assess_loan_amount_risk(self, loan_app_data: dict) -> str:
        """
        Assess loan amount risk level.

        Args:
            loan_app_data: Loan application data

        Returns:
            Risk level: "low", "medium", or "high"
        """
        try:
            loan_amount = float(loan_app_data.get("loan_amount", 0))
            loan_type = loan_app_data.get("loan_type", "personal")

            if loan_amount <= 0:
                return "low"

            if loan_type == "personal":
                if loan_amount <= 15000:
                    return "low"
                elif loan_amount <= 50000:
                    return "medium"
                else:
                    return "high"
            elif loan_type == "home":
                if loan_amount <= 500000:
                    return "low"
                elif loan_amount <= 1000000:
                    return "medium"
                else:
                    return "high"
            elif loan_type == "auto":
                if loan_amount <= 50000:
                    return "low"
                elif loan_amount <= 100000:
                    return "medium"
                else:
                    return "high"
            else:
                if loan_amount <= 25000:
                    return "low"
                elif loan_amount <= 100000:
                    return "medium"
                else:
                    return "high"

        except Exception as e:
            logger.warning(f"Error assessing loan amount risk: {str(e)}")
            return "medium"

    def _detect_anomalies_from_request(
        self,
        income: float,
        loan_amount: float,
        existing_liabilities: List[dict],
    ) -> List[AnomalyFinding]:
        """
        Detect anomalies from request parameters.

        Args:
            income: Annual income
            loan_amount: Loan amount
            existing_liabilities: List of liabilities

        Returns:
            List of detected anomalies
        """
        anomalies = []

        total_liability_balance = sum(float(l.get("balance", 0)) for l in existing_liabilities)
        if income > 0 and total_liability_balance > (income * 0.8):
            anomalies.append(
                AnomalyFinding(
                    rule_id=3,
                    rule_name="High Debt Load",
                    detected=True,
                    severity="high",
                    description=f"Total debt ({total_liability_balance}) exceeds 80% of annual income"
                )
            )

        if income > 0 and loan_amount > (income * 2):
            anomalies.append(
                AnomalyFinding(
                    rule_id=4,
                    rule_name="Loan Amount Exceeds Income",
                    detected=True,
                    severity="high",
                    description=f"Loan amount ({loan_amount}) exceeds 2x annual income"
                )
            )

        return anomalies

    def _detect_anomalies(
        self,
        applicant_data: dict,
        loan_app_data: dict,
        credit_data: Optional[dict],
        liabilities_data: Optional[dict],
    ) -> List[AnomalyFinding]:
        """
        Detect anomalies in application data.

        Args:
            applicant_data: Applicant information
            loan_app_data: Loan application data
            credit_data: Credit history data
            liabilities_data: Liabilities data

        Returns:
            List of detected anomalies
        """
        anomalies = []

        if credit_data and credit_data.get("credit_histories"):
            latest_credit = credit_data["credit_histories"][0]
            inquiry_count = latest_credit.get("inquiry_count", 0)
            if inquiry_count > 5:
                anomalies.append(
                    AnomalyFinding(
                        rule_id=1,
                        rule_name="High Inquiry Count",
                        detected=True,
                        severity="high",
                        description=f"Unusual number of credit inquiries detected: {inquiry_count}"
                    )
                )

            delinquency_status = latest_credit.get("delinquency_status", "None")
            if delinquency_status and delinquency_status.lower() != "none":
                anomalies.append(
                    AnomalyFinding(
                        rule_id=2,
                        rule_name="Delinquency Status",
                        detected=True,
                        severity="critical",
                        description=f"Delinquency status found: {delinquency_status}"
                    )
                )

        if liabilities_data:
            total_balance = float(liabilities_data.get("total_balance", 0))
            annual_income = float(applicant_data.get("annual_income", 0))
            if annual_income > 0:
                debt_to_income_threshold = 0.8
                if total_balance > (annual_income * debt_to_income_threshold):
                    anomalies.append(
                        AnomalyFinding(
                            rule_id=3,
                            rule_name="High Debt Load",
                            detected=True,
                            severity="high",
                            description=f"Total debt ({total_balance}) exceeds 80% of annual income"
                        )
                    )

        loan_amount = float(loan_app_data.get("loan_amount", 0))
        annual_income = float(applicant_data.get("annual_income", 0))
        if annual_income > 0:
            if loan_amount > (annual_income * 2):
                anomalies.append(
                    AnomalyFinding(
                        rule_id=4,
                        rule_name="Loan Amount Exceeds Income",
                        detected=True,
                        severity="high",
                        description=f"Loan amount ({loan_amount}) exceeds 2x annual income"
                    )
                )

        return anomalies

    def _determine_overall_risk(
        self,
        dti: float,
        credit_risk: str,
        loan_risk: str,
        anomalies: List[AnomalyFinding],
    ) -> str:
        """
        Determine overall risk level.

        Args:
            dti: Debt to income ratio
            credit_risk: Credit score risk level
            loan_risk: Loan amount risk level
            anomalies: List of detected anomalies

        Returns:
            Overall risk level: "low", "medium", "high", or "critical"
        """
        risk_score = 0

        if dti < 36:
            risk_score += 0
        elif dti < 50:
            risk_score += 1
        elif dti < 70:
            risk_score += 2
        else:
            risk_score += 3

        if credit_risk == "low":
            risk_score += 0
        elif credit_risk == "medium":
            risk_score += 1
        else:
            risk_score += 2

        if loan_risk == "low":
            risk_score += 0
        elif loan_risk == "medium":
            risk_score += 1
        else:
            risk_score += 2

        critical_anomalies = [a for a in anomalies if a.severity == "critical"]
        if critical_anomalies:
            return "critical"

        high_anomalies = [a for a in anomalies if a.severity == "high"]
        risk_score += len(high_anomalies)

        if risk_score >= 6:
            return "critical"
        elif risk_score >= 4:
            return "high"
        elif risk_score >= 2:
            return "medium"
        else:
            return "low"

    def _generate_reasoning(
        self,
        dti: float,
        credit_risk: str,
        loan_risk: str,
        anomalies: List[AnomalyFinding],
        overall_risk: str,
    ) -> str:
        """
        Generate detailed reasoning for risk assessment.

        Args:
            dti: Debt to income ratio
            credit_risk: Credit score risk level
            loan_risk: Loan amount risk level
            anomalies: List of detected anomalies
            overall_risk: Overall risk level

        Returns:
            Detailed reasoning string
        """
        reasoning_parts = []

        reasoning_parts.append(f"Overall Risk Assessment: {overall_risk.upper()}")
        reasoning_parts.append("")

        reasoning_parts.append(f"Debt-to-Income Ratio: {dti:.2f}%")
        if dti < 36:
            reasoning_parts.append("  → Assessment: Excellent. DTI below 36% threshold indicates strong repayment capacity.")
        elif dti < 50:
            reasoning_parts.append("  → Assessment: Good. DTI within acceptable range but monitor closely.")
        elif dti < 70:
            reasoning_parts.append("  → Assessment: Concerning. DTI above 50% suggests limited financial flexibility.")
        else:
            reasoning_parts.append("  → Assessment: Critical. DTI above 70% indicates severe debt burden.")

        reasoning_parts.append("")
        reasoning_parts.append(f"Credit Score Risk Level: {credit_risk.upper()}")
        if credit_risk == "low":
            reasoning_parts.append("  → Assessment: Strong credit profile with proven payment history.")
        elif credit_risk == "medium":
            reasoning_parts.append("  → Assessment: Acceptable credit profile with some concerns.")
        else:
            reasoning_parts.append("  → Assessment: Poor credit profile requiring careful consideration.")

        reasoning_parts.append("")
        reasoning_parts.append(f"Loan Amount Risk: {loan_risk.upper()}")
        if loan_risk == "low":
            reasoning_parts.append("  → Assessment: Loan amount is conservative and manageable.")
        elif loan_risk == "medium":
            reasoning_parts.append("  → Assessment: Loan amount is moderate with acceptable risk.")
        else:
            reasoning_parts.append("  → Assessment: Loan amount is aggressive and presents higher risk.")

        if anomalies:
            reasoning_parts.append("")
            reasoning_parts.append(f"Anomalies Detected: {len(anomalies)}")
            for anomaly in anomalies:
                reasoning_parts.append(f"  • [{anomaly.severity.upper()}] {anomaly.rule_name}: {anomaly.description}")

        return "\n".join(reasoning_parts)


def run_financial_risk_agent(
    applicant_id: int,
    loan_application_id: int,
    credit_score: int,
    income: float,
    loan_amount: float,
    existing_liabilities: List[dict],
) -> dict:
    """
    Run financial risk agent and return structured response.

    Args:
        applicant_id: The ID of the applicant
        loan_application_id: The ID of the loan application
        credit_score: Credit score from request (not database)
        income: Annual income from request (not database)
        loan_amount: Loan amount from request (not database)
        existing_liabilities: Liabilities from request (not database)

    Returns:
        Dictionary containing financial risk analysis
    """
    agent = FinancialRiskAgent()
    response = agent.analyze_financial_risk(
        applicant_id=applicant_id,
        loan_application_id=loan_application_id,
        credit_score=credit_score,
        income=income,
        loan_amount=loan_amount,
        existing_liabilities=existing_liabilities,
    )
    return response.model_dump()


if __name__ == "__main__":
    import sys

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )

    if len(sys.argv) < 3:
        print("Usage: python financial_risk_agent.py <applicant_id> <loan_application_id>")
        sys.exit(1)

    applicant_id = int(sys.argv[1])
    loan_application_id = int(sys.argv[2])
    result = run_financial_risk_agent(applicant_id, loan_application_id)
    print(json.dumps(result, indent=2, default=str))
