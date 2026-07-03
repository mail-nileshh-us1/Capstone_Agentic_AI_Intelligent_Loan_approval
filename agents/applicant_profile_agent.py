import json
import logging
from datetime import datetime, timedelta
from typing import Optional
from pydantic import BaseModel, Field
from anthropic import Anthropic

from mcp_servers.applicant_mcp import (
    get_applicant,
    get_credit_history,
    get_liabilities,
    get_loan_application,
)

logger = logging.getLogger(__name__)


class ApplicantProfileResponse(BaseModel):
    """Response model for applicant profile analysis."""
    income_stability_score: float = Field(
        ...,
        ge=0,
        le=100,
        description="Income stability score from 0 to 100"
    )
    employment_risk: str = Field(
        ...,
        description="Employment risk level: low, medium, or high"
    )
    credit_history_summary: str = Field(
        ...,
        description="Summary of credit history"
    )
    application_complete: bool = Field(
        ...,
        description="Whether application is complete"
    )


class ApplicantProfileAgent:
    """Agent for analyzing applicant profiles."""

    def __init__(self) -> None:
        self.client = Anthropic()
        self.model = "claude-opus-4-8"

    def analyze_applicant(
        self,
        applicant_id: int,
        age: int,
        income: float,
        employment_type: str,
    ) -> ApplicantProfileResponse:
        """
        Analyze applicant profile and return assessment.

        Args:
            applicant_id: The ID of the applicant to analyze
            age: Applicant age
            income: Annual income (from request, not database)
            employment_type: Employment type (from request, not database)

        Returns:
            ApplicantProfileResponse containing assessment results
        """
        try:
            logger.info(f"Starting applicant profile analysis for applicant_id: {applicant_id}")

            applicant_data = {
                "age": age,
                "annual_income": income,
                "employment_status": employment_type,
            }

            income_stability_score = self._calculate_income_stability_score_from_request(income, employment_type)
            employment_risk = self._assess_employment_risk_from_request(employment_type)
            credit_history_summary = "Profile analyzed from request parameters"
            application_complete = True

            response = ApplicantProfileResponse(
                income_stability_score=income_stability_score,
                employment_risk=employment_risk,
                credit_history_summary=credit_history_summary,
                application_complete=application_complete,
            )

            logger.info(f"Applicant profile analysis completed for applicant_id: {applicant_id}")
            return response

        except Exception as e:
            logger.error(f"Error analyzing applicant profile: {str(e)}")
            raise

    def _fetch_applicant_data(self, applicant_id: int) -> Optional[dict]:
        """
        Fetch applicant data from MCP server.

        Args:
            applicant_id: The ID of the applicant

        Returns:
            Dictionary containing applicant data or None if not found
        """
        try:
            applicant_json = get_applicant(applicant_id)
            applicant_data = json.loads(applicant_json)

            if "error" in applicant_data:
                logger.warning(f"Applicant not found: {applicant_data['error']}")
                return None

            return applicant_data

        except Exception as e:
            logger.error(f"Error fetching applicant data: {str(e)}")
            raise

    def _calculate_income_stability_score_from_request(self, income: float, employment_type: str) -> float:
        """
        Calculate income stability score from request parameters.

        Args:
            income: Annual income
            employment_type: Employment status

        Returns:
            Income stability score between 0 and 100
        """
        score = 0.0

        if employment_type == "employed":
            score += 60.0
        elif employment_type == "self_employed":
            score += 40.0
        elif employment_type == "unemployed":
            score += 0.0
        elif employment_type == "retired":
            score += 50.0

        if income >= 100000:
            score += 30.0
        elif income >= 75000:
            score += 25.0
        elif income >= 50000:
            score += 20.0
        elif income >= 30000:
            score += 10.0

        return min(100.0, score)

    def _calculate_income_stability_score(self, applicant_data: dict) -> float:
        """
        Calculate income stability score (0-100).

        Args:
            applicant_data: Dictionary containing applicant information

        Returns:
            Income stability score between 0 and 100
        """
        score = 0.0
        annual_income = applicant_data.get("annual_income")
        employment_status = applicant_data.get("employment_status")

        if not annual_income:
            return 0.0

        annual_income = float(annual_income)

        if employment_status == "employed":
            score += 60.0
        elif employment_status == "self_employed":
            score += 40.0
        elif employment_status == "unemployed":
            score += 0.0
        elif employment_status == "retired":
            score += 50.0

        if annual_income >= 100000:
            score += 30.0
        elif annual_income >= 75000:
            score += 25.0
        elif annual_income >= 50000:
            score += 20.0
        elif annual_income >= 30000:
            score += 10.0

        employer_name = applicant_data.get("employer_name")
        if employer_name and employment_status == "employed":
            score += 10.0

        return min(100.0, score)

    def _assess_employment_risk_from_request(self, employment_type: str) -> str:
        """
        Assess employment risk from request parameter.

        Args:
            employment_type: Employment status

        Returns:
            Employment risk level: low, medium, or high
        """
        if employment_type == "employed":
            return "low"
        elif employment_type == "self_employed":
            return "medium"
        elif employment_type == "retired":
            return "low"
        else:
            return "high"

    def _assess_employment_risk(self, applicant_data: dict) -> str:
        """
        Assess employment risk level.

        Args:
            applicant_data: Dictionary containing applicant information

        Returns:
            Risk level: "low", "medium", or "high"
        """
        employment_status = applicant_data.get("employment_status")

        risk_mapping = {
            "employed": "low",
            "self_employed": "medium",
            "unemployed": "high",
            "retired": "medium",
        }

        return risk_mapping.get(employment_status, "high")

    def _summarize_credit_history(self, applicant_id: int) -> str:
        """
        Summarize credit history for applicant.

        Args:
            applicant_id: The ID of the applicant

        Returns:
            Summary string of credit history
        """
        try:
            credit_history_json = get_credit_history(applicant_id)
            credit_data = json.loads(credit_history_json)

            if "error" in credit_data:
                return "No credit history available"

            histories = credit_data.get("credit_histories", [])

            if not histories:
                return "No credit history records found"

            latest = histories[0]
            credit_score = latest.get("credit_score")
            report_date = latest.get("report_date")
            inquiry_count = latest.get("inquiry_count", 0)
            accounts_count = latest.get("accounts_count", 0)
            delinquency_status = latest.get("delinquency_status", "None")

            score_assessment = "Excellent" if credit_score >= 750 else \
                              "Good" if credit_score >= 670 else \
                              "Fair" if credit_score >= 580 else \
                              "Poor"

            summary = (
                f"Latest credit score: {credit_score} ({score_assessment}). "
                f"Report date: {report_date}. "
                f"Active accounts: {accounts_count}. "
                f"Recent inquiries: {inquiry_count}. "
                f"Delinquency status: {delinquency_status}. "
                f"Total records: {credit_data.get('total_records', 0)}"
            )

            return summary

        except Exception as e:
            logger.warning(f"Error summarizing credit history: {str(e)}")
            return f"Error retrieving credit history: {str(e)}"

    def _check_application_completeness(self, applicant_data: dict) -> bool:
        """
        Check if application is complete.

        Args:
            applicant_data: Dictionary containing applicant information

        Returns:
            True if application is complete, False otherwise
        """
        required_fields = [
            "first_name",
            "last_name",
            "email",
            "date_of_birth",
            "annual_income",
            "employment_status",
        ]

        for field in required_fields:
            if not applicant_data.get(field):
                logger.info(f"Application incomplete: missing {field}")
                return False

        address_fields = ["street_address", "city", "state", "zip_code"]
        address_filled = sum(1 for field in address_fields if applicant_data.get(field))

        if address_filled < 3:
            logger.info("Application incomplete: insufficient address information")
            return False

        return True


def run_applicant_profile_agent(
    applicant_id: int,
    age: int,
    income: float,
    employment_type: str,
) -> dict:
    """
    Run applicant profile agent and return structured response.

    Args:
        applicant_id: The ID of the applicant to analyze
        age: Applicant age (from request)
        income: Annual income (from request)
        employment_type: Employment type (from request)

    Returns:
        Dictionary containing applicant profile analysis
    """
    agent = ApplicantProfileAgent()
    response = agent.analyze_applicant(
        applicant_id=applicant_id,
        age=age,
        income=income,
        employment_type=employment_type,
    )
    return response.model_dump()


if __name__ == "__main__":
    import sys

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )

    if len(sys.argv) < 2:
        print("Usage: python applicant_profile_agent.py <applicant_id>")
        sys.exit(1)

    applicant_id = int(sys.argv[1])
    result = run_applicant_profile_agent(applicant_id)
    print(json.dumps(result, indent=2))
