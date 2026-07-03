import logging
from datetime import datetime
from typing import Optional, Dict, Any

from langgraph.graph import StateGraph, END

from orchestrator.state import OrchestratorState, LoanInput, ErrorInfo
from agents.applicant_profile_agent import run_applicant_profile_agent
from agents.financial_risk_agent import run_financial_risk_agent
from agents.loan_decision_agent import run_loan_decision_agent
from agents.compliance_notification_agent import run_compliance_notification_agent

logger = logging.getLogger(__name__)


class LoanApprovalOrchestrator:
    """Orchestrator for loan approval workflow using LangGraph."""

    def __init__(self) -> None:
        self.graph = self._build_graph()

    def _build_graph(self):
        """
        Build the LangGraph workflow.

        Returns:
            Compiled graph for loan approval workflow
        """
        workflow = StateGraph(OrchestratorState)

        workflow.add_node("applicant_agent", self._run_applicant_agent)
        workflow.add_node("financial_risk_agent", self._run_financial_risk_agent)
        workflow.add_node("loan_decision_agent", self._run_loan_decision_agent)
        workflow.add_node("compliance_notification_agent", self._run_compliance_notification_agent)

        workflow.set_entry_point("applicant_agent")

        workflow.add_edge("applicant_agent", "financial_risk_agent")
        workflow.add_edge("financial_risk_agent", "loan_decision_agent")
        workflow.add_edge("loan_decision_agent", "compliance_notification_agent")
        workflow.add_edge("compliance_notification_agent", END)

        graph = workflow.compile()
        logger.info("LangGraph workflow compiled successfully")
        return graph

    def _run_applicant_agent(self, state: OrchestratorState) -> Dict[str, Any]:
        """
        Run applicant profile agent.

        Args:
            state: Current orchestrator state

        Returns:
            Updated state with profile result
        """
        try:
            logger.info("Starting applicant profile agent")
            loan_input = state["loan_input"]
            applicant_id = loan_input["applicant_id"]
            age = loan_input["age"]
            income = loan_input["income"]
            employment_type = loan_input["employment_type"]

            profile_result = run_applicant_profile_agent(
                applicant_id=applicant_id,
                age=age,
                income=income,
                employment_type=employment_type,
            )

            profile_result["timestamp"] = datetime.utcnow().isoformat()

            execution_trace = state.get("execution_trace", [])
            execution_trace.append({
                "step": "applicant_agent",
                "status": "completed",
                "timestamp": datetime.utcnow().isoformat(),
                "duration_ms": 0,
            })

            logger.info("Applicant profile agent completed successfully")

            return {
                "profile_result": profile_result,
                "execution_trace": execution_trace,
            }

        except Exception as e:
            logger.error(f"Error in applicant agent: {str(e)}", exc_info=True)
            error = ErrorInfo(
                step="applicant_agent",
                error_message=str(e),
                timestamp=datetime.utcnow().isoformat(),
                severity="high",
                traceback=str(e),
            )
            errors = state.get("errors", [])
            errors.append(error)

            execution_trace = state.get("execution_trace", [])
            execution_trace.append({
                "step": "applicant_agent",
                "status": "failed",
                "timestamp": datetime.utcnow().isoformat(),
                "error": str(e),
            })

            return {
                "errors": errors,
                "workflow_status": "failed",
                "execution_trace": execution_trace,
            }

    def _run_financial_risk_agent(self, state: OrchestratorState) -> Dict[str, Any]:
        """
        Run financial risk agent.

        Args:
            state: Current orchestrator state

        Returns:
            Updated state with risk result
        """
        try:
            logger.info("Starting financial risk agent")

            if state.get("workflow_status") == "failed":
                logger.warning("Skipping financial risk agent due to previous error")
                return {}

            loan_input = state["loan_input"]
            applicant_id = loan_input["applicant_id"]
            loan_application_id = loan_input["loan_application_id"]
            credit_score = loan_input["credit_score"]
            income = loan_input["income"]
            loan_amount = loan_input["loan_amount"]
            existing_liabilities = loan_input["existing_liabilities"]

            risk_result = run_financial_risk_agent(
                applicant_id=applicant_id,
                loan_application_id=loan_application_id,
                credit_score=credit_score,
                income=income,
                loan_amount=loan_amount,
                existing_liabilities=existing_liabilities,
            )

            risk_result["timestamp"] = datetime.utcnow().isoformat()

            execution_trace = state.get("execution_trace", [])
            execution_trace.append({
                "step": "financial_risk_agent",
                "status": "completed",
                "timestamp": datetime.utcnow().isoformat(),
                "risk_level": risk_result.get("overall_risk_level"),
            })

            logger.info("Financial risk agent completed successfully")

            return {
                "risk_result": risk_result,
                "execution_trace": execution_trace,
            }

        except Exception as e:
            logger.error(f"Error in financial risk agent: {str(e)}", exc_info=True)
            error = ErrorInfo(
                step="financial_risk_agent",
                error_message=str(e),
                timestamp=datetime.utcnow().isoformat(),
                severity="high",
                traceback=str(e),
            )
            errors = state.get("errors", [])
            errors.append(error)

            execution_trace = state.get("execution_trace", [])
            execution_trace.append({
                "step": "financial_risk_agent",
                "status": "failed",
                "timestamp": datetime.utcnow().isoformat(),
                "error": str(e),
            })

            return {
                "errors": errors,
                "workflow_status": "failed",
                "execution_trace": execution_trace,
            }

    def _run_loan_decision_agent(self, state: OrchestratorState) -> Dict[str, Any]:
        """
        Run loan decision agent.

        Args:
            state: Current orchestrator state

        Returns:
            Updated state with decision result
        """
        try:
            logger.info("Starting loan decision agent")

            if state.get("workflow_status") == "failed":
                logger.warning("Skipping loan decision agent due to previous error")
                return {}

            profile_result = state.get("profile_result", {})
            risk_result = state.get("risk_result", {})

            if not profile_result or not risk_result:
                raise ValueError("Missing profile or risk results")

            decision_result = run_loan_decision_agent(profile_result, risk_result)

            decision_result["timestamp"] = datetime.utcnow().isoformat()

            execution_trace = state.get("execution_trace", [])
            execution_trace.append({
                "step": "loan_decision_agent",
                "status": "completed",
                "timestamp": datetime.utcnow().isoformat(),
                "classification": decision_result.get("classification"),
                "risk_score": decision_result.get("risk_score"),
            })

            logger.info(f"Loan decision agent completed: {decision_result.get('classification')}")

            return {
                "decision_result": decision_result,
                "execution_trace": execution_trace,
            }

        except Exception as e:
            logger.error(f"Error in loan decision agent: {str(e)}", exc_info=True)
            error = ErrorInfo(
                step="loan_decision_agent",
                error_message=str(e),
                timestamp=datetime.utcnow().isoformat(),
                severity="high",
                traceback=str(e),
            )
            errors = state.get("errors", [])
            errors.append(error)

            execution_trace = state.get("execution_trace", [])
            execution_trace.append({
                "step": "loan_decision_agent",
                "status": "failed",
                "timestamp": datetime.utcnow().isoformat(),
                "error": str(e),
            })

            return {
                "errors": errors,
                "workflow_status": "failed",
                "execution_trace": execution_trace,
            }

    def _run_compliance_notification_agent(self, state: OrchestratorState) -> Dict[str, Any]:
        """
        Run compliance notification agent.

        Args:
            state: Current orchestrator state

        Returns:
            Updated state with notification result
        """
        try:
            logger.info("Starting compliance notification agent")

            if state.get("workflow_status") == "failed":
                logger.warning("Skipping compliance notification agent due to previous error")
                return {}

            decision_result = state.get("decision_result", {})

            if not decision_result:
                raise ValueError("Missing decision result")

            notification_result = run_compliance_notification_agent(decision_result)

            execution_trace = state.get("execution_trace", [])
            execution_trace.append({
                "step": "compliance_notification_agent",
                "status": "completed",
                "timestamp": datetime.utcnow().isoformat(),
                "case_id": notification_result.get("case_id"),
                "notification_status": notification_result.get("notification_status"),
            })

            workflow_status = "completed"
            if state.get("errors"):
                workflow_status = "completed_with_errors"

            logger.info(f"Compliance notification agent completed: case_id={notification_result.get('case_id')}")

            return {
                "notification_result": notification_result,
                "workflow_status": workflow_status,
                "workflow_end_time": datetime.utcnow().isoformat(),
                "execution_trace": execution_trace,
            }

        except Exception as e:
            logger.error(f"Error in compliance notification agent: {str(e)}", exc_info=True)
            error = ErrorInfo(
                step="compliance_notification_agent",
                error_message=str(e),
                timestamp=datetime.utcnow().isoformat(),
                severity="high",
                traceback=str(e),
            )
            errors = state.get("errors", [])
            errors.append(error)

            execution_trace = state.get("execution_trace", [])
            execution_trace.append({
                "step": "compliance_notification_agent",
                "status": "failed",
                "timestamp": datetime.utcnow().isoformat(),
                "error": str(e),
            })

            return {
                "errors": errors,
                "workflow_status": "failed",
                "workflow_end_time": datetime.utcnow().isoformat(),
                "execution_trace": execution_trace,
            }

    def process(
        self,
        applicant_id: int,
        loan_application_id: int,
        age: int,
        income: float,
        employment_type: str,
        credit_score: int,
        loan_amount: float,
        tenure_months: int,
        existing_liabilities: list,
        location: str,
    ) -> OrchestratorState:
        """
        Execute loan approval workflow.

        Args:
            applicant_id: ID of the applicant
            loan_application_id: ID of the loan application
            age: Applicant age
            income: Annual income
            employment_type: Employment status
            credit_score: Credit score
            loan_amount: Requested loan amount
            tenure_months: Loan tenure in months
            existing_liabilities: List of existing liabilities
            location: Applicant location

        Returns:
            Final orchestrator state
        """
        logger.info(
            f"Starting loan approval workflow: applicant_id={applicant_id}, "
            f"loan_application_id={loan_application_id}, "
            f"credit_score={credit_score}, income={income}"
        )

        initial_state: OrchestratorState = {
            "loan_input": {
                "applicant_id": applicant_id,
                "loan_application_id": loan_application_id,
                "timestamp": datetime.utcnow().isoformat(),
                "age": age,
                "income": income,
                "employment_type": employment_type,
                "credit_score": credit_score,
                "loan_amount": loan_amount,
                "tenure_months": tenure_months,
                "existing_liabilities": existing_liabilities,
                "location": location,
            },
            "profile_result": None,
            "risk_result": None,
            "decision_result": None,
            "notification_result": None,
            "errors": [],
            "workflow_status": "in_progress",
            "workflow_start_time": datetime.utcnow().isoformat(),
            "workflow_end_time": None,
            "execution_trace": [],
        }

        try:
            final_state = self.graph.invoke(initial_state)
            logger.info(f"Loan approval workflow completed: status={final_state.get('workflow_status')}")
            return final_state
        except Exception as e:
            logger.error(f"Workflow execution failed: {str(e)}", exc_info=True)
            initial_state["workflow_status"] = "failed"
            initial_state["workflow_end_time"] = datetime.utcnow().isoformat()
            initial_state["errors"].append(
                ErrorInfo(
                    step="workflow",
                    error_message=str(e),
                    timestamp=datetime.utcnow().isoformat(),
                    severity="critical",
                    traceback=str(e),
                )
            )
            return initial_state


def create_orchestrator() -> LoanApprovalOrchestrator:
    """
    Factory function to create and return orchestrator instance.

    Returns:
        LoanApprovalOrchestrator instance
    """
    return LoanApprovalOrchestrator()
