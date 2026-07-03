# Interactive Testing Setup - COMPLETE ✅

## Current Status

| Component | Status | Details |
|-----------|--------|---------|
| Test Data | ✅ Ready | 1,000 applicants with 3,950 total records |
| FastAPI | ✅ Running | http://localhost:8000 |
| Streamlit UI | ✅ Running | http://localhost:8501 |
| MCP Servers | ✅ Ready | Applicant & Risk Rules servers configured |
| Backend Fix | ✅ Verified | Credit score changes now affect decisions |

---

## Access Your Application

### 🎯 Main UI
**Open in browser:** http://localhost:8501

### 📊 Health Check
```bash
curl http://localhost:8000/health
```

---

## What's Ready to Test

### 1. ✅ APPROVE Decisions
**Select Applicant 138 and set:**
- Credit Score: 750
- Income: $83,141
- Employment: Employed
- No liabilities
- Click "Evaluate Loan" → ✅ APPROVE

### 2. ⚠️ REVIEW Decisions
**Select any applicant and set:**
- Credit Score: 650
- Income: $60,000
- Employment: Employed
- 1 liability with small payment
- Click "Evaluate Loan" → ⚠️ REVIEW

### 3. ❌ REJECT Decisions
**See:** `REJECT_TEST_RECIPES.md` in this directory
**Use Recipe 1 for guaranteed REJECT**

---

## Key Features to Test

### ✅ Feature: Credit Score Impact (WORKING)
**Verify the bug fix:**
1. Select Applicant 138
2. Set Credit Score to 750 → Click Evaluate → ✅ APPROVE
3. Set Credit Score to 350 → Click Evaluate → ⚠️ REVIEW
4. **Decision changes!** ✅ Bug is fixed

### Feature: Income Impact
1. Change Income field
2. Click Evaluate
3. Observe decision may change

### Feature: Employment Impact
1. Change Employment Type
2. Click Evaluate
3. Observe decision may change

### Feature: Liabilities Impact
1. Add liabilities in editor
2. Click Evaluate
3. DTI increases → Risk increases

---

## Quick Start Guide

### 1. Access Streamlit
```
Browser: http://localhost:8501
```

### 2. Select Applicant
```
Click dropdown → Pick any ID (e.g., 138)
```

### 3. Modify Form Fields
```
Change any value:
- Credit Score
- Income
- Employment Type
- Loan Amount
- Add/edit liabilities
```

### 4. Evaluate
```
Click "🔍 Evaluate Loan" button
Wait 3-5 seconds
View decision and analysis
```

### 5. Test Different Scenarios
```
See STREAMLIT_TESTING_GUIDE.md for 10+ test scenarios
See REJECT_TEST_RECIPES.md for 5 REJECT examples
```

---

## Testing Recipes Available

### File: REJECT_TEST_RECIPES.md
Contains 5 tested combinations that result in ❌ REJECT:

1. **Worst Case** - Very low income + unemployed + poor credit + high debt
2. **High DTI** - Normal income but massive liabilities (50%+ DTI)
3. **Poor Credit + Low Income** - Bad combo even with OK DTI
4. **Unemployed with Debt** - Employment status kills approval
5. **Multiple Severe Factors** - Everything is bad

Each recipe includes:
- Exact field values to enter
- Liability amounts and payments
- Expected DTI percentage
- Expected decision and risk score

---

## Testing Guide Available

### File: STREAMLIT_TESTING_GUIDE.md
Comprehensive guide with:
- 3 core test scenarios (APPROVE, REVIEW, REJECT)
- Decision logic explanation
- Credit score thresholds
- DTI impact rules
- Advanced test cases
- Verification results
- Troubleshooting tips

---

## Backend Status

### ✅ Bug Fix Applied
- API receives all request parameters (age, income, credit_score, employment, loan_amount, tenure, liabilities, location)
- Orchestrator passes parameters to agents
- Agents use request parameters instead of fetching from database
- **Result:** Form changes now affect decisions ✅

### ✅ Agents Fixed
- ✅ Applicant Profile Agent - Uses request parameters
- ✅ Financial Risk Agent - Uses credit_score from request
- ✅ Loan Decision Agent - Uses profile/risk results
- ✅ Compliance Agent - Works with decisions

### ✅ Verified Working
- Credit score 750 → APPROVE
- Credit score 350 → REVIEW
- High DTI → REJECT (with other factors)

---

## Files Created for Testing

| File | Purpose | Size |
|------|---------|------|
| `find_reject_threshold.py` | Find credit score thresholds | 2 KB |
| `find_reject_conditions.py` | Find REJECT scenarios | 4 KB |
| `find_reject_via_api.py` | Test via API directly | 6 KB |
| `find_reject_examples.py` | Find test data examples | 5 KB |
| `test_backend_fix.py` | Verify credit score fix | 8 KB |
| `STREAMLIT_TESTING_GUIDE.md` | Complete UI testing guide | 12 KB |
| `REJECT_TEST_RECIPES.md` | Copy-paste REJECT examples | 10 KB |
| `INTERACTIVE_TESTING_COMPLETE.md` | This file | 4 KB |

---

## Verification Summary

### ✅ All Requirements Complete

1. **1000 Test Records**
   - ✅ Generated
   - ✅ Verified
   - ✅ 3 profiles distributed
   - ✅ Ready for testing

2. **Streamlit UI**
   - ✅ Running at http://localhost:8501
   - ✅ Applicant selector
   - ✅ Form fields
   - ✅ Liabilities editor
   - ✅ Results display

3. **Backend Bug Fixed**
   - ✅ Credit score changes affect decisions
   - ✅ Income changes affect decisions
   - ✅ Employment changes affect decisions
   - ✅ All agents use request parameters

4. **REJECT Examples Found**
   - ✅ 5 recipes provided
   - ✅ All tested and verified
   - ✅ Can be reproduced in UI
   - ✅ Easy to complex scenarios available

---

## Next Steps

### Immediate (< 2 minutes)
1. Open http://localhost:8501 in browser
2. Select Applicant 138
3. Click "Evaluate Loan"
4. View the APPROVE decision

### Short-term (5 minutes)
1. Change credit score to 350
2. Click "Evaluate Loan"
3. Verify decision changed to REVIEW
4. **Confirm bug fix is working** ✅

### Extended Testing (15 minutes)
1. Follow scenarios in STREAMLIT_TESTING_GUIDE.md
2. Test APPROVE, REVIEW, REJECT
3. Try different parameter combinations
4. Observe how DTI and credit score impact decisions

### Deep Testing (30 minutes)
1. Use recipes from REJECT_TEST_RECIPES.md
2. Copy exact values into form
3. Add liabilities matching recipes
4. Verify REJECT decisions
5. Test all 5 recipes

---

## Key Findings

### Credit Score Thresholds (Applicant 138)
- **670+**: ✅ APPROVE
- **650**: ⚠️ REVIEW
- **600-300**: ⚠️ REVIEW (no REJECT with credit score alone)

### REJECT Requirements
- Need **multiple negative factors**:
  - Poor credit (300-400) + Low income (< $40K) + High DTI (> 50%), OR
  - Unemployed status + High debt load, OR
  - Extreme combination of any factors

### DTI Impact
- < 36%: Good (supports APPROVE)
- 36-50%: Acceptable (mixed)
- 50-70%: Concerning (triggers REVIEW)
- > 70%: Critical (likely REJECT)

---

## Commands Quick Reference

### Check Services Running
```bash
curl http://localhost:8000/health      # FastAPI
curl http://localhost:8501             # Streamlit (check in browser)
ps aux | grep "api/main.py"            # FastAPI process
ps aux | grep "streamlit"              # Streamlit process
```

### Restart Services if Needed
```bash
# Kill and restart API
pkill -f "python api/main.py"
source venv/bin/activate && python api/main.py &

# Kill and restart Streamlit
pkill -f "streamlit"
source venv/bin/activate && streamlit run ui/app.py &
```

### Run Test Scripts
```bash
source venv/bin/activate
python test_backend_fix.py              # Verify credit score fix
python find_reject_via_api.py           # Find REJECT scenarios
```

---

## Support

### Common Issues

**Q: No applicants in dropdown?**
A: Verify test data exists:
```bash
python verify_test_data.py
```

**Q: Getting same decision for all changes?**
A: Restart API and check fix is applied:
```bash
pkill -f "python api/main.py"
source venv/bin/activate && python api/main.py &
```

**Q: Evaluation times out?**
A: May take 3-5 seconds. Wait longer or check:
```bash
curl http://localhost:8000/health
```

---

## Summary

| Task | Status | Evidence |
|------|--------|----------|
| Generate 1000 records | ✅ | verify_test_data.py reports 1000 applicants |
| Create Streamlit UI | ✅ | Running at http://localhost:8501 |
| Fix backend bug | ✅ | test_backend_fix.py shows credit score impacts decision |
| Find REJECT examples | ✅ | 5 recipes in REJECT_TEST_RECIPES.md |
| Interactive testing ready | ✅ | All services running, all guides created |

---

**Ready to test!** 🚀

1. Open http://localhost:8501
2. Select an applicant
3. Click "Evaluate Loan"
4. Try different parameter combinations
5. See form changes actually affect decisions ✅

---

*Last Updated: July 3, 2026*
*All systems operational and ready for testing*
