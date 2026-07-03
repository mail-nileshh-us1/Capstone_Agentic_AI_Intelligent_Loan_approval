# Quick Test Reference Card

**Fast lookup guide for running tests on the Loan Approval System**

---

## ⚡ 30-Second Quick Start

```bash
# Terminal
cd /home/ubuntu/Desktop/Loan_Approval_System
source venv/bin/activate
python run_test_suite.py
```

✅ Wait ~15 seconds → See results → Check `TEST_REPORT.json`

---

## 🎯 Test Everything in 5 Minutes

1. **Start all services** (4 terminals)
   ```bash
   # Terminal 1-4
   source venv/bin/activate
   python mcp_servers/applicant_mcp.py      # Terminal 1
   python mcp_servers/risk_rules_mcp.py     # Terminal 2
   python api/main.py                       # Terminal 3
   streamlit run ui/app.py                  # Terminal 4
   ```

2. **Run tests** (Terminal 5)
   ```bash
   python run_test_suite.py
   ```

3. **Check results**
   ```bash
   cat TEST_REPORT.json
   ```

---

## ✅ 10 Positive Test Cases (Should APPROVE)

| # | Income | Credit | Loan | Age | Result |
|---|--------|--------|------|-----|--------|
| P-001 | $200k | 800 | $50k | 35 | ✅ APPROVE |
| P-002 | $120k | 750 | $35k | 40 | ✅ APPROVE |
| P-003 | $250k | 780 | $60k | 45 | ✅ APPROVE |
| P-004 | $50k | 700 | $100 | 25 | ✅ APPROVE |
| P-005 | $60k | 720 | $15k | 22 | ✅ APPROVE |
| P-006 | $150k | 785 | $40k | 72 | ✅ REVIEW |
| P-007 | $300k | 770 | $125k | 38 | ✅ APPROVE |
| P-008 | $95k | 740 | $25k | 33 | ✅ APPROVE |
| P-009 | $45k | 710 | $8k | 18 | ✅ REVIEW |
| P-010 | $180k | 750 | $30k | 100 | ✅ VARY |

---

## ❌ 10 Negative Test Cases (Should REJECT)

| # | Issue | Error Code | Expected |
|----|-------|-----------|----------|
| N-001 | Loan > 5x Monthly | 400 | ❌ DTI Error |
| N-002 | Credit < 300 | 422 | ❌ Validation |
| N-003 | Credit > 850 | 422 | ❌ Validation |
| N-004 | Age < 18 | 422 | ❌ Age Error |
| N-005 | Age > 100 | 422 | ❌ Age Error |
| N-006 | Income = 0 | 422 | ❌ Income Error |
| N-007 | Income < 0 | 422 | ❌ Income Error |
| N-008 | Loan = 0 | 422 | ❌ Loan Error |
| N-009 | Tenure = 0 | 422 | ❌ Tenure Error |
| N-010 | Tenure > 600 | 422 | ❌ Tenure Error |

---

## 🔌 Manual Test (Streamlit)

```
http://localhost:8501

Enter: Income=$200k, Credit=800, Loan=$50k, Age=35
Click: 🔍 Evaluate Loan
Result: Should show ✅ APPROVE
```

---

## 🌐 API Test (cURL)

```bash
# Should APPROVE
curl -X POST http://localhost:8000/loan/evaluate \
  -H "Content-Type: application/json" \
  -d '{"applicant_id":1,"age":35,"income":200000,"employment_type":"employed","credit_score":800,"loan_amount":50000,"tenure_months":60,"existing_liabilities":[],"location":"NYC"}'

# Should ERROR
curl -X POST http://localhost:8000/loan/evaluate \
  -H "Content-Type: application/json" \
  -d '{"applicant_id":1,"age":35,"income":60000,"employment_type":"employed","credit_score":750,"loan_amount":40000,"tenure_months":60,"existing_liabilities":[],"location":"NYC"}'
```

---

## 📊 Health Check

```bash
# API Running?
curl http://localhost:8000/health

# Database Connected?
mysql -h localhost -u root -pTek@12345 -e "SELECT 1 FROM ApplicantDB.applicants LIMIT 1"
```

---

## 📈 Test Reports

After running tests, check:
```bash
cat TEST_REPORT.json | grep -E "total_tests|passed|failed|success"
```

Expected output:
```
"total_tests": 20,
"passed": 20,
"failed": 0,
"errors": 0,
```

---

## 🐛 Common Issues

### Tests Won't Run
```bash
# API not running?
python api/main.py

# API not responding?
curl http://localhost:8000/health

# Wrong Python env?
source venv/bin/activate
```

### Wrong Results
```bash
# Restart API
# Check database
mysql -h localhost -u root -pTek@12345 ApplicantDB -e "SELECT COUNT(*) FROM applicants"

# Should return 10
```

### Timeout
```bash
# Check MCP servers are running
ps aux | grep mcp

# Restart them if needed
```

---

## 📁 Test Files

| File | Purpose |
|------|---------|
| `TEST_CASES.md` | All 23 test cases with full details |
| `TESTING_GUIDE.md` | Step-by-step guide (4 methods) |
| `run_test_suite.py` | Automated runner |
| `TEST_REPORT.json` | Generated results |
| `QUICK_TEST_REFERENCE.md` | This file (quick lookup) |

---

## ⏱️ Expected Times

| Task | Time |
|------|------|
| Run full test suite | 15-30s |
| Manual test via UI | 2-5 min |
| Single API call | <1s |
| Generate report | Auto |
| Review results | 2-5 min |

---

## ✨ Test Success Indicators

- ✅ P-001 to P-010 all show PASS
- ✅ N-001 to N-010 all show PASS (errors expected)
- ✅ Success Rate: 100%
- ✅ No timeout errors
- ✅ Clear error messages
- ✅ Consistent results across runs

---

## 🚀 Command Cheat Sheet

```bash
# Start services
python mcp_servers/applicant_mcp.py      # Terminal 1
python mcp_servers/risk_rules_mcp.py     # Terminal 2
python api/main.py                       # Terminal 3
streamlit run ui/app.py                  # Terminal 4

# Run tests
python run_test_suite.py                 # Terminal 5

# Check results
cat TEST_REPORT.json                     # View report
curl http://localhost:8000/health        # API health

# Database
mysql -h localhost -u root -pTek@12345   # Connect to MySQL
USE ApplicantDB;                         # Select DB
SELECT COUNT(*) FROM applicants;         # Count records
```

---

## 📞 Help

- **Test doc errors?** → Check `TEST_CASES.md`
- **How to run tests?** → Check `TESTING_GUIDE.md`
- **Test failed?** → Check `TEST_REPORT.json`
- **API not working?** → Check terminal for errors

---

**Print this page for quick reference during testing!**

*Quick Test Reference Card v1.0*
*Last Updated: 2026-07-03*
