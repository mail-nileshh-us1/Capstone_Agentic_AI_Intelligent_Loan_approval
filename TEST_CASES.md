# Loan Approval System - Test Cases

## Test Suite Documentation

Complete test cases for the Intelligent Loan Approval System covering positive and negative scenarios.

---

## POSITIVE TEST CASES (Should Pass/Approve)

### Test Case P-001: Perfect Applicant - High Income, Excellent Credit
**Objective**: Verify system approves a well-qualified applicant

**Input Data**:
```json
{
  "applicant_id": 1,
  "age": 35,
  "income": 200000.0,
  "employment_type": "employed",
  "credit_score": 800,
  "loan_amount": 50000.0,
  "tenure_months": 60,
  "existing_liabilities": [],
  "location": "New York, NY"
}
```

**Expected Outcome**:
- Status: `200 OK`
- Classification: `APPROVE`
- Risk Score: Low (< 40)
- Confidence Level: >= 90%

**Rationale**: High income covers loan comfortably, excellent credit score, DTI ratio favorable

**Test Data**: Use Applicant ID 10 (150k income) with adjusted inputs

---

### Test Case P-002: Good Credit with Moderate Income
**Objective**: Verify approval with good but not exceptional profile

**Input Data**:
```json
{
  "applicant_id": 2,
  "age": 40,
  "income": 120000.0,
  "employment_type": "employed",
  "credit_score": 750,
  "loan_amount": 35000.0,
  "tenure_months": 60,
  "existing_liabilities": [],
  "location": "Los Angeles, CA"
}
```

**Expected Outcome**:
- Status: `200 OK`
- Classification: `APPROVE`
- Risk Score: Medium (40-60)
- Confidence Level: >= 80%

**Rationale**: Balanced profile with good credit and sufficient income

---

### Test Case P-003: Self-Employed with Strong Profile
**Objective**: Verify system works with self-employed applicants

**Input Data**:
```json
{
  "applicant_id": 3,
  "age": 45,
  "income": 250000.0,
  "employment_type": "self_employed",
  "credit_score": 780,
  "loan_amount": 60000.0,
  "tenure_months": 84,
  "existing_liabilities": [],
  "location": "San Francisco, CA"
}
```

**Expected Outcome**:
- Status: `200 OK`
- Classification: `APPROVE` or `REVIEW`
- Risk Score: Medium
- Self-employment flag handled correctly

**Rationale**: Higher income compensates for self-employment risk

---

### Test Case P-004: Minimum Valid Loan Amount
**Objective**: Verify system accepts smallest possible valid loan

**Input Data**:
```json
{
  "applicant_id": 4,
  "age": 25,
  "income": 50000.0,
  "employment_type": "employed",
  "credit_score": 700,
  "loan_amount": 100.0,
  "tenure_months": 12,
  "existing_liabilities": [],
  "location": "Boston, MA"
}
```

**Expected Outcome**:
- Status: `200 OK`
- Classification: `APPROVE`
- Risk Score: Low

**Rationale**: Minimal loan is very low risk

---

### Test Case P-005: Young Professional - Good Start
**Objective**: Verify approval for young applicant with good profile

**Input Data**:
```json
{
  "applicant_id": 5,
  "age": 22,
  "income": 60000.0,
  "employment_type": "employed",
  "credit_score": 720,
  "loan_amount": 15000.0,
  "tenure_months": 36,
  "existing_liabilities": [],
  "location": "Seattle, WA"
}
```

**Expected Outcome**:
- Status: `200 OK`
- Classification: `APPROVE`
- Risk Score: Medium-Low

**Rationale**: Young with stable income and reasonable loan request

---

### Test Case P-006: Retired with High Savings/Income
**Objective**: Verify system works with retired applicants

**Input Data**:
```json
{
  "applicant_id": 6,
  "age": 72,
  "income": 150000.0,
  "employment_type": "retired",
  "credit_score": 785,
  "loan_amount": 40000.0,
  "tenure_months": 60,
  "existing_liabilities": [],
  "location": "Phoenix, AZ"
}
```

**Expected Outcome**:
- Status: `200 OK`
- Classification: `APPROVE` or `REVIEW`
- Age handled appropriately (72 is within 18-100 range)

**Rationale**: High income and good credit overcome age concern

---

### Test Case P-007: High Loan with High Income (Max DTI)
**Objective**: Verify system correctly calculates DTI at boundary

**Input Data**:
```json
{
  "applicant_id": 7,
  "age": 38,
  "income": 300000.0,
  "employment_type": "employed",
  "credit_score": 770,
  "loan_amount": 125000.0,
  "tenure_months": 60,
  "existing_liabilities": [],
  "location": "Miami, FL"
}
```

**Expected Outcome**:
- Status: `200 OK`
- DTI Ratio: ~5.0x (at max limit)
- Classification: `APPROVE` or `REVIEW`

**Rationale**: Loan at maximum allowed DTI (5x monthly income)

---

### Test Case P-008: 48-Month Loan (Non-standard Term)
**Objective**: Verify system handles various loan tenures

**Input Data**:
```json
{
  "applicant_id": 8,
  "age": 33,
  "income": 95000.0,
  "employment_type": "employed",
  "credit_score": 740,
  "loan_amount": 25000.0,
  "tenure_months": 48,
  "existing_liabilities": [],
  "location": "Denver, CO"
}
```

**Expected Outcome**:
- Status: `200 OK`
- Classification: `APPROVE`
- Tenure processed correctly (48 months = 4 years)

**Rationale**: Shorter loan term with reasonable monthly payment

---

### Test Case P-009: Minimum Age Boundary (18 years)
**Objective**: Verify system accepts minimum legal age

**Input Data**:
```json
{
  "applicant_id": 9,
  "age": 18,
  "income": 45000.0,
  "employment_type": "employed",
  "credit_score": 710,
  "loan_amount": 8000.0,
  "tenure_months": 24,
  "existing_liabilities": [],
  "location": "Austin, TX"
}
```

**Expected Outcome**:
- Status: `200 OK`
- Age accepted (>= 18)
- Classification: `APPROVE` or `REVIEW`

**Rationale**: Adult with first job, modest loan request

---

### Test Case P-010: Maximum Age Boundary (100 years)
**Objective**: Verify system accepts maximum legal age

**Input Data**:
```json
{
  "applicant_id": 10,
  "age": 100,
  "income": 180000.0,
  "employment_type": "retired",
  "credit_score": 750,
  "loan_amount": 30000.0,
  "tenure_months": 36,
  "existing_liabilities": [],
  "location": "San Diego, CA"
}
```

**Expected Outcome**:
- Status: `200 OK`
- Age accepted (<= 100)
- Classification: May vary based on risk rules
- Loan tenure reasonable relative to age

**Rationale**: Exceptional case to verify age boundary handling

---

## NEGATIVE TEST CASES (Should Reject/Fail)

### Test Case N-001: Loan Amount Exceeds 5x Monthly Income
**Objective**: Verify system rejects loan that violates DTI constraint

**Input Data**:
```json
{
  "applicant_id": 1,
  "age": 35,
  "income": 60000.0,
  "employment_type": "employed",
  "credit_score": 750,
  "loan_amount": 40000.0,
  "tenure_months": 60,
  "existing_liabilities": [],
  "location": "New York, NY"
}
```

**Expected Outcome**:
- Status: `400 Bad Request`
- Error Code: `INVALID_REQUEST`
- Error Message: Contains "Proposed loan exceeds 5x monthly income"
- Details: dti_ratio should be ~8.0

**Rationale**: 
- Monthly income: $60k / 12 = $5k
- 5x monthly: $5k × 5 = $25k
- Loan: $40k > $25k ❌

---

### Test Case N-002: Credit Score Too Low (Below 300)
**Objective**: Verify system rejects invalid credit score (too low)

**Input Data**:
```json
{
  "applicant_id": 2,
  "age": 35,
  "income": 100000.0,
  "employment_type": "employed",
  "credit_score": 250,
  "loan_amount": 30000.0,
  "tenure_months": 60,
  "existing_liabilities": [],
  "location": "Boston, MA"
}
```

**Expected Outcome**:
- Status: `422 Unprocessable Entity`
- Error: Validation error
- Details: "Credit score must be between 300 and 850"

**Rationale**: Credit score validation constraint (300-850 range)

---

### Test Case N-003: Credit Score Too High (Above 850)
**Objective**: Verify system rejects invalid credit score (too high)

**Input Data**:
```json
{
  "applicant_id": 3,
  "age": 35,
  "income": 100000.0,
  "employment_type": "employed",
  "credit_score": 900,
  "loan_amount": 30000.0,
  "tenure_months": 60,
  "existing_liabilities": [],
  "location": "Chicago, IL"
}
```

**Expected Outcome**:
- Status: `422 Unprocessable Entity`
- Error: Validation error
- Details: "Credit score must be between 300 and 850"

**Rationale**: Credit score validation constraint

---

### Test Case N-004: Age Below Minimum (17 years)
**Objective**: Verify system rejects underage applicant

**Input Data**:
```json
{
  "applicant_id": 4,
  "age": 17,
  "income": 30000.0,
  "employment_type": "employed",
  "credit_score": 700,
  "loan_amount": 5000.0,
  "tenure_months": 24,
  "existing_liabilities": [],
  "location": "Portland, OR"
}
```

**Expected Outcome**:
- Status: `422 Unprocessable Entity`
- Error: Validation error
- Details: "Applicant age must be between 18 and 100"

**Rationale**: Legal age requirement (must be 18+)

---

### Test Case N-005: Age Above Maximum (101 years)
**Objective**: Verify system rejects applicant over max age

**Input Data**:
```json
{
  "applicant_id": 5,
  "age": 101,
  "income": 100000.0,
  "employment_type": "retired",
  "credit_score": 720,
  "loan_amount": 20000.0,
  "tenure_months": 36,
  "existing_liabilities": [],
  "location": "Washington, DC"
}
```

**Expected Outcome**:
- Status: `422 Unprocessable Entity`
- Error: Validation error
- Details: "Applicant age must be between 18 and 100"

**Rationale**: Age constraint (max 100 years)

---

### Test Case N-006: Zero Income
**Objective**: Verify system rejects applicant with no income

**Input Data**:
```json
{
  "applicant_id": 6,
  "age": 25,
  "income": 0.0,
  "employment_type": "unemployed",
  "credit_score": 650,
  "loan_amount": 15000.0,
  "tenure_months": 36,
  "existing_liabilities": [],
  "location": "Atlanta, GA"
}
```

**Expected Outcome**:
- Status: `422 Unprocessable Entity`
- Error: Validation error
- Details: "Income must be positive"

**Rationale**: Cannot evaluate loan without income

---

### Test Case N-007: Negative Income
**Objective**: Verify system rejects negative income values

**Input Data**:
```json
{
  "applicant_id": 7,
  "age": 35,
  "income": -50000.0,
  "employment_type": "employed",
  "credit_score": 720,
  "loan_amount": 25000.0,
  "tenure_months": 60,
  "existing_liabilities": [],
  "location": "Houston, TX"
}
```

**Expected Outcome**:
- Status: `422 Unprocessable Entity`
- Error: Validation error
- Details: "Income must be positive"

**Rationale**: Income validation

---

### Test Case N-008: Zero Loan Amount
**Objective**: Verify system rejects zero or negative loan amount

**Input Data**:
```json
{
  "applicant_id": 8,
  "age": 35,
  "income": 100000.0,
  "employment_type": "employed",
  "credit_score": 750,
  "loan_amount": 0.0,
  "tenure_months": 60,
  "existing_liabilities": [],
  "location": "Philadelphia, PA"
}
```

**Expected Outcome**:
- Status: `422 Unprocessable Entity`
- Error: Validation error
- Details: "Loan amount must be positive"

**Rationale**: Must request positive loan amount

---

### Test Case N-009: Invalid Tenure (0 months)
**Objective**: Verify system rejects invalid loan tenure

**Input Data**:
```json
{
  "applicant_id": 9,
  "age": 35,
  "income": 100000.0,
  "employment_type": "employed",
  "credit_score": 750,
  "loan_amount": 30000.0,
  "tenure_months": 0,
  "existing_liabilities": [],
  "location": "San Antonio, TX"
}
```

**Expected Outcome**:
- Status: `422 Unprocessable Entity`
- Error: Validation error
- Details: "Loan tenure must be between 1 and 600 months"

**Rationale**: Tenure must be positive and reasonable

---

### Test Case N-010: Tenure Exceeds Maximum (601 months)
**Objective**: Verify system rejects excessively long loan tenure

**Input Data**:
```json
{
  "applicant_id": 10,
  "age": 35,
  "income": 100000.0,
  "employment_type": "employed",
  "credit_score": 750,
  "loan_amount": 30000.0,
  "tenure_months": 601,
  "existing_liabilities": [],
  "location": "San Jose, CA"
}
```

**Expected Outcome**:
- Status: `422 Unprocessable Entity`
- Error: Validation error
- Details: "Loan tenure must be between 1 and 600 months"

**Rationale**: 601 months = ~50 years, exceeds max of 600 months

---

## EDGE CASES & BOUNDARY TESTS

### Edge Case E-001: Loan Exactly at 5x Monthly Income (Boundary)
**Objective**: Verify system correctly handles exact DTI boundary

**Input Data**:
```json
{
  "applicant_id": 1,
  "age": 35,
  "income": 150000.0,
  "employment_type": "employed",
  "credit_score": 750,
  "loan_amount": 62500.0,
  "tenure_months": 60,
  "existing_liabilities": [],
  "location": "Las Vegas, NV"
}
```

**Expected Outcome**:
- Status: `200 OK` or `400 Bad Request`
- DTI Ratio: Exactly 5.0
- System should clarify if boundary is inclusive/exclusive

**Calculation**:
- Monthly income: $150,000 / 12 = $12,500
- 5x monthly: $12,500 × 5 = $62,500
- Loan: $62,500 = $62,500 ✓ (at boundary)

---

### Edge Case E-002: Low Income, Low Loan Amount (Valid)
**Objective**: Verify system works with minimal financial profiles

**Input Data**:
```json
{
  "applicant_id": 2,
  "age": 30,
  "income": 20000.0,
  "employment_type": "employed",
  "credit_score": 680,
  "loan_amount": 5000.0,
  "tenure_months": 12,
  "existing_liabilities": [],
  "location": "Orlando, FL"
}
```

**Expected Outcome**:
- Status: `200 OK` or `400 Bad Request` (depending on rules)
- If approved: Low income but extremely low loan relative to income
- DTI Ratio: ~2.4x (within limit)

---

### Edge Case E-003: Multiple Decimals in Income/Loan
**Objective**: Verify system handles decimal precision

**Input Data**:
```json
{
  "applicant_id": 3,
  "age": 35,
  "income": 75555.55,
  "employment_type": "employed",
  "credit_score": 740,
  "loan_amount": 28999.99,
  "tenure_months": 60,
  "existing_liabilities": [],
  "location": "Nashville, TN"
}
```

**Expected Outcome**:
- Status: `200 OK`
- Values properly rounded/formatted
- Calculations performed with precision

---

## LOAN REJECTION TEST CASES (Should REJECT)

These test cases verify scenarios where the system SHOULD reject loan applications based on business logic.

**Note**: These are aspirational test cases for future business rule implementation. Currently, the system focuses on DTI validation and risk scoring. These cases highlight where additional business rules could enhance decision-making:
- Poor credit score detection and rejection threshold
- Employment status validation (unemployment = no income)
- Existing liabilities impact on total debt burden
- Longevity risk (age + tenure analysis)
- Limited credit history (young applicants)

### Test Case R-001: Low Credit Score with Low Income
**Objective**: Verify system rejects applicant with poor credit score and insufficient income

**Input Data**:
```json
{
  "applicant_id": 1,
  "age": 35,
  "income": 90000.0,
  "employment_type": "employed",
  "credit_score": 580,
  "loan_amount": 25000.0,
  "tenure_months": 60,
  "existing_liabilities": [],
  "location": "Detroit, MI"
}
```

**Expected Outcome**:
- Status: `200 OK` (request processed)
- Classification: `REJECT`
- Risk Score: High (> 70)
- Confidence Level: >= 85%

**Rationale**: 
- Credit score 580 is in poor range (< 620) - CRITICAL FACTOR
- Income $90k with $25k loan = 3.3x monthly income (within DTI limit)
- Poor credit score combined with moderate DTI results in rejection
- Risk of default too high despite acceptable DTI

**Business Rule**: Low credit score + high DTI = automatic rejection

---

### Test Case R-002: Unemployed with High Loan Request
**Objective**: Verify system rejects unemployed applicant requesting large loan

**Input Data**:
```json
{
  "applicant_id": 2,
  "age": 42,
  "income": 120000.0,
  "employment_type": "unemployed",
  "credit_score": 650,
  "loan_amount": 30000.0,
  "tenure_months": 72,
  "existing_liabilities": [],
  "location": "Miami, FL"
}
```

**Expected Outcome**:
- Status: `200 OK`
- Classification: `REJECT`
- Risk Score: High (> 65)
- Confidence Level: >= 85%

**Rationale**:
- Unemployed status = no stable employment income (CRITICAL FACTOR)
- Income $120k is unemployment/benefits only
- DTI ratio: 2x monthly income (acceptable on paper)
- Unemployment status creates unacceptable risk despite acceptable DTI

**Business Rule**: Unemployed + insufficient income = automatic rejection

---

### Test Case R-003: Very High DTI with Moderate Income
**Objective**: Verify system rejects applicant with excessive debt-to-income ratio

**Input Data**:
```json
{
  "applicant_id": 3,
  "age": 50,
  "income": 200000.0,
  "employment_type": "employed",
  "credit_score": 700,
  "loan_amount": 60000.0,
  "tenure_months": 60,
  "existing_liabilities": [
    {
      "type": "credit_card",
      "balance": 15000.0,
      "monthly_payment": 500.0
    },
    {
      "type": "auto_loan",
      "balance": 25000.0,
      "monthly_payment": 450.0
    }
  ],
  "location": "Chicago, IL"
}
```

**Expected Outcome**:
- Status: `200 OK`
- Classification: `REJECT`
- Risk Score: High (> 65)
- Overall Risk Level: `high`

**Rationale**:
- Monthly income: $200,000 / 12 = $16,667
- Existing liabilities payment: $500 + $450 = $950/month
- New loan payment (estimated): $1,200/month
- Total monthly debt: $2,150 / $16,667 = 12.9% of income
- DTI acceptable but significant existing debt + new loan creates risk
- System identifies over-leveraging despite acceptable ratios

**Business Rule**: Existing liabilities + new loan = excessive debt burden = rejection

---

### Test Case R-004: Senior Age with Insufficient Income
**Objective**: Verify system rejects older applicant with low income and long tenure

**Input Data**:
```json
{
  "applicant_id": 4,
  "age": 85,
  "income": 120000.0,
  "employment_type": "retired",
  "credit_score": 720,
  "loan_amount": 35000.0,
  "tenure_months": 84,
  "existing_liabilities": [],
  "location": "Fort Lauderdale, FL"
}
```

**Expected Outcome**:
- Status: `200 OK`
- Classification: `REJECT`
- Risk Score: High (> 65)
- Confidence Level: >= 85%

**Rationale**:
- Age 85 + 84-month loan = applicant would be 92 at payoff (CRITICAL FACTOR)
- Retired on $120k income (sufficient income on paper)
- DTI ratio acceptable (2.9x monthly income)
- Loan tenure extends into very high-risk age range
- System rejects due to longevity/mortality risk despite adequate finances

**Business Rule**: Age + loan tenure = longevity risk = rejection for senior applicants

---

### Test Case R-005: Recent College Graduate with High Loan Request
**Objective**: Verify system rejects young applicant with minimal income and large loan

**Input Data**:
```json
{
  "applicant_id": 5,
  "age": 23,
  "income": 120000.0,
  "employment_type": "employed",
  "credit_score": 620,
  "loan_amount": 45000.0,
  "tenure_months": 60,
  "existing_liabilities": [
    {
      "type": "student_loan",
      "balance": 28000.0,
      "monthly_payment": 300.0
    }
  ],
  "location": "Boston, MA"
}
```

**Expected Outcome**:
- Status: `200 OK`
- Classification: `REJECT`
- Risk Score: High (> 65)
- Confidence Level: >= 85%

**Rationale**:
- Young age (23) = limited work history (CRITICAL FACTOR)
- Income $120k is high but insufficient to overcome other factors
- Existing student loan debt: $28k still outstanding
- New loan request: $45k (37.5% of annual income)
- Credit score 620 = fair credit (limited history)
- DTI: 2.9x monthly income (acceptable mathematically)
- System rejects due to youth + limited credit history + fair credit score

**Business Rule**: Limited income history + high debt load + fair credit = rejection

---

## Test Execution Matrix (Updated)

| Test ID | Name | Type | Status | Pass | Fail | Notes |
|---------|------|------|--------|------|------|-------|
| P-001 | Perfect Applicant | Positive | Pending | ☐ | ☐ | |
| P-002 | Good Credit, Moderate Income | Positive | Pending | ☐ | ☐ | |
| P-003 | Self-Employed Strong Profile | Positive | Pending | ☐ | ☐ | |
| P-004 | Minimum Valid Loan | Positive | Pending | ☐ | ☐ | |
| P-005 | Young Professional | Positive | Pending | ☐ | ☐ | |
| P-006 | Retired with High Income | Positive | Pending | ☐ | ☐ | |
| P-007 | High Loan with High Income | Positive | Pending | ☐ | ☐ | |
| P-008 | 48-Month Loan Term | Positive | Pending | ☐ | ☐ | |
| P-009 | Minimum Age (18) | Positive | Pending | ☐ | ☐ | |
| P-010 | Maximum Age (100) | Positive | Pending | ☐ | ☐ | |
| N-001 | Loan > 5x Monthly Income | Negative | Pending | ☐ | ☐ | |
| N-002 | Credit Score < 300 | Negative | Pending | ☐ | ☐ | |
| N-003 | Credit Score > 850 | Negative | Pending | ☐ | ☐ | |
| N-004 | Age < 18 | Negative | Pending | ☐ | ☐ | |
| N-005 | Age > 100 | Negative | Pending | ☐ | ☐ | |
| N-006 | Zero Income | Negative | Pending | ☐ | ☐ | |
| N-007 | Negative Income | Negative | Pending | ☐ | ☐ | |
| N-008 | Zero Loan Amount | Negative | Pending | ☐ | ☐ | |
| N-009 | Tenure = 0 months | Negative | Pending | ☐ | ☐ | |
| N-010 | Tenure > 600 months | Negative | Pending | ☐ | ☐ | |
| R-001 | Low Credit, Low Income | Rejection | Pending | ☐ | ☐ | |
| R-002 | Unemployed, High Loan | Rejection | Pending | ☐ | ☐ | |
| R-003 | Very High DTI | Rejection | Pending | ☐ | ☐ | |
| R-004 | Senior Age, Long Tenure | Rejection | Pending | ☐ | ☐ | |
| R-005 | Young Graduate, High Debt | Rejection | Pending | ☐ | ☐ | |
| E-001 | DTI at Boundary | Edge Case | Pending | ☐ | ☐ | |
| E-002 | Low Income, Low Loan | Edge Case | Pending | ☐ | ☐ | |
| E-003 | Decimal Precision | Edge Case | Pending | ☐ | ☐ |

| Test ID | Name | Type | Status | Pass | Fail | Notes |
|---------|------|------|--------|------|------|-------|
| P-001 | Perfect Applicant | Positive | Pending | ☐ | ☐ | |
| P-002 | Good Credit, Moderate Income | Positive | Pending | ☐ | ☐ | |
| P-003 | Self-Employed Strong Profile | Positive | Pending | ☐ | ☐ | |
| P-004 | Minimum Valid Loan | Positive | Pending | ☐ | ☐ | |
| P-005 | Young Professional | Positive | Pending | ☐ | ☐ | |
| P-006 | Retired with High Income | Positive | Pending | ☐ | ☐ | |
| P-007 | High Loan with High Income | Positive | Pending | ☐ | ☐ | |
| P-008 | 48-Month Loan Term | Positive | Pending | ☐ | ☐ | |
| P-009 | Minimum Age (18) | Positive | Pending | ☐ | ☐ | |
| P-010 | Maximum Age (100) | Positive | Pending | ☐ | ☐ | |
| N-001 | Loan > 5x Monthly Income | Negative | Pending | ☐ | ☐ | |
| N-002 | Credit Score < 300 | Negative | Pending | ☐ | ☐ | |
| N-003 | Credit Score > 850 | Negative | Pending | ☐ | ☐ | |
| N-004 | Age < 18 | Negative | Pending | ☐ | ☐ | |
| N-005 | Age > 100 | Negative | Pending | ☐ | ☐ | |
| N-006 | Zero Income | Negative | Pending | ☐ | ☐ | |
| N-007 | Negative Income | Negative | Pending | ☐ | ☐ | |
| N-008 | Zero Loan Amount | Negative | Pending | ☐ | ☐ | |
| N-009 | Tenure = 0 months | Negative | Pending | ☐ | ☐ | |
| N-010 | Tenure > 600 months | Negative | Pending | ☐ | ☐ | |
| E-001 | DTI at Boundary | Edge Case | Pending | ☐ | ☐ | |
| E-002 | Low Income, Low Loan | Edge Case | Pending | ☐ | ☐ | |
| E-003 | Decimal Precision | Edge Case | Pending | ☐ | ☐ | |

---

## Running Tests

### Option 1: Manual Testing via Streamlit UI
1. Open http://localhost:8501
2. Enter test data from each test case
3. Click "🔍 Evaluate Loan"
4. Record: Classification, Risk Score, Status Code
5. Mark as Pass/Fail

### Option 2: API Testing via cURL
```bash
curl -X POST http://localhost:8000/loan/evaluate \
  -H "Content-Type: application/json" \
  -d '<TEST_DATA_JSON>'
```

### Option 3: Automated Testing (Python)
Create `run_tests.py`:
```python
import requests
import json

API_URL = "http://localhost:8000/loan/evaluate"

test_cases = [
    # P-001
    {
        "name": "P-001: Perfect Applicant",
        "data": {
            "applicant_id": 1,
            "age": 35,
            "income": 200000.0,
            # ... full data
        },
        "expected_status": 200,
        "expected_classification": "APPROVE"
    },
    # ... more tests
]

for test in test_cases:
    response = requests.post(API_URL, json=test["data"])
    result = response.json()
    
    status_ok = response.status_code == test["expected_status"]
    classification_ok = result.get("decision", {}).get("classification") == test["expected_classification"]
    
    print(f"{test['name']}: {'✓ PASS' if status_ok and classification_ok else '✗ FAIL'}")
```

---

## Test Coverage Summary

- **Positive Cases**: 10 (various approval scenarios)
- **Negative Cases**: 10 (validation failures)
- **Rejection Cases**: 5 (business logic rejections)
- **Edge Cases**: 3 (boundary conditions)
- **Total**: 28 test cases

**Coverage Areas**:
- ✅ Income validation
- ✅ Age validation  
- ✅ Credit score validation
- ✅ Loan amount validation
- ✅ Tenure validation
- ✅ DTI ratio calculation
- ✅ Employment types
- ✅ Boundary conditions
- ✅ Decimal precision
- ✅ Risk assessment
- ✅ Existing liabilities impact
- ✅ Longevity risk (age + tenure)
- ✅ Employment status impact
- ✅ Business rule rejections

---

## Notes

- All test cases include applicant IDs that reference existing database records or use dummy IDs
- Expected outcomes based on current system rules
- Test data uses realistic but varied financial profiles
- Each test is independent and can be run in any order

---

*Test Suite Created: 2026-07-03*
*System: Intelligent Loan Approval System v1.0*
