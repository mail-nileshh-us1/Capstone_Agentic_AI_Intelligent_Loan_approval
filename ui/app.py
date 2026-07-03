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
        st.header("Loan Evaluation Form")

        # Load applicants from API
        applicants = get_applicants_from_api()
        if not applicants:
            st.error("Could not load applicants from database. Please ensure the API is running at http://localhost:8000")
            st.stop()

        # Create list of applicant IDs for dropdown
        applicant_ids = [str(app['id']) for app in applicants]

        # Initialize session state for caching applicant data
        if 'current_applicant_id' not in st.session_state:
            st.session_state.current_applicant_id = None
            st.session_state.cached_applicant_data = None

        # Select Applicant dropdown OUTSIDE form (prevents rerun on field changes)
        selected_applicant_id = st.selectbox(
            "Select Applicant ID",
            options=applicant_ids,
            help="Choose an applicant from the database (1000 available)",
            key="applicant_selector_main",
        )
        applicant_id = int(selected_applicant_id)

        # Only fetch applicant data if it's a new selection
        if applicant_id != st.session_state.current_applicant_id:
            st.session_state.current_applicant_id = applicant_id
            st.session_state.cached_applicant_data = get_applicant_details_from_api(applicant_id)

        # Use cached data
        applicant_data = st.session_state.cached_applicant_data

        if applicant_data:
            age = applicant_data.get('age', 35)
            income = applicant_data.get('income', 150000.0)
            employment_type = applicant_data.get('employment', 'employed')
            credit_score = applicant_data.get('credit_score', 720)
            location = f"{applicant_data.get('city', 'New York')}, {applicant_data.get('state', 'NY')}"
            api_liabilities = applicant_data.get('liabilities', [])
            default_loan = (income / 12) * 2
        else:
            age = 35
            income = 150000.0
            employment_type = 'employed'
            credit_score = 720
            location = "New York, NY"
            api_liabilities = []
            default_loan = 40000.0

        st.markdown("---")

        # Initialize form values in session state only on applicant change
        if st.session_state.current_applicant_id != applicant_id:
            st.session_state.form_age = age
            st.session_state.form_income = income
            st.session_state.form_employment = employment_type
            st.session_state.form_credit = credit_score
            st.session_state.form_loan = default_loan
            st.session_state.form_tenure = 60
            st.session_state.form_location = location

        with st.form("loan_form", clear_on_submit=False):
            col1, col2, col3 = st.columns(3)

            with col1:
                age_display = st.number_input(
                    "Age",
                    min_value=18,
                    max_value=100,
                    value=st.session_state.get('form_age', age),
                    help="Applicant age (18-100)",
                )
                income_display = st.number_input(
                    "Annual Income ($)",
                    min_value=1000.0,
                    value=st.session_state.get('form_income', income),
                    step=1000.0,
                    help="Annual income in USD",
                )

            with col2:
                employment_type_display = st.selectbox(
                    "Employment Type",
                    options=["employed", "self_employed", "unemployed", "retired"],
                    index=["employed", "self_employed", "unemployed", "retired"].index(st.session_state.get('form_employment', employment_type)) if st.session_state.get('form_employment', employment_type) in ["employed", "self_employed", "unemployed", "retired"] else 0,
                    help="Type of employment",
                )
                # Credit Score input - persists user changes
                credit_score_display = st.number_input(
                    "Credit Score",
                    min_value=300,
                    max_value=850,
                    value=st.session_state.get('form_credit', credit_score),
                    help="Credit score (300-850) - CHANGE THIS TO SEE DIFFERENT DECISIONS",
                )

                loan_amount = st.number_input(
                    "Loan Amount ($)",
                    min_value=100.0,
                    value=st.session_state.get('form_loan', default_loan),
                    step=1000.0,
                    help="Requested loan amount in USD",
                )

            with col3:
                tenure_months = st.number_input(
                    "Loan Tenure (Months)",
                    min_value=1,
                    max_value=600,
                    value=st.session_state.get('form_tenure', 60),
                    help="Loan tenure in months (1-600)",
                )
                location_display = st.text_input(
                    "Location",
                    value=st.session_state.get('form_location', location),
                    help="Applicant's location",
                )

            st.markdown("---")
            st.subheader("Existing Liabilities")

            liabilities_list = []
            if api_liabilities:
                for liability in api_liabilities:
                    liabilities_list.append({
                        "Type": liability.get('type', 'credit_card'),
                        "Balance": liability.get('balance', 5000.0),
                        "Monthly Payment": liability.get('monthly_payment', 250.0),
                    })

            if not liabilities_list:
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
                    "🔍 Evaluate Loan",
                    use_container_width=True,
                )

            with col2:
                reset_button = st.form_submit_button(
                    "🔄 Reset",
                    use_container_width=True,
                )

        if submit_button:
            with st.spinner("Evaluating loan application..."):
                liabilities = build_liabilities_list(liabilities_data)

                payload = {
                    "applicant_id": int(applicant_id),
                    "age": int(age_display),
                    "income": float(income_display),
                    "employment_type": employment_type_display,
                    "credit_score": int(credit_score_display),
                    "loan_amount": float(loan_amount),
                    "tenure_months": int(tenure_months),
                    "existing_liabilities": liabilities,
                    "location": location_display,
                }

                result = call_loan_evaluation_api(payload)

                if result:
                    st.success("✅ Loan evaluation completed successfully!")

                    display_decision_result(result)

                    col1, col2 = st.columns(2)
                    with col1:
                        display_profile_analysis(result)
                    with col2:
                        display_financial_risk(result)

                    display_compliance(result)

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
