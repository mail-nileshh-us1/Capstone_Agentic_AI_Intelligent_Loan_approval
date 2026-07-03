# Loan Rejection Test Cases - Reference Guide

## Overview

5 new loan rejection test cases (R-001 to R-005) have been added to the test suite. These cases document scenarios where loan applications **SHOULD** be rejected based on business rules.

**Current Status**: These are **aspirational** test cases. They document future business logic that should be implemented to improve loan decision-making.

---

## Why These Test Cases Exist

The current system primarily validates:
- ✅ Input ranges (age, credit score, income, etc.)
- ✅ DTI ratios (loan amount vs. monthly income)
- ✅ Risk scoring

The new rejection test cases highlight gaps where additional business rules would improve decisions:
- ❌ Credit score quality thresholds
- ❌ Employment status reliability
- ❌ Existing debt burden assessment
- ❌ Longevity risk (age + loan tenure)
- ❌ Credit history depth (first-time applicants)

---

## The 5 Rejection Test Cases

### R-001: Low Credit Score with Low Income ❌
**Current Result**: APPROVE  
**Expected Result**: REJECT

**Scenario**: 
- Credit Score: 580 (poor)
- Income: $90,000 (acceptable)
- Loan Amount: $25,000

**Why It Should Reject**:
- Credit score 580 is below standard lending thresholds (typically 620+)
- Poor credit indicates payment history issues
- Should be rejected despite adequate DTI ratio

**Business Rule to Implement**:
```
IF credit_score < 620 AND loan_amount > $15,000
  THEN classification = REJECT
  reason = "Credit score below lending threshold"
```

---

### R-002: Unemployed with High Loan Request ❌
**Current Result**: APPROVE  
**Expected Result**: REJECT

**Scenario**:
- Employment Status: UNEMPLOYED
- Income: $120,000 (unemployment benefits)
- Loan Amount: $30,000

**Why It Should Reject**:
- No stable employment income
- Benefits are temporary/variable
- Significant risk of income loss

**Business Rule to Implement**:
```
IF employment_status == "unemployed" AND loan_amount > $20,000
  THEN classification = REJECT
  reason = "Unemployed applicants cannot take large loans"
```

---

### R-003: Very High DTI with Existing Liabilities ❌
**Current Result**: APPROVE  
**Expected Result**: REJECT

**Scenario**:
- Existing Liabilities: $950/month
- New Loan Payment: $1,200/month
- Total Debt: $2,150/month
- Monthly Income: $16,667 (12.9% of income)

**Why It Should Reject**:
- Already carrying significant debt
- New loan + existing obligations = over-leveraged
- Total debt burden is higher than apparent DTI

**Business Rule to Implement**:
```
total_monthly_debt = existing_liabilities_payment + estimated_new_loan_payment
IF total_monthly_debt > income * 0.25  // 25% threshold
  THEN classification = REJECT
  reason = "Over-leveraged with existing liabilities"
```

---

### R-004: Senior Age with Long Tenure (Longevity Risk) ❌
**Current Result**: APPROVE  
**Expected Result**: REJECT

**Scenario**:
- Age: 85 years old
- Loan Tenure: 84 months (7 years)
- Applicant age at payoff: 92 years old

**Why It Should Reject**:
- Longevity risk: applicant may not live to pay off loan
- Limited ability to work past retirement
- High mortality risk during loan term

**Business Rule to Implement**:
```
payoff_age = age + (tenure_months / 12)
IF employment_status == "retired" AND payoff_age > 90
  THEN classification = REJECT
  reason = "Longevity risk: loan extends beyond reasonable lifespan"
```

---

### R-005: Young Graduate with High Debt Load ❌
**Current Result**: APPROVE  
**Expected Result**: REJECT

**Scenario**:
- Age: 23 years old (limited work history)
- Existing Debt: $28,000 student loan
- New Loan Request: $45,000
- Credit Score: 620 (fair, limited history)

**Why It Should Reject**:
- Limited employment history
- Fair credit score (insufficient history)
- High total debt burden relative to entry-level salary
- Risk of job loss with new repayment obligations

**Business Rule to Implement**:
```
IF age < 30 AND credit_score < 650 AND total_debt > income
  THEN classification = REJECT
  reason = "Limited credit history with excessive debt load"
```

---

## How to Test These Cases

### Run All Rejection Cases:
```bash
python run_test_suite.py
```

### Expected Output:
```
REJECTION TEST CASES (Aspirational - Future Business Rules)
Note: These test cases document where rejection rules SHOULD be implemented

  Running R-001... ✗ FAIL - Classification mismatch (Expected REJECT, got APPROVE)
  Running R-002... ✗ FAIL - Classification mismatch (Expected REJECT, got APPROVE)
  Running R-003... ✗ FAIL - Classification mismatch (Expected REJECT, got APPROVE)
  Running R-004... ✗ FAIL - Classification mismatch (Expected REJECT, got APPROVE)
  Running R-005... ✗ FAIL - Classification mismatch (Expected REJECT, got APPROVE)
```

### Manual API Test:
```bash
# R-001: Low Credit Score
curl -X POST http://localhost:8000/loan/evaluate \
  -H "Content-Type: application/json" \
  -d '{
    "applicant_id": 1,
    "age": 35,
    "income": 90000.0,
    "employment_type": "employed",
    "credit_score": 580,
    "loan_amount": 25000.0,
    "tenure_months": 60,
    "existing_liabilities": [],
    "location": "Detroit, MI"
  }'
```

---

## Implementation Priority

Recommended order to implement these business rules:

1. **High Priority** - Credit Score Threshold (R-001)
   - Simple rule, significant risk reduction
   - Most common rejection reason

2. **High Priority** - Employment Status Validation (R-002)
   - Major risk factor
   - Easy to implement

3. **Medium Priority** - Existing Liabilities Impact (R-003)
   - More complex calculation
   - Requires liability integration

4. **Medium Priority** - Longevity Risk (R-004)
   - Affects senior demographic
   - Legal/ethical considerations needed

5. **Low Priority** - Credit History Depth (R-005)
   - Young applicants market niche
   - May require fair lending analysis

---

## Next Steps

### To Implement These Rules:

1. **Update the Risk Assessment Logic**
   - File: `agents/loan_decision_agent.py`
   - Add business rule checks before final classification

2. **Add Configuration**
   - Create `config/business_rules.json` for thresholds
   - Example:
   ```json
   {
     "min_credit_score": 620,
     "max_debt_to_income": 0.43,
     "unemployment_max_loan": 20000,
     "senior_max_payoff_age": 90,
     "min_age_for_large_loan": 25
   }
   ```

3. **Update Tests**
   - Convert R-001 to R-005 from FAIL to PASS
   - Document rules in code comments

4. **Update Documentation**
   - Add rules to system documentation
   - Update API response explanations

---

## Test Case Details

All rejection test cases are documented in full detail in `TEST_CASES.md` (lines 645-850).

Each case includes:
- Objective and rationale
- Complete input data (JSON)
- Expected outcomes
- Business rule explanation

---

## Reference

- **Documentation**: TEST_CASES.md (Rejection section)
- **Test Runner**: run_test_suite.py (lines 453-550)
- **Current Status**: 5 Failing (aspirational)
- **Needed**: Business rule implementation in decision agent

---

## Questions & Notes

**Q: Why do these tests fail?**  
A: The current system doesn't implement these specific business rules. The tests document where they should be added.

**Q: Should we fix these now?**  
A: These represent future enhancements. The current system focuses on validation and risk scoring, which is working as designed.

**Q: How do we track implementation?**  
A: Use this document as a checklist. When each rule is implemented, the corresponding test will change from FAIL to PASS.

---

*Rejection Test Cases Reference*  
*Created: 2026-07-03*  
*Status: Aspirational / Planned Implementation*
