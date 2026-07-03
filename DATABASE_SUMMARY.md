# Database Summary Report

## Overview

The Loan Approval System uses two MySQL databases:
1. **ApplicantDB** - Stores applicant profiles, credit history, liabilities, and loan applications
2. **RiskRulesDB** - Stores risk assessment rules and audit trails

---

## ApplicantDB Schema

### Tables and Record Counts

| Table | Count | Purpose |
|-------|-------|---------|
| applicants | 10 | Applicant profile information |
| credit_history | 10 | Credit score history (1 per applicant) |
| liabilities | 0 | Existing loans/debts (if any) |
| loan_applications | 10 | Loan applications (1 per applicant) |

### 1. Applicants Table

**10 Applicants with varying income levels:**

| ID | Name | Income | Employment |
|----|------|--------|------------|
| 1 | User1 Test1 | $60,000 | employed |
| 2 | User2 Test2 | $70,000 | employed |
| 3 | User3 Test3 | $80,000 | employed |
| 4 | User4 Test4 | $90,000 | employed |
| 5 | User5 Test5 | $100,000 | employed |
| 6 | User6 Test6 | $110,000 | employed |
| 7 | User7 Test7 | $120,000 | employed |
| 8 | User8 Test8 | $130,000 | employed |
| 9 | User9 Test9 | $140,000 | employed |
| 10 | User10 Test10 | $150,000 | employed |

**Columns:**
- applicant_id (PK)
- first_name, last_name, email, phone
- date_of_birth, street_address, city, state, zip_code, country
- annual_income
- employment_status (employed, self_employed, unemployed, retired)
- employer_name, job_title
- created_at, updated_at, created_by, updated_by

### 2. Credit History Table

**10 Records - One per applicant with credit scores:**

| ID | Applicant | Score | Date | Status |
|----|-----------|-------|------|--------|
| 1 | 1 | 743 | 2024-07-01 | current |
| 2 | 2 | 783 | 2024-07-01 | current |
| 3 | 3 | 783 | 2024-07-01 | current |
| 4 | 4 | 708 | 2024-07-01 | current |
| 5 | 5 | 737 | 2024-07-01 | current |
| 6 | 6 | 721 | 2024-07-01 | current |
| 7 | 7 | 748 | 2024-07-01 | current |
| 8 | 8 | 793 | 2024-07-01 | current |
| 9 | 9 | 713 | 2024-07-01 | current |
| 10 | 10 | 786 | 2024-07-01 | current |

**Credit Score Statistics:**
- Minimum: 708
- Maximum: 793
- Average: 751.5

**Columns:**
- credit_history_id (PK)
- applicant_id (FK)
- credit_score (300-850 range)
- report_date
- credit_bureau (Equifax, Experian, TransUnion)
- inquiry_count, accounts_count
- delinquency_status (None, 30 days, 60 days, 90+ days)

### 3. Liabilities Table

**Status: 0 Records (No liabilities entered)**

Liabilities represent existing loans or debts:
- Credit cards
- Auto loans
- Mortgages
- Personal loans
- Student loans
- Other debts

**Columns:**
- liability_id (PK)
- applicant_id (FK)
- liability_type
- creditor_name, current_balance, monthly_payment
- interest_rate, status (active, closed, paid_off, delinquent)
- opened_date

### 4. Loan Applications Table

**10 Records - One application per applicant:**

| ID | Applicant | Amount | Months | Status |
|----|-----------|--------|--------|--------|
| 1 | 1 | $55,000 | 60 | submitted |
| 2 | 2 | $60,000 | 60 | submitted |
| 3 | 3 | $65,000 | 60 | submitted |
| 4 | 4 | $70,000 | 60 | submitted |
| 5 | 5 | $75,000 | 60 | submitted |
| 6 | 6 | $80,000 | 60 | submitted |
| 7 | 7 | $85,000 | 60 | submitted |
| 8 | 8 | $90,000 | 60 | submitted |
| 9 | 9 | $95,000 | 60 | submitted |
| 10 | 10 | $100,000 | 60 | submitted |

**Total Loan Amount: $775,000**

**Columns:**
- loan_application_id (PK)
- applicant_id (FK)
- application_date, loan_amount, loan_term_months
- loan_type (personal, auto, home, etc.)
- requested_rate, approved_amount, approved_rate
- status (submitted, pending, approved, rejected, funded)
- rejection_reason, approved_date, funding_date

---

## RiskRulesDB Schema

### Tables and Record Counts

| Table | Count | Purpose |
|-------|-------|---------|
| credit_score_rules | 0 | Credit score risk thresholds |
| dti_rules | 0 | Debt-to-income ratio rules |
| loan_amount_rules | 0 | Loan amount validation rules |
| anomaly_rules | 0 | Anomaly detection rules |
| risk_assessment_audit | N/A | Audit trail |

**Note**: Rule tables are empty - they need to be populated with risk assessment rules.

### Risk Rules Table Structures

#### Credit Score Rules
- rule_id (PK)
- min_score, max_score
- risk_level (low, medium, high, critical)
- approval_recommendation (approve, review, reject)
- interest_rate_adjustment

#### DTI Rules (Debt-to-Income)
- rule_id (PK)
- min_dti, max_dti
- risk_level
- approval_recommendation
- loan_amount_limit

#### Loan Amount Rules
- rule_id (PK)
- min_amount, max_amount
- loan_type
- min_credit_score_required
- max_dti_allowed
- approval_recommendation

#### Anomaly Rules
- rule_id (PK)
- rule_name, rule_type
- description, threshold_value
- risk_level

---

## Viewing Data - Quick Commands

### Connect to MySQL
```bash
mysql -h localhost -u root -p
# Password: Tek@12345
```

### View ApplicantDB

```sql
USE ApplicantDB;

-- List all applicants
SELECT * FROM applicants;

-- View credit scores
SELECT applicant_id, credit_score FROM credit_history ORDER BY credit_score DESC;

-- View loan applications
SELECT * FROM loan_applications;

-- Check liabilities
SELECT * FROM liabilities;
```

### View RiskRulesDB

```sql
USE RiskRulesDB;

-- List all rule tables
SHOW TABLES;

-- View credit score rules
SELECT * FROM credit_score_rules;

-- View DTI rules
SELECT * FROM dti_rules;

-- View loan amount rules
SELECT * FROM loan_amount_rules;

-- View anomaly rules
SELECT * FROM anomaly_rules;
```

---

## Data Relationships

```
applicants (1) ──────── (1) credit_history
    │
    ├─── (1 to Many) liabilities
    │
    └─── (1 to Many) loan_applications
```

- Each applicant has exactly 1 credit history record
- Each applicant can have 0 or more liabilities
- Each applicant has 1 or more loan applications

---

## Key Observations

### ApplicantDB Data Quality ✅
- **Applicants**: 10 records with complete profile information
- **Credit Scores**: All in the 700-800 range (good credit)
- **Income Distribution**: $60k to $150k (progressive increase)
- **Employment**: All employed
- **Liabilities**: No existing debts recorded
- **Loan Applications**: All in "submitted" status

### RiskRulesDB Status ⚠️
- **Rules**: Currently empty (0 records)
- **Action Needed**: Risk rules need to be populated for the system to make automated decisions
- **Audit Trail**: Table exists but no audit records yet

---

## Sample Applicant Deep Dive: Applicant #1

```sql
SELECT * FROM applicants WHERE applicant_id = 1;
-- Result: User1 Test1, $60,000 income, employed

SELECT * FROM credit_history WHERE applicant_id = 1;
-- Result: Credit score 743 (Good)

SELECT * FROM liabilities WHERE applicant_id = 1;
-- Result: No liabilities

SELECT * FROM loan_applications WHERE applicant_id = 1;
-- Result: $55,000 loan application, submitted status
```

---

## Database Connection Details

| Property | Value |
|----------|-------|
| Host | localhost |
| Port | 3306 |
| Username | root |
| Password | Tek@12345 |
| ApplicantDB | 4 tables, ~30 total records |
| RiskRulesDB | 4 tables, 0 rule records |

---

## Next Steps

1. **Populate Risk Rules**: Add credit score, DTI, loan amount, and anomaly rules to RiskRulesDB
2. **Test Loan Evaluation**: Use the Streamlit UI to evaluate the 10 sample applicants
3. **Add More Applicants**: If needed for testing
4. **Add Liabilities**: Create test liabilities for applicants to test DTI calculations
5. **Monitor Audit Trail**: Check risk_assessment_audit for system decisions

---

## Useful Queries

### Find Applicant by Income Range
```sql
SELECT * FROM applicants WHERE annual_income BETWEEN 80000 AND 120000;
```

### Find High Credit Scores
```sql
SELECT applicant_id, credit_score FROM credit_history WHERE credit_score > 750;
```

### Find Low Credit Scores
```sql
SELECT applicant_id, credit_score FROM credit_history WHERE credit_score < 720;
```

### Total Loan Amount by Applicant Income
```sql
SELECT 
  a.applicant_id,
  a.annual_income,
  la.loan_amount,
  ROUND((la.loan_amount / (a.annual_income / 12)), 2) as months_of_income
FROM applicants a
JOIN loan_applications la ON a.applicant_id = la.applicant_id
ORDER BY a.applicant_id;
```

### Check DTI for All Applicants
```sql
SELECT 
  a.applicant_id,
  a.first_name,
  a.annual_income,
  la.loan_amount,
  ROUND((la.loan_amount * 0.03) / (a.annual_income / 12) * 100, 2) as estimated_dti_percent
FROM applicants a
JOIN loan_applications la ON a.applicant_id = la.applicant_id;
```

---

*Generated: 2026-07-03*
*Database Inspector Report*
