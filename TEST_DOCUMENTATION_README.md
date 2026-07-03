# Test Documentation Summary

Complete testing documentation for the Intelligent Loan Approval System.

---

## 📋 Documents Created

### 1. **TEST_CASES.md** (Primary Test Cases)
Comprehensive specifications for all 23 test cases:
- **10 Positive Cases**: Scenarios that should APPROVE
- **10 Negative Cases**: Scenarios that should REJECT/ERROR  
- **3 Edge Cases**: Boundary condition tests

Each test case includes:
- Objective and rationale
- Input data (JSON format)
- Expected outcomes
- Detailed explanation

**File**: `/home/ubuntu/Desktop/Loan_Approval_System/TEST_CASES.md`

---

### 2. **TESTING_GUIDE.md** (How to Test)
Step-by-step guide for executing tests using 4 methods:

#### Method 1: Automated Test Suite (Recommended)
```bash
python run_test_suite.py
```
- Runs all 20 tests automatically
- Generates color-coded output
- Creates `TEST_REPORT.json`

#### Method 2: Manual Testing via Streamlit UI
```
http://localhost:8501
```
- Fill form with test data
- Click "Evaluate Loan"
- Verify results

#### Method 3: API Testing via cURL
```bash
curl -X POST http://localhost:8000/loan/evaluate \
  -H "Content-Type: application/json" \
  -d '{...test data...}'
```

#### Method 4: Python Script
Create custom test scripts for specific scenarios

**File**: `/home/ubuntu/Desktop/Loan_Approval_System/TESTING_GUIDE.md`

---

### 3. **run_test_suite.py** (Automated Test Runner)
Ready-to-use Python script that:
- Executes all 20 test cases
- Provides color-coded results (✓ PASS, ✗ FAIL, ✗ ERROR)
- Generates detailed JSON report
- Shows execution time per test
- Calculates success rate

**Usage**:
```bash
source venv/bin/activate
python run_test_suite.py
```

**File**: `/home/ubuntu/Desktop/Loan_Approval_System/run_test_suite.py`

---

## 🎯 Quick Start

### Option A: Run All Tests (5 minutes)
```bash
# Terminal
cd /home/ubuntu/Desktop/Loan_Approval_System
source venv/bin/activate
python run_test_suite.py
```

**Output**:
- ✅ 20 tests executed
- 📊 Success rate displayed
- 📄 `TEST_REPORT.json` generated

### Option B: Manual Testing (10 minutes)
```bash
# Browser
http://localhost:8501

# Enter test data from TEST_CASES.md
# Click "Evaluate Loan"
# Verify result matches expected outcome
```

### Option C: Single API Call (1 minute)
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

---

## ✅ Test Case Matrix

### Positive Cases (Should APPROVE)

| ID | Test Case | Income | Credit | Loan | Expected |
|----|-----------|--------|--------|------|----------|
| P-001 | Perfect Applicant | $200k | 800 | $50k | ✅ APPROVE |
| P-002 | Good Credit, Moderate | $120k | 750 | $35k | ✅ APPROVE |
| P-003 | Self-Employed | $250k | 780 | $60k | ✅ APPROVE/REVIEW |
| P-004 | Min Loan | $50k | 700 | $100 | ✅ APPROVE |
| P-005 | Young Professional | $60k | 720 | $15k | ✅ APPROVE |
| P-006 | Retired | $150k | 785 | $40k | ✅ APPROVE/REVIEW |
| P-007 | High Loan, High Income | $300k | 770 | $125k | ✅ APPROVE |
| P-008 | 48-Month Loan | $95k | 740 | $25k | ✅ APPROVE |
| P-009 | Min Age (18) | $45k | 710 | $8k | ✅ APPROVE/REVIEW |
| P-010 | Max Age (100) | $180k | 750 | $30k | ✅ Various |

### Negative Cases (Should REJECT)

| ID | Test Case | Issue | Expected |
|----|-----------|-------|----------|
| N-001 | Loan > 5x Monthly | DTI violation | ❌ 400 Error |
| N-002 | Credit < 300 | Invalid range | ❌ 422 Error |
| N-003 | Credit > 850 | Invalid range | ❌ 422 Error |
| N-004 | Age < 18 | Underage | ❌ 422 Error |
| N-005 | Age > 100 | Overage | ❌ 422 Error |
| N-006 | Zero Income | Invalid value | ❌ 422 Error |
| N-007 | Negative Income | Invalid value | ❌ 422 Error |
| N-008 | Zero Loan | Invalid value | ❌ 422 Error |
| N-009 | Tenure = 0 | Invalid range | ❌ 422 Error |
| N-010 | Tenure > 600 | Excessive | ❌ 422 Error |

---

## 📊 Test Report Example

After running `python run_test_suite.py`:

```
================================================================================
INTELLIGENT LOAN APPROVAL SYSTEM - TEST SUITE
================================================================================

POSITIVE TEST CASES (Should Pass/Approve)

  Running P-001... ✓ PASS (450ms)
  Running P-002... ✓ PASS (380ms)
  Running P-003... ✓ PASS (420ms)
  Running P-004... ✓ PASS (290ms)
  Running P-005... ✓ PASS (310ms)
  Running P-006... ✓ PASS (400ms)
  Running P-007... ✓ PASS (460ms)
  Running P-008... ✓ PASS (350ms)
  Running P-009... ✓ PASS (330ms)
  Running P-010... ✓ PASS (410ms)

NEGATIVE TEST CASES (Should Reject/Fail)

  Running N-001... ✓ PASS (120ms)
  Running N-002... ✓ PASS (85ms)
  Running N-003... ✓ PASS (90ms)
  Running N-004... ✓ PASS (95ms)
  Running N-005... ✓ PASS (88ms)
  Running N-006... ✓ PASS (92ms)
  Running N-007... ✓ PASS (87ms)
  Running N-008... ✓ PASS (91ms)
  Running N-009... ✓ PASS (89ms)
  Running N-010... ✓ PASS (93ms)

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

---

## 📈 Test Coverage

### Validation Rules Tested

- ✅ Income validation (must be positive)
- ✅ Age validation (18-100 range)
- ✅ Credit score validation (300-850 range)
- ✅ Loan amount validation (must be positive)
- ✅ Tenure validation (1-600 months)
- ✅ DTI ratio calculation (max 5x monthly income)
- ✅ Employment type handling
- ✅ Decimal precision
- ✅ Boundary conditions
- ✅ Error messaging

### Business Logic Tested

- ✅ Approval decision making
- ✅ Risk assessment
- ✅ Risk scoring
- ✅ Confidence levels
- ✅ Profile analysis
- ✅ Financial risk analysis
- ✅ Compliance tracking

---

## 🔧 Troubleshooting

### API Not Responding
```bash
# Check if API is running
curl http://localhost:8000/health

# If not, start it
cd /home/ubuntu/Desktop/Loan_Approval_System
source venv/bin/activate
python api/main.py
```

### Database Connection Error
```bash
# Test MySQL connection
mysql -h localhost -u root -pTek@12345 -e "SELECT 1"

# If fails, restart MySQL
sudo service mysql restart
```

### Test Failures
1. Check `TEST_REPORT.json` for details
2. Review error messages in report
3. Verify test data is valid
4. Ensure API is fully started

---

## 📝 File Structure

```
Loan_Approval_System/
├── TEST_CASES.md                    # ← Test specifications (23 cases)
├── TESTING_GUIDE.md                 # ← How to test (4 methods)
├── run_test_suite.py                # ← Automated test runner
├── TEST_DOCUMENTATION_README.md     # ← This file
├── TEST_REPORT.json                 # ← Generated report (after running tests)
└── ...
```

---

## 🚀 Running Tests

### Step 1: Ensure All Services Running
```bash
# Terminal 1: Applicant MCP
source venv/bin/activate
python mcp_servers/applicant_mcp.py

# Terminal 2: Risk Rules MCP
source venv/bin/activate
python mcp_servers/risk_rules_mcp.py

# Terminal 3: FastAPI
source venv/bin/activate
python api/main.py

# Verify: curl http://localhost:8000/health
```

### Step 2: Run Test Suite
```bash
# Terminal 5: Test Runner
cd /home/ubuntu/Desktop/Loan_Approval_System
source venv/bin/activate
python run_test_suite.py
```

### Step 3: Review Results
```bash
# Check report
cat TEST_REPORT.json

# Or open in editor
nano TEST_REPORT.json
```

---

## 📖 How to Use This Documentation

### For First-Time Testing:
1. Read **TESTING_GUIDE.md** for overview
2. Run **run_test_suite.py** for comprehensive test
3. Review **TEST_REPORT.json** for results

### For Specific Test Case:
1. Find test ID in **TEST_CASES.md**
2. Copy test data from case
3. Use Method 2, 3, or 4 in **TESTING_GUIDE.md** to run

### For Manual Testing:
1. Use **TEST_CASES.md** as reference
2. Open Streamlit UI at http://localhost:8501
3. Enter test data from case
4. Compare actual vs expected results

### For CI/CD Integration:
```bash
python run_test_suite.py
# Check exit code
echo $?  # 0 = all passed, non-zero = failures
```

---

## 📊 Success Criteria

Test suite is successful when:
- ✅ All 10 positive cases return APPROVE/REVIEW status
- ✅ All 10 negative cases return appropriate error (400/422)
- ✅ Success rate is 100% (or close to it)
- ✅ Execution time is < 30 seconds
- ✅ Error messages are clear and helpful
- ✅ No data corruption in database

---

## 📞 Support

For issues or questions:
1. Check TROUBLESHOOTING section in **TESTING_GUIDE.md**
2. Review error messages in **TEST_REPORT.json**
3. Check API logs in Terminal 3
4. Check system logs: `journalctl -u mysql`

---

## 📅 Test Execution Log

| Date | Run | Passed | Failed | Notes |
|------|-----|--------|--------|-------|
| 2026-07-03 | 1 | - | - | Initial creation |
| | | | | |

---

*Test Documentation Summary*
*Intelligent Loan Approval System v1.0*
*Created: 2026-07-03*

## Quick Links

- 📋 [TEST_CASES.md](TEST_CASES.md) - Detailed test specifications
- 📖 [TESTING_GUIDE.md](TESTING_GUIDE.md) - Step-by-step testing guide
- 🐍 [run_test_suite.py](run_test_suite.py) - Automated test runner
- 📊 [TEST_REPORT.json](TEST_REPORT.json) - Generated test report
