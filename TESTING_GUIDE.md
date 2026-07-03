# Testing Guide - Intelligent Loan Approval System

Complete guide for testing the Loan Approval System with 10 positive and 10 negative test cases.

---

## Quick Start

### Prerequisites
- FastAPI server running on port 8000
- MySQL database configured and populated
- Python 3.12+ with virtual environment activated

### Verify API is Running
```bash
curl http://localhost:8000/health
```

Expected response:
```json
{"status": "healthy", "service": "Intelligent Loan Approval System", ...}
```

---

## Testing Methods

## Method 1: Automated Test Suite (Recommended)

### Step 1: Run the Complete Test Suite
```bash
cd /home/ubuntu/Desktop/Loan_Approval_System
source venv/bin/activate
python run_test_suite.py
```

### Expected Output
```
================================================================================
INTELLIGENT LOAN APPROVAL SYSTEM - TEST SUITE
================================================================================

POSITIVE TEST CASES (Should Pass/Approve)

  Running P-001... ✓ PASS
  Running P-002... ✓ PASS
  ...
  Running P-010... ✓ PASS

NEGATIVE TEST CASES (Should Reject/Fail)

  Running N-001... ✓ PASS
  Running N-002... ✓ PASS
  ...
  Running N-010... ✓ PASS

================================================================================
TEST SUMMARY
================================================================================

Total Tests:    20
Passed:         20
Failed:         0
Errors:         0
Success Rate:   100.0%
Execution Time: 15.32s

================================================================================

✓ Report saved to: TEST_REPORT.json
```

### Step 2: Review Test Report
```bash
cat TEST_REPORT.json
```

The report includes:
- Timestamp of test run
- API URL used
- Total tests executed
- Pass/fail/error counts
- Detailed results for each test
- Execution time per test

---

## Method 2: Manual Testing via Streamlit UI

### Step 1: Open Streamlit Interface
```bash
# In Terminal 4
streamlit run ui/app.py

# Then open browser:
http://localhost:8501
```

### Step 2: Test Positive Cases

#### Test P-001: Perfect Applicant
1. Fill the form with:
   - Applicant ID: 1
   - Age: 35
   - Income: $200,000
   - Employment: employed
   - Credit Score: 800
   - Loan Amount: $50,000
   - Tenure: 60 months
   - Location: New York, NY

2. Click "🔍 Evaluate Loan"
3. **Expected Result**: ✅ APPROVE with risk score < 40

#### Test P-002: Good Credit, Moderate Income
1. Fill the form with:
   - Age: 40
   - Income: $120,000
   - Credit Score: 750
   - Loan Amount: $35,000
   - Other fields: adjust as needed

2. Click "🔍 Evaluate Loan"
3. **Expected Result**: ✅ APPROVE with risk score 40-60

#### Test P-004: Minimum Valid Loan
1. Fill the form with:
   - Age: 25
   - Income: $50,000
   - Credit Score: 700
   - Loan Amount: $100
   - Tenure: 12 months

2. **Expected Result**: ✅ APPROVE (low risk due to minimal loan)

#### Test P-009: Minimum Age (18)
1. Fill the form with:
   - Age: 18
   - Income: $45,000
   - Credit Score: 710
   - Loan Amount: $8,000
   - Tenure: 24 months

2. **Expected Result**: ✅ APPROVE or REVIEW

### Step 3: Test Negative Cases

#### Test N-001: Loan Exceeds 5x Monthly Income
1. Fill the form with:
   - Age: 35
   - Income: $60,000 (Monthly: $5,000 → 5x = $25,000)
   - Credit Score: 750
   - Loan Amount: $40,000 ❌ (exceeds $25,000 limit)

2. Click "🔍 Evaluate Loan"
3. **Expected Result**: ❌ Error 400 - "Proposed loan exceeds 5x monthly income"

#### Test N-002: Credit Score Too Low
1. Fill the form with:
   - Credit Score: 250 ❌ (below 300)
   - Other fields: valid values

2. **Expected Result**: ❌ Error 422 - "Credit score must be between 300 and 850"

#### Test N-004: Age Below Minimum
1. Fill the form with:
   - Age: 17 ❌ (below 18)
   - Other fields: valid values

2. **Expected Result**: ❌ Error 422 - "Applicant age must be between 18 and 100"

#### Test N-006: Zero Income
1. Fill the form with:
   - Income: $0 ❌
   - Employment: unemployed

2. **Expected Result**: ❌ Error 422 - "Income must be positive"

#### Test N-009: Invalid Tenure (0 months)
1. Fill the form with:
   - Tenure: 0 ❌ (must be 1-600)

2. **Expected Result**: ❌ Error 422 - "Loan tenure must be between 1 and 600 months"

---

## Method 3: API Testing via cURL

### Test P-001: Perfect Applicant
```bash
curl -X POST http://localhost:8000/loan/evaluate \
  -H "Content-Type: application/json" \
  -d '{
    "applicant_id": 1,
    "age": 35,
    "income": 200000.0,
    "employment_type": "employed",
    "credit_score": 800,
    "loan_amount": 50000.0,
    "tenure_months": 60,
    "existing_liabilities": [],
    "location": "New York, NY"
  }'
```

Expected: `"classification": "APPROVE"`

### Test N-001: Loan Exceeds Limit
```bash
curl -X POST http://localhost:8000/loan/evaluate \
  -H "Content-Type: application/json" \
  -d '{
    "applicant_id": 1,
    "age": 35,
    "income": 60000.0,
    "employment_type": "employed",
    "credit_score": 750,
    "loan_amount": 40000.0,
    "tenure_months": 60,
    "existing_liabilities": [],
    "location": "New York, NY"
  }'
```

Expected: Status `400` with error message about DTI

### Test N-002: Credit Score Too Low
```bash
curl -X POST http://localhost:8000/loan/evaluate \
  -H "Content-Type: application/json" \
  -d '{
    "applicant_id": 1,
    "age": 35,
    "income": 100000.0,
    "employment_type": "employed",
    "credit_score": 250,
    "loan_amount": 30000.0,
    "tenure_months": 60,
    "existing_liabilities": [],
    "location": "Boston, MA"
  }'
```

Expected: Status `422` with validation error

### Test N-004: Age Below Minimum
```bash
curl -X POST http://localhost:8000/loan/evaluate \
  -H "Content-Type: application/json" \
  -d '{
    "applicant_id": 1,
    "age": 17,
    "income": 30000.0,
    "employment_type": "employed",
    "credit_score": 700,
    "loan_amount": 5000.0,
    "tenure_months": 24,
    "existing_liabilities": [],
    "location": "Portland, OR"
  }'
```

Expected: Status `422` - age validation error

---

## Method 4: Python Script Testing

Create file `test_api.py`:

```python
import requests
import json

API_URL = "http://localhost:8000/loan/evaluate"

# Test P-001
print("Test P-001: Perfect Applicant")
response = requests.post(API_URL, json={
    "applicant_id": 1,
    "age": 35,
    "income": 200000.0,
    "employment_type": "employed",
    "credit_score": 800,
    "loan_amount": 50000.0,
    "tenure_months": 60,
    "existing_liabilities": [],
    "location": "New York, NY"
})

result = response.json()
print(f"Status: {response.status_code}")
print(f"Classification: {result.get('decision', {}).get('classification')}")
print(f"Risk Score: {result.get('decision', {}).get('risk_score')}")
print()

# Test N-001
print("Test N-001: Loan Exceeds 5x Monthly Income")
response = requests.post(API_URL, json={
    "applicant_id": 1,
    "age": 35,
    "income": 60000.0,
    "employment_type": "employed",
    "credit_score": 750,
    "loan_amount": 40000.0,
    "tenure_months": 60,
    "existing_liabilities": [],
    "location": "New York, NY"
})

print(f"Status: {response.status_code}")
print(f"Response: {response.text}")
```

Run with:
```bash
source venv/bin/activate
python test_api.py
```

---

## Test Coverage Summary

### POSITIVE TEST CASES (10)
| # | Name | Purpose | Expected |
|---|------|---------|----------|
| P-001 | Perfect Applicant | High income, excellent credit | ✅ APPROVE |
| P-002 | Good Credit, Moderate Income | Balanced profile | ✅ APPROVE |
| P-003 | Self-Employed | Alternative employment | ✅ APPROVE/REVIEW |
| P-004 | Minimum Loan | Smallest valid amount | ✅ APPROVE |
| P-005 | Young Professional | Early career | ✅ APPROVE |
| P-006 | Retired | Alternative income source | ✅ APPROVE/REVIEW |
| P-007 | High Loan, High Income | Max DTI boundary | ✅ APPROVE/REVIEW |
| P-008 | Non-Standard Tenure | 48-month term | ✅ APPROVE |
| P-009 | Minimum Age (18) | Legal boundary | ✅ APPROVE/REVIEW |
| P-010 | Maximum Age (100) | Upper boundary | ✅ Various |

### NEGATIVE TEST CASES (10)
| # | Name | Issue | Expected |
|----|------|-------|----------|
| N-001 | Loan > 5x Income | DTI violation | ❌ 400 Error |
| N-002 | Credit < 300 | Validation error | ❌ 422 Error |
| N-003 | Credit > 850 | Validation error | ❌ 422 Error |
| N-004 | Age < 18 | Underage | ❌ 422 Error |
| N-005 | Age > 100 | Overage | ❌ 422 Error |
| N-006 | Zero Income | Invalid value | ❌ 422 Error |
| N-007 | Negative Income | Invalid value | ❌ 422 Error |
| N-008 | Zero Loan | Invalid value | ❌ 422 Error |
| N-009 | Tenure = 0 | Invalid tenure | ❌ 422 Error |
| N-010 | Tenure > 600 | Excessive tenure | ❌ 422 Error |

---

## Interpreting Results

### Positive Test Cases
- ✅ **PASS**: Returns status 200 and expected classification
- ❌ **FAIL**: Wrong status code or classification
- ⚠️ **ERROR**: Cannot reach API or timeout

### Negative Test Cases
- ✅ **PASS**: Returns expected error status (400 or 422)
- ❌ **FAIL**: Accepts invalid data or returns wrong error
- ⚠️ **ERROR**: Cannot reach API or timeout

### Status Codes

| Code | Meaning | When |
|------|---------|------|
| 200 | OK | Valid request processed successfully |
| 400 | Bad Request | Business logic validation failed (DTI, etc.) |
| 422 | Unprocessable Entity | Input validation failed (range, type, etc.) |
| 500 | Internal Server Error | Unexpected system error |

---

## Test Execution Checklist

- [ ] Verify MySQL is running
- [ ] Verify FastAPI server is running on port 8000
- [ ] Verify `/health` endpoint responds
- [ ] Run `python run_test_suite.py`
- [ ] All tests show PASS status
- [ ] Review generated `TEST_REPORT.json`
- [ ] Test at least 3 positive cases manually via Streamlit
- [ ] Test at least 3 negative cases manually via Streamlit
- [ ] Verify error messages are clear and helpful
- [ ] Confirm no data is corrupted in database

---

## Troubleshooting

### API Connection Error
```
Error: Cannot connect to API. Ensure FastAPI server is running on port 8000
```

**Solution**:
```bash
# Terminal 3: Start FastAPI
cd /home/ubuntu/Desktop/Loan_Approval_System
source venv/bin/activate
python api/main.py
```

### Database Connection Error
```
Error: Can't connect to MySQL server
```

**Solution**:
```bash
# Check MySQL is running
mysql -h localhost -u root -p -e "SELECT 1"

# If not running, restart
sudo service mysql restart
```

### Validation Errors Not Working
If negative tests aren't returning 422 errors, check:
1. Pydantic validators are updated to v2 syntax
2. FastAPI is restarted after code changes
3. Field types match expected ranges

### Timeout Errors
```
Error: API request timeout
```

**Solution**:
- Increase timeout in `run_test_suite.py` (line with `timeout=30`)
- Check if MCP servers are running
- Check database performance

---

## Performance Metrics

Expected execution times per test:
- Positive cases: 100-500ms (processing workflow)
- Negative cases: 50-200ms (validation only)
- Full suite: ~15-30 seconds

If tests are slower:
1. Check database connection pooling
2. Monitor MySQL performance
3. Check if MCP servers are responsive
4. Check system CPU/memory usage

---

## Test Report Analysis

After running `run_test_suite.py`, analyze `TEST_REPORT.json`:

```json
{
  "timestamp": "2026-07-03T...",
  "api_url": "http://localhost:8000/loan/evaluate",
  "total_tests": 20,
  "passed": 20,
  "failed": 0,
  "errors": 0,
  "execution_time_seconds": 15.32,
  "tests": [
    {
      "test_id": "P-001",
      "name": "Perfect Applicant",
      "status": "PASS",
      "expected_status_code": 200,
      "actual_status_code": 200,
      "expected_classification": "APPROVE",
      "actual_classification": "APPROVE",
      "execution_time_ms": 450
    },
    ...
  ]
}
```

**Key Metrics**:
- `passed / total_tests` = Success rate
- `execution_time_ms` per test reveals bottlenecks
- `actual_classification` vs `expected_classification` shows decision logic issues

---

## Continuous Testing

To run tests automatically after code changes:

```bash
#!/bin/bash
# watch_and_test.sh

while true; do
  clear
  echo "Running tests..."
  python run_test_suite.py
  echo ""
  echo "Waiting for changes... (Press Ctrl+C to stop)"
  sleep 30
done
```

Run with:
```bash
bash watch_and_test.sh
```

---

## Documentation References

- **TEST_CASES.md**: Detailed test case specifications
- **API_DOCS**: FastAPI auto-generated docs at http://localhost:8000/docs
- **DATABASE_SUMMARY.md**: Current database state
- **DEPLOYMENT.md**: Setup and configuration

---

*Testing Guide - Intelligent Loan Approval System v1.0*
*Last Updated: 2026-07-03*
