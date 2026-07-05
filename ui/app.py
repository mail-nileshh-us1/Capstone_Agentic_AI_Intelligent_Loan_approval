import streamlit as st
import requests
import json
from typing import Optional, Dict, List
from datetime import datetime
import pandas as pd

st.set_page_config(
    page_title="Intelligent Loan Approval System",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
    <style>
    .main {
        padding: 2rem;
    }
    .stMetric {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
    }
    </style>
    """, unsafe_allow_html=True)

API_BASE_URL = "http://localhost:8000"


def get_applicants_from_api() -> List[Dict]:
    """Load all applicants from API."""
    try:
        response = requests.get(f"{API_BASE_URL}/applicants?limit=1000", timeout=10)
        if response.status_code == 200:
            data = response.json()
            return data.get("applicants", [])
        else:
            st.error(f"Failed to load applicants: {response.status_code}")
            return []
    except Exception as e:
        st.error(f"Error connecting to API: {str(e)}")
        return []


def get_applicant_details_from_api(applicant_id: int) -> Optional[Dict]:
    """Get applicant details from API."""
    try:
        response = requests.get(f"{API_BASE_URL}/applicants/{applicant_id}", timeout=10)
        if response.status_code == 200:
            return response.json()
        else:
            return None
    except Exception as e:
        st.error(f"Error fetching applicant details: {str(e)}")
        return None


def build_liabilities_list(liabilities_df: Optional[pd.DataFrame]) -> List[Dict]:
    """Convert liabilities dataframe to list of dictionaries."""
    if liabilities_df is None or liabilities_df.empty:
        return []

    liabilities = []
    for _, row in liabilities_df.iterrows():
        liability = {
            "type": row.get("Type", ""),
            "balance": float(row.get("Balance", 0)) if row.get("Balance") else 0,
            "monthly_payment": float(row.get("Monthly Payment", 0)) if row.get("Monthly Payment") else 0,
        }
        if liability["type"]:
            liabilities.append(liability)

    return liabilities


def call_loan_evaluation_api(payload: Dict) -> Optional[Dict]:
    """Call the loan evaluation API."""
    try:
        response = requests.post(
            f"{API_BASE_URL}/loan/evaluate",
            json=payload,
            timeout=60,
        )

        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"API Error: {response.status_code} - {response.text}")
            return None

    except requests.exceptions.ConnectionError:
        st.error(f"Unable to connect to API at {API_BASE_URL}")
        return None
    except requests.exceptions.Timeout:
        st.error("API request timed out. Please try again.")
        return None
    except Exception as e:
        st.error(f"Error calling API: {str(e)}")
        return None


def display_decision_result(result: Dict) -> None:
    """Display loan decision result."""
    st.subheader("📋 Loan Decision Result")

    decision = result.get("decision", {})
    classification = decision.get("classification", "UNKNOWN")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        if classification == "APPROVE":
            st.metric("Decision", "✅ APPROVE", delta="Low Risk")
        elif classification == "REJECT":
            st.metric("Decision", "❌ REJECT", delta="High Risk")
        else:
            st.metric("Decision", "⚠️ REVIEW", delta="Manual Required")

    with col2:
        risk_score = decision.get("risk_score", 0)
        st.metric("Risk Score", f"{risk_score}/100")

    with col3:
        confidence = decision.get("confidence_level", 0)
        st.metric("Confidence", f"{confidence}%")

    with col4:
        explanation = decision.get("explanation", "No explanation available")
        st.metric("Recommendation", explanation[:20] + "..." if len(explanation) > 20 else explanation)

    st.markdown("---")

    if explanation:
        st.info(f"📝 Full Explanation: {explanation}")


def display_profile_analysis(result: Dict) -> None:
    """Display profile analysis."""
    st.subheader("👤 Applicant Profile Analysis")

    profile = result.get("profile_result", {})

    col1, col2 = st.columns(2)

    with col1:
        income_score = profile.get("income_stability_score", 0)
        st.metric("Income Stability", f"{income_score}/100")

    with col2:
        employment_risk = profile.get("employment_risk", "N/A")
        st.metric("Employment Risk", employment_risk.upper())

    credit_summary = profile.get("credit_history_summary", "No data")
    st.markdown(f"**Credit History:** {credit_summary}")

    app_complete = profile.get("application_complete", False)
    st.metric("Application Complete", "✓ Yes" if app_complete else "✗ No")


def display_financial_risk(result: Dict) -> None:
    """Display financial risk analysis."""
    st.subheader("💰 Financial Risk Analysis")

    risk = result.get("risk_assessment", {})

    col1, col2, col3 = st.columns(3)

    with col1:
        dti = risk.get("debt_to_income_ratio", 0)
        st.metric("DTI Ratio", f"{dti:.2%}")

    with col2:
        credit_risk = risk.get("credit_risk_level", "N/A")
        st.metric("Credit Risk", credit_risk.upper())

    with col3:
        overall_risk = risk.get("overall_risk_level", "N/A")
        st.metric("Overall Risk", overall_risk.upper())

    anomalies = risk.get("anomalies_detected", [])
    if anomalies:
        st.markdown("**Anomalies Detected:**")
        for anomaly in anomalies:
            severity = anomaly.get("severity", "unknown").upper()
            rule_name = anomaly.get("rule_name", "Unknown")
            description = anomaly.get("description", "")
            st.warning(f"[{severity}] {rule_name}: {description}")
    else:
        st.success("No anomalies detected ✓")


def display_compliance(result: Dict) -> None:
    """Display compliance information."""
    st.subheader("✅ Compliance & Notifications")

    compliance = result.get("compliance", {})

    col1, col2 = st.columns(2)

    with col1:
        case_id = compliance.get("case_id", "N/A")
        st.metric("Case ID", case_id)

    with col2:
        notification_status = compliance.get("notification_status", "N/A")
        st.metric("Notification Status", notification_status.upper())

    actions = compliance.get("actions_taken", [])
    if actions:
        st.markdown("**Actions Taken:**")
        for action in actions:
            status = action.get("status", "unknown")
            action_type = action.get("action_type", "unknown")
            description = action.get("description", "")

            if status == "COMPLETED":
                st.success(f"✓ [{action_type}] {description}")
            elif status == "PENDING":
                st.warning(f"⏳ [{action_type}] {description}")
            else:
                st.info(f"ℹ [{action_type}] {description}")


def main() -> None:
    """Main Streamlit application."""
    st.title("💰 Intelligent Loan Approval System")
    st.markdown("AI-powered loan evaluation with intelligent risk assessment")

    tabs = st.tabs(["Evaluate Loan", "About", "Help"])

    with tabs[0]:
        st.header("New Loan Application Entry")
        st.markdown("Enter details for a new loan application. A new applicant record will be created automatically.")

        # Initialize session state for form fields
        if 'form_age' not in st.session_state:
            st.session_state.form_age = 35
            st.session_state.form_income = 75000.0
            st.session_state.form_employment = 'employed'
            st.session_state.form_credit = 650
            st.session_state.form_loan = 30000.0
            st.session_state.form_tenure = 60
            st.session_state.form_location = "New York, NY"
            st.session_state.created_applicant_id = None
            st.session_state.last_result = None

        st.markdown("---")

        with st.form("loan_form", clear_on_submit=False):
            col1, col2, col3 = st.columns(3)

            with col1:
                age_display = st.number_input(
                    "Age",
                    min_value=18,
                    max_value=100,
                    value=st.session_state.get('form_age', 35),
                    help="Applicant age (18-100)",
                    key="age_input",
                )
                income_display = st.number_input(
                    "Annual Income ($)",
                    min_value=1000.0,
                    value=st.session_state.get('form_income', 75000.0),
                    step=1000.0,
                    help="Annual income in USD",
                    key="income_input",
                )

            with col2:
                employment_type_display = st.selectbox(
                    "Employment Type",
                    options=["employed", "self_employed", "unemployed", "retired"],
                    index=["employed", "self_employed", "unemployed", "retired"].index(st.session_state.get('form_employment', 'employed')),
                    help="Type of employment",
                    key="employment_input",
                )
                credit_score_display = st.number_input(
                    "Credit Score",
                    min_value=300,
                    max_value=850,
                    value=st.session_state.get('form_credit', 650),
                    help="Credit score (300-850)",
                    key="credit_input",
                )

                loan_amount = st.number_input(
                    "Loan Amount ($)",
                    min_value=100.0,
                    value=st.session_state.get('form_loan', 30000.0),
                    step=1000.0,
                    help="Requested loan amount in USD",
                    key="loan_input",
                )

            with col3:
                tenure_months = st.number_input(
                    "Loan Tenure (Months)",
                    min_value=1,
                    max_value=600,
                    value=st.session_state.get('form_tenure', 60),
                    help="Loan tenure in months (1-600)",
                    key="tenure_input",
                )
                location_display = st.text_input(
                    "Location (City, State)",
                    value=st.session_state.get('form_location', "New York, NY"),
                    help="Applicant's location",
                    key="location_input",
                )

            st.markdown("---")
            st.subheader("Existing Liabilities (Optional)")

            liabilities_list = [{
                "Type": "credit_card",
                "Balance": 0.0,
                "Monthly Payment": 0.0,
            }]

            liabilities_data = st.data_editor(
                data=pd.DataFrame(liabilities_list),
                num_rows="dynamic",
                use_container_width=True,
                key="liabilities_editor",
            )

            st.markdown("---")

            col1, col2, col3 = st.columns([1, 1, 2])

            with col1:
                submit_button = st.form_submit_button(
                    "🔍 Create & Evaluate",
                    use_container_width=True,
                )

            with col2:
                reset_button = st.form_submit_button(
                    "🔄 Clear Form",
                    use_container_width=True,
                )

        if reset_button:
            st.session_state.form_age = 35
            st.session_state.form_income = 75000.0
            st.session_state.form_employment = 'employed'
            st.session_state.form_credit = 650
            st.session_state.form_loan = 30000.0
            st.session_state.form_tenure = 60
            st.session_state.form_location = "New York, NY"
            st.rerun()

        if submit_button:
            with st.spinner("Creating applicant and evaluating application..."):
                liabilities = build_liabilities_list(liabilities_data)

                # Step 1: Create new applicant
                create_payload = {
                    "age": int(age_display),
                    "income": float(income_display),
                    "employment_type": employment_type_display,
                    "credit_score": int(credit_score_display),
                    "loan_amount": float(loan_amount),
                    "tenure_months": int(tenure_months),
                    "existing_liabilities": liabilities,
                    "location": location_display,
                }

                try:
                    response = requests.post(
                        f"{API_BASE_URL}/applicants/create",
                        json=create_payload,
                        timeout=30,
                    )

                    if response.status_code != 200:
                        st.error(f"Failed to create applicant: {response.status_code} - {response.text}")
                    else:
                        create_result = response.json()
                        new_applicant_id = create_result.get("applicant_id")

                        if not new_applicant_id:
                            st.error("Failed to get applicant ID from creation response")
                        else:
                            # Step 2: Evaluate the newly created applicant
                            eval_payload = {
                                "applicant_id": new_applicant_id,
                                "age": int(age_display),
                                "income": float(income_display),
                                "employment_type": employment_type_display,
                                "credit_score": int(credit_score_display),
                                "loan_amount": float(loan_amount),
                                "tenure_months": int(tenure_months),
                                "existing_liabilities": liabilities,
                                "location": location_display,
                            }

                            result = call_loan_evaluation_api(eval_payload)

                            if result:
                                st.session_state.created_applicant_id = new_applicant_id
                                st.session_state.last_result = result

                                st.success(f"✅ New Application Created, Applicant ID: {new_applicant_id}")

                                display_decision_result(result)

                                col1, col2 = st.columns(2)
                                with col1:
                                    display_profile_analysis(result)
                                with col2:
                                    display_financial_risk(result)

                                display_compliance(result)

                except requests.exceptions.RequestException as e:
                    st.error(f"Error: {str(e)}")

    with tabs[1]:
        st.header("About This System")
        st.markdown("""
        The Intelligent Loan Approval System uses AI-powered agents to evaluate loan applications.

        **Key Features:**
        - 📊 Multi-agent AI orchestration
        - 🎯 Automated loan decisions
        - 📈 Risk assessment and scoring
        - ✅ Compliance tracking
        - 📋 Explainable decisions

        **Architecture:**
        - Streamlit UI (this application)
        - FastAPI REST API
        - LangGraph Orchestration
        - 4 Specialized Agents
        - MySQL Database
        """)

    with tabs[2]:
        st.header("Help & Instructions")
        st.markdown("""
        **How to Use:**
        1. Select an applicant from the dropdown
        2. Review or modify their information
        3. Click "🔍 Evaluate Loan"
        4. Review the decision and risk assessment

        **Expected Outcomes:**
        - ✅ APPROVE: Low-risk applications
        - ❌ REJECT: High-risk applications
        - ⚠️ REVIEW: Borderline cases requiring manual review

        **Contact:**
        For issues or questions, contact the development team.
        """)


if __name__ == "__main__":
    main()
