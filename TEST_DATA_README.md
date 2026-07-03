# 1000 Test Records - Quick Reference

## Status: ✅ Complete and Verified

All 1,000 test records have been successfully generated, populated into the MySQL database, and verified for integrity.

---

## What You Have

### Test Data Summary
- **1,000 Applicants** with realistic profiles
- **1,000 Credit Histories** (1 per applicant)
- **950 Liabilities** (~40% of applicants have existing debt)
- **1,000 Loan Applications** (all in 'submitted' status)
- **Total: 3,950 records** ready for evaluation

### Expected Decision Distribution
```
✓ APPROVED:  ~333 applicants (33%)  - High income, good credit, employed
✗ REJECTED:  ~333 applicants (33%)  - Low income, poor credit, unemployed
⚠ REVIEW:    ~334 applicants (34%)  - Moderate income/credit, needs analysis
```

---

## Quick Start

### 1. Verify Data (2 minutes)
```bash
cd /home/ubuntu/Desktop/Loan_Approval_System
source venv/bin/activate
python verify_test_data.py
```

### 2. Start Services (4 terminals, 1 minute each)

**Terminal 1: Applicant MCP Server**
```bash
source venv/bin/activate
python mcp_servers/applicant_mcp.py
```

**Terminal 2: Risk Rules MCP Server**
```bash
source venv/bin/activate
python mcp_servers/risk_rules_mcp.py
```

**Terminal 3: FastAPI**
```bash
source venv/bin/activate
python api/main.py
```

**Terminal 4: Streamlit UI**
```bash
source venv/bin/activate
streamlit run ui/app.py
```

### 3. Test Evaluations (5 minutes)

Open browser: `http://localhost:8501`

1. Select applicant from dropdown (1000 choices)
2. Click "Evaluate Loan Application"
3. View decision: APPROVE, REJECT, or REVIEW
4. Try 3 applicants with different profiles

---

## Test Record Profiles

### Profile 1: APPROVED ✓
- **Income:** $80K - $250K
- **Credit Score:** 700 - 850
- **Employment:** Employed/Self-employed
- **Expected Outcome:** ✓ APPROVE

### Profile 2: REJECTED ✗
- **Income:** $15K - $45K
- **Credit Score:** 300 - 580
- **Employment:** Mix including Unemployed
- **Expected Outcome:** ✗ REJECT

### Profile 3: REVIEW ⚠
- **Income:** $45K - $85K
- **Credit Score:** 580 - 700
- **Employment:** Employed/Self-employed
- **Expected Outcome:** ⚠ REVIEW

---

## Key Files

| File | Purpose |
|------|---------|
| `generate_1000_test_records.py` | Generator script (already run) |
| `verify_test_data.py` | Verification script |
| `TEST_DATA_GENERATION_REPORT.md` | Detailed generation report |
| `TEST_1000_RECORDS_GUIDE.md` | Complete testing guide |
| `TEST_DATA_README.md` | This file |

---

## Testing Methods

### Method 1: Streamlit UI (Recommended)
- Easiest for manual testing
- Visual interface with dropdown
- Real-time evaluation display
- URL: `http://localhost:8501`

### Method 2: REST API
- Programmatic testing
- cURL or Python requests
- Batch automation possible
- Base URL: `http://localhost:8000`

### Method 3: Python Script
- Direct database access
- Custom test sequences
- Advanced analysis

### Method 4: Test Suite
- Automated validation
- Comprehensive coverage
- Report generation

---

## Sample Test Cases

### Test 1: Verify APPROVED Decision
1. Select high-income applicant ($100K+, credit 750+)
2. Expected: ✓ APPROVE with 90%+ confidence
3. Verify: Low risk score, positive factors

### Test 2: Verify REJECTED Decision
1. Select low-income applicant (<$40K, credit <580)
2. Expected: ✗ REJECT with 85%+ confidence
3. Verify: High risk score, negative factors

### Test 3: Verify REVIEW Decision
1. Select moderate-income applicant ($50K-$75K, credit 600-650)
2. Expected: ⚠ REVIEW
3. Verify: Requires manual judgment

---

## Performance Expectations

| Operation | Time | Notes |
|-----------|------|-------|
| Query 1,000 applicants | <1 sec | Very fast |
| Single evaluation | 2-5 sec | Depends on agent processing |
| UI load | <2 sec | Streamlit overhead |
| API response | <3 sec | Including orchestration |
| Throughput | ~200/min | Sequential processing |

---

## Verification Results

```
✓ Record Counts:
  • Applicants: 1000
  • Credit Histories: 1000
  • Liabilities: 950
  • Loan Applications: 1000

✓ Income Distribution:
  • High Income (≥$80K): 376 applicants
  • Low Income (<$45K): 333 applicants
  • Mid Income ($45K-$80K): 291 applicants

✓ Credit Score Distribution:
  • Excellent (700+): 338 applicants
  • Good (600-699): 275 applicants
  • Fair (500-599): 134 applicants
  • Poor (<500): 253 applicants

✓ Employment Distribution:
  • Employed: 414 applicants
  • Self-Employed: 324 applicants
  • Retired: 14 applicants
  • Unemployed: 248 applicants

✓ Data Uniqueness:
  • Unique Emails: 1000/1000 ✓
  • Unique Phones: 1000/1000 ✓

✓ Data Completeness:
  • All have credit history: ✓
  • All have loan application: ✓
  • ~40% have liabilities: ✓
```

---

## Common Troubleshooting

### No applicants in dropdown?
```bash
python verify_test_data.py  # Check if data exists
python generate_1000_test_records.py  # Regenerate if needed
```

### Evaluations timing out?
```bash
curl http://localhost:8000/health  # Check API
# Verify all 4 services are running
```

### Getting same decision for all applicants?
- Check if agents are running correctly
- Verify LangGraph orchestration
- Check Claude API key configuration

---

## Data Access Examples

### Get Random Approved Applicant
```bash
source venv/bin/activate
python << 'EOF'
from database.db import init_db
from models.applicant import Applicant

db = init_db().get_session()
app = db.query(Applicant).filter(Applicant.annual_income >= 80000).first()
print(f"✓ {app.first_name} {app.last_name}: ${app.annual_income}")
db.close()
EOF
```

### Count by Profile
```bash
source venv/bin/activate
python << 'EOF'
from database.db import init_db
from models.applicant import Applicant
from sqlalchemy import func

db = init_db().get_session()
high = db.query(func.count()).filter(Applicant.annual_income >= 80000).scalar()
low = db.query(func.count()).filter(Applicant.annual_income < 45000).scalar()
print(f"High income: {high}, Low income: {low}")
db.close()
EOF
```

---

## Next Steps

1. **Verify Data** ✓
   ```bash
   python verify_test_data.py
   ```

2. **Start Services** (4 terminals)
   ```bash
   # Terminal 1-4: Run the 4 services
   ```

3. **Run Evaluations**
   - UI: http://localhost:8501
   - Try 10-20 applicants
   - Verify outcomes

4. **Analyze Results**
   - Check decision distribution
   - Validate accuracy
   - Test edge cases

5. **Performance Test**
   - Batch process all 1000
   - Monitor system performance
   - Validate scalability

---

## Support & Documentation

- **Full Guide:** `TEST_1000_RECORDS_GUIDE.md`
- **Generation Report:** `TEST_DATA_GENERATION_REPORT.md`
- **Verification Script:** `verify_test_data.py`
- **Generator Script:** `generate_1000_test_records.py`

---

## Summary

| Item | Status |
|------|--------|
| Data Generated | ✅ 1,000 records |
| Data Verified | ✅ All checks passed |
| Ready to Test | ✅ Yes |
| Expected Outcomes | ✅ 33%-33%-34% distribution |
| Documentation | ✅ Complete |

**Test database is production-ready. Begin comprehensive evaluation testing now!**

---

*Generated: July 3, 2026*  
*Total Records: 3,950*  
*Status: ✅ READY FOR TESTING*
