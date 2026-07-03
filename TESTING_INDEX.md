# 🎯 Interactive Testing - Complete Index

## 📍 START HERE

**Everything is ready to test!** Open your browser and go to:

### 🚀 Main Application
**URL:** http://localhost:8501

---

## 📚 Documentation Files

### 1. **INTERACTIVE_TESTING_COMPLETE.md** (START HERE)
   - Overview of all components
   - Quick start guide
   - Verification summary
   - Commands reference
   - **Best for:** Understanding what's ready

### 2. **STREAMLIT_TESTING_GUIDE.md** (SCENARIOS)
   - 3 core scenarios (APPROVE, REVIEW, REJECT)
   - Decision logic explanation
   - Credit score thresholds for applicant 138
   - Advanced test cases
   - Troubleshooting
   - **Best for:** Understanding how to test

### 3. **REJECT_TEST_RECIPES.md** (PRACTICAL)
   - 5 copy-paste recipes for REJECT
   - Exact field values to use
   - Liability amounts to add
   - Expected results
   - Step-by-step instructions
   - **Best for:** Actually testing REJECT scenarios

---

## 🔬 Test Scripts

### test_backend_fix.py
**Tests:** Credit score impact (verifies bug fix)
```bash
source venv/bin/activate
python test_backend_fix.py
```
**Output:** Shows credit score 750 → APPROVE, credit score 350 → REVIEW

---

### find_reject_threshold.py
**Tests:** Exact credit score thresholds
```bash
source venv/bin/activate
python find_reject_threshold.py
```
**Output:** 670+ = APPROVE, 650 and below = REVIEW

---

### find_reject_conditions.py
**Tests:** What causes REJECT decisions
```bash
source venv/bin/activate
python find_reject_conditions.py
```
**Output:** Shows scenarios and which ones result in REJECT

---

### find_reject_via_api.py
**Tests:** Multiple scenarios through API
```bash
source venv/bin/activate
python find_reject_via_api.py
```
**Output:** Tests 8 scenarios, shows which are APPROVE/REVIEW/REJECT

---

## 🎮 How to Test

### Quick Test (2 minutes)
```
1. Open http://localhost:8501
2. Select Applicant 138
3. Click "Evaluate Loan"
4. See: ✅ APPROVE
```

### Verify Bug Fix (5 minutes)
```
1. Open http://localhost:8501
2. Select Applicant 138
3. Set Credit Score to 750
4. Click "Evaluate Loan" → ✅ APPROVE
5. Set Credit Score to 350
6. Click "Evaluate Loan" → ⚠️ REVIEW
7. VERIFIED: Credit score changes affect decision ✓
```

### Full Scenario Testing (20 minutes)
```
Read: STREAMLIT_TESTING_GUIDE.md
Test 3 scenarios:
1. APPROVE - Easy, use defaults
2. REVIEW - Change credit score
3. REJECT - Use REJECT_TEST_RECIPES.md
```

### Deep Testing (1 hour)
```
1. Test all 5 REJECT recipes from REJECT_TEST_RECIPES.md
2. Note decision at each step
3. Verify DTI calculations
4. Test edge cases (Recipe 1 vs Recipe 5)
5. Confirm all scenarios work as documented
```

---

## 🎯 Testing Roadmap

### Phase 1: Verify System Works (5 min)
- [ ] Open Streamlit UI
- [ ] Select applicant
- [ ] Evaluate loan
- [ ] See result

### Phase 2: Verify Bug Fix (10 min)
- [ ] Test applicant 138 with credit 750 → APPROVE
- [ ] Test applicant 138 with credit 350 → REVIEW
- [ ] Confirm decision changed
- [ ] Read test_backend_fix.py output

### Phase 3: Understand Thresholds (15 min)
- [ ] Read STREAMLIT_TESTING_GUIDE.md
- [ ] Run find_reject_threshold.py
- [ ] Test credit scores: 850, 700, 650, 600, 350, 300
- [ ] Note which decisions change

### Phase 4: Test Scenarios (30 min)
- [ ] Test APPROVE scenario from guide
- [ ] Test REVIEW scenario from guide
- [ ] Test basic REJECT scenario
- [ ] Verify all work as expected

### Phase 5: Deep REJECT Testing (45 min)
- [ ] Use Recipe 1 from REJECT_TEST_RECIPES.md
- [ ] Use Recipe 2 (high DTI)
- [ ] Use Recipe 3 (poor credit + low income)
- [ ] Use Recipe 4 (unemployed)
- [ ] Use Recipe 5 (multiple factors)
- [ ] All should be ❌ REJECT

---

## 📊 Key Information

### Credit Score Impact (Applicant 138)
| Score | Decision | Risk |
|-------|----------|------|
| 850 | ✅ APPROVE | 13 |
| 750 | ✅ APPROVE | 13 |
| 700 | ✅ APPROVE | 48 |
| 670 | ✅ APPROVE | 48 |
| 650 | ⚠️ REVIEW | 70 |
| 350 | ⚠️ REVIEW | 70 |
| 300 | ⚠️ REVIEW | 70 |

**Key:** Credit score ≥ 670 = APPROVE, < 670 = REVIEW (for this applicant)

### REJECT Requirements
Need **combination of factors**:
- Poor credit (300-400) + Low income (< $40K) + High debt, OR
- Unemployed status + High debt load, OR
- Multiple severe factors

**Credit score alone:** Cannot cause REJECT (only REVIEW)

### Debt-to-Income (DTI) Thresholds
- < 36%: Good ✅
- 36-50%: OK ⚠️
- 50-70%: Concerning ⚠️
- > 70%: Critical ❌

---

## ✅ Verification Checklist

### Backend Components
- [ ] FastAPI running: `curl http://localhost:8000/health`
- [ ] Streamlit running: Open http://localhost:8501
- [ ] Test data exists: 1000 applicants shown in dropdown
- [ ] Bug fix applied: Credit score changes affect decision

### Test Data
- [ ] 1000 applicants in database
- [ ] 3 profiles distributed (APPROVE/REJECT/REVIEW)
- [ ] Credit scores range 300-850
- [ ] Income range $15K-$250K
- [ ] Employment types varied

### UI Features
- [ ] Applicant selector dropdown works
- [ ] Form fields editable
- [ ] Liabilities editor works
- [ ] Evaluate button responsive
- [ ] Results display shows decision

### Decision Logic
- [ ] APPROVE possible ✅
- [ ] REVIEW possible ⚠️
- [ ] REJECT possible ❌
- [ ] Credit score impacts decision ✅
- [ ] Income impacts decision ✅
- [ ] Employment impacts decision ✅
- [ ] Liabilities/DTI impacts decision ✅

---

## 🔧 Troubleshooting

### Service Issues

**API not responding:**
```bash
ps aux | grep "api/main.py"  # Check if running
pkill -f "python api/main.py"  # Kill
python api/main.py &  # Restart
```

**Streamlit not loading:**
```bash
ps aux | grep "streamlit"  # Check if running
pkill -f "streamlit"  # Kill
streamlit run ui/app.py &  # Restart
```

**No applicants showing:**
```bash
python verify_test_data.py  # Verify data exists
curl http://localhost:8000/applicants?limit=5  # Test API
```

### Test Issues

**Same decision for all changes:**
- Restart API (bug fix not applied)
- Check API logs: `tail -20 /tmp/api.log`

**Evaluation timeout:**
- May take 3-5 seconds
- Check all services running
- Try again

**Getting REVIEW instead of REJECT:**
- REJECT requires multiple bad factors
- Use Recipe 1 from REJECT_TEST_RECIPES.md
- Or add more liabilities to increase DTI

---

## 📱 Quick Links

| Task | Link |
|------|------|
| Main UI | http://localhost:8501 |
| API Health | http://localhost:8000/health |
| API Docs | http://localhost:8000/docs |
| Test Guide | STREAMLIT_TESTING_GUIDE.md |
| REJECT Recipes | REJECT_TEST_RECIPES.md |
| Status Overview | INTERACTIVE_TESTING_COMPLETE.md |

---

## 🎓 Learning Path

**For Users Who Want To:**

### Just test the bug fix (5 min)
→ Follow "Verify Bug Fix" in this file

### Understand the system (30 min)
→ Read: STREAMLIT_TESTING_GUIDE.md → Run: test_backend_fix.py

### Thoroughly test everything (1-2 hours)
→ Read all guides → Run all scripts → Test all recipes

### Understand decision logic (1 hour)
→ Read: STREAMLIT_TESTING_GUIDE.md "Decision Logic" section
→ Run: find_reject_threshold.py
→ Run: find_reject_conditions.py

---

## 📈 Success Indicators

You'll know everything is working when:

1. ✅ Streamlit loads and shows applicants
2. ✅ You can select an applicant and see form values
3. ✅ Clicking "Evaluate Loan" returns a decision
4. ✅ Changing credit score changes the decision
5. ✅ APPROVE, REVIEW, and REJECT decisions are possible
6. ✅ DTI affects decisions
7. ✅ Employment status affects decisions
8. ✅ All 5 REJECT recipes result in ❌ REJECT

---

## 📝 Summary

| Item | Status | Evidence |
|------|--------|----------|
| 1000 Test Records | ✅ | Dropdown shows 1000 applicants |
| Streamlit UI | ✅ | http://localhost:8501 works |
| Backend Bug Fixed | ✅ | Credit score changes affect decision |
| APPROVE Possible | ✅ | Tested with recipe |
| REVIEW Possible | ✅ | Tested multiple ways |
| REJECT Possible | ✅ | 5 recipes provided |
| All Documentation | ✅ | 3 guides + 4 scripts |

---

## 🚀 START TESTING NOW!

**Open:** http://localhost:8501

**Then read:** STREAMLIT_TESTING_GUIDE.md

**Then try:** REJECT_TEST_RECIPES.md

---

*Last Updated: July 3, 2026*
*Status: ✅ All systems ready*
*Next: Open Streamlit and start testing!*
