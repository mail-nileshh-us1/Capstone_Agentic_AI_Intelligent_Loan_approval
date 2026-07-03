import logging
from typing import Dict, Optional
from anthropic import Anthropic

logger = logging.getLogger(__name__)


class ClaudeService:
    """Service for Claude AI interactions."""

    def __init__(self, api_key: Optional[str] = None) -> None:
        self.client = Anthropic(api_key=api_key)
        self.model = "claude-sonnet-4-6"

    def generate_explanation(
        self,
        applicant_output: Dict,
        risk_output: Dict,
        decision_output: Dict,
    ) -> str:
        """
        Generate a readable business explanation for loan decision.

        Args:
            applicant_output: Output from applicant profile agent
            risk_output: Output from financial risk agent
            decision_output: Output from loan decision agent

        Returns:
            Business explanation under 150 words
        """
        try:
            prompt = self._build_explanation_prompt(
                applicant_output,
                risk_output,
                decision_output,
            )

            logger.info("Generating explanation with Claude")

            message = self.client.messages.create(
                model=self.model,
                max_tokens=300,
                messages=[
                    {
                        "role": "user",
                        "content": prompt,
                    }
                ],
            )

            explanation = message.content[0].text.strip()

            word_count = len(explanation.split())
            if word_count > 150:
                logger.warning(
                    f"Explanation exceeds 150 words: {word_count} words. Truncating."
                )
                words = explanation.split()
                explanation = " ".join(words[:150]) + "..."

            logger.info(f"Explanation generated successfully: {word_count} words")
            return explanation

        except Exception as e:
            logger.error(f"Error generating explanation: {str(e)}")
            raise

    def _build_explanation_prompt(
        self,
        applicant_output: Dict,
        risk_output: Dict,
        decision_output: Dict,
    ) -> str:
        """
        Build prompt for Claude to generate explanation.

        Args:
            applicant_output: Output from applicant profile agent
            risk_output: Output from financial risk agent
            decision_output: Output from loan decision agent

        Returns:
            Formatted prompt string
        """
        income_stability = applicant_output.get("income_stability_score", 0)
        employment_risk = applicant_output.get("employment_risk", "unknown")
        application_complete = applicant_output.get("application_complete", False)
        credit_summary = applicant_output.get("credit_history_summary", "N/A")

        dti = risk_output.get("debt_to_income_ratio", 0)
        credit_risk = risk_output.get("credit_score_risk_level", "unknown")
        loan_risk = risk_output.get("loan_amount_risk", "unknown")
        anomalies = risk_output.get("anomalies_detected", [])
        overall_risk = risk_output.get("overall_risk_level", "unknown")

        classification = decision_output.get("classification", "REVIEW")
        risk_score = decision_output.get("risk_score", 0)
        confidence_level = decision_output.get("confidence_level", 0)

        prompt = f"""Generate a concise, professional business explanation for a loan decision.
Keep it under 150 words. Focus on key factors that led to the decision.

APPLICANT PROFILE:
- Income Stability Score: {income_stability}/100
- Employment Risk: {employment_risk}
- Application Complete: {application_complete}
- Credit Summary: {credit_summary[:100]}

FINANCIAL RISK ANALYSIS:
- Debt-to-Income Ratio: {dti:.2f}%
- Credit Score Risk: {credit_risk}
- Loan Amount Risk: {loan_risk}
- Overall Risk Level: {overall_risk}
- Anomalies Detected: {len(anomalies)}

LOAN DECISION:
- Classification: {classification}
- Risk Score: {risk_score:.2f}
- Confidence Level: {confidence_level:.2f}%

Write a professional business explanation of why this loan was {classification.lower()}.
Start with the decision, then explain the 2-3 most important factors. Be objective and factual.
Keep it under 150 words."""

        return prompt


def generate_explanation(
    applicant_output: Dict,
    risk_output: Dict,
    decision_output: Dict,
    api_key: Optional[str] = None,
) -> str:
    """
    Standalone function to generate explanation using Claude.

    Args:
        applicant_output: Output from applicant profile agent
        risk_output: Output from financial risk agent
        decision_output: Output from loan decision agent
        api_key: Optional Anthropic API key

    Returns:
        Business explanation under 150 words
    """
    service = ClaudeService(api_key=api_key)
    return service.generate_explanation(applicant_output, risk_output, decision_output)


if __name__ == "__main__":
    import json

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )

    applicant_output = {
        "income_stability_score": 75.0,
        "employment_risk": "low",
        "application_complete": True,
        "credit_history_summary": "Latest credit score: 720 (Good). Report date: 2024-06-01.",
    }

    risk_output = {
        "debt_to_income_ratio": 35.5,
        "credit_score_risk_level": "medium",
        "loan_amount_risk": "low",
        "anomalies_detected": [],
        "overall_risk_level": "low",
    }

    decision_output = {
        "classification": "APPROVE",
        "risk_score": 35.0,
        "confidence_level": 85.0,
    }

    explanation = generate_explanation(applicant_output, risk_output, decision_output)
    print("GENERATED EXPLANATION:")
    print("-" * 80)
    print(explanation)
    print("-" * 80)
    print(f"Word count: {len(explanation.split())}")
