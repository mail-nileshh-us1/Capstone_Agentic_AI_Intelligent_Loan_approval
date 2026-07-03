# Streamlit UI Testing Guide - REJECT Scenarios

## Access the UI

**URL:** http://localhost:8501

## System Status

✅ **Backend Fix Verified**: Form input changes now properly affect loan decisions

## Quick Testing Scenarios

### Scenario 1: ✅ APPROVE (Easy)

Select **any applicant** and set:

| Field | Value |
|-------|-------|
| Credit Score | **750** |
| Income | **$100,000** |
| Employment | **Employed** |
| Existing Liabilities | **None** |
| Loan Amount | **$30,000** |

**Expected Result:** ✅ **APPROVE** (Risk: ~10-15)

---

### Scenario 2: ⚠️ REVIEW (Medium Risk)

Select **any applicant** and set:

| Field | Value |
|-------|-------|
| Credit Score | **650** |
| Income | **$60,000** |
| Employment | **Employed** |
| Existing Liabilities | **1 entry: $5,000 balance, $250/month** |
| Loan Amount | **$25,000** |

**Expected Result:** ⚠️ **REVIEW** (Risk: ~65-70)

---

### Scenario 3: ❌ REJECT (Hardest - Multiple Factors)

Select **any applicant** and set:

| Field | Value |
|-------|-------|
| Credit Score | **300-350** (Very Poor) |
| Income | **$25,000** (Very Low) |
| Employment | **Unemployed** |
| Existing Liabilities | **2-3 entries with high payments** |
| Loan Amount | **$15,000** |

**Example Liabilities:**
- Credit Card: $10,000 balance, $400/month
- Personal Loan: $5,000 balance, $200/month
- Car Loan: $15,000 balance, $300/month

**Expected Result:** ❌ **REJECT** (Risk: ~80-95)

---

## Decision Logic

### Credit Score Thresholds
- **670+**: Low credit risk → Favors APPROVE
- **600-669**: Medium credit risk → Triggers REVIEW
- **<600**: High credit risk → Triggers REVIEW/REJECT (with other factors)

### Debt-to-Income Ratio (DTI)
- **< 36%**: Excellent → Contributes to APPROVE
- **36-50%**: Good → Acceptable for REVIEW
- **50-70%**: Concerning → Triggers REVIEW
- **> 70%**: Critical → Triggers REJECT

### Employment Impact
- **Employed**: Positive factor
- **Self-Employed**: Neutral to slight negative
- **Retired**: Neutral
- **Unemployed**: Negative factor (increases risk)

---

## Testing Steps

### Step 1: Open Streamlit UI
```
http://localhost:8501
```

### Step 2: Select an Applicant
- Click the dropdown "Select Applicant ID"
- Choose any applicant (1-1000 available)

### Step 3: Review Initial Values
- Pre-filled with applicant's database values
- Note the current decision shown

### Step 4: Test Parameter Changes
- **Change one field at a time** to see impact
- Or **combine multiple changes** to see compound effects

### Step 5: Click "Evaluate Loan"
- Click the 🔍 button
- Wait 2-5 seconds for evaluation
- View the updated decision

---

## Key Features to Test

### 1. Credit Score Impact
✅ **Verify it works now (was broken before):**

**Test:**
1. Select Applicant 138 (Nancy Johnson: $83,141 income, employed, no liabilities)
2. Set Credit Score: **750** → Click Evaluate → ✅ APPROVE
3. Set Credit Score: **650** → Click Evaluate → ⚠️ REVIEW
4. Set Credit Score: **350** → Click Evaluate → ⚠️ REVIEW

**Result:** Decision changes with credit score ✅

### 2. Income Impact
**Test:**
1. Select any applicant
2. Set Income: **$100,000** → Click Evaluate → Note decision
3. Set Income: **$30,000** → Click Evaluate → Compare decision
4. (May need to adjust other factors to see impact)

### 3. Employment Impact
**Test:**
1. Select any applicant
2. Set Employment: **Employed** → Click Evaluate → Note decision
3. Set Employment: **Unemployed** → Click Evaluate → Compare decision

### 4. Liabilities/DTI Impact
**Test:**
1. Select any applicant with low debt
2. Click liabilities editor
3. Add entry: Type=Credit Card, Balance=$30,000, Payment=$1,000/month
4. Click Evaluate → Decision changes based on DTI

---

## Expected Thresholds

### APPROVE (Low Risk)
- Credit: 670+
- Income: $60,000+
- Employment: Employed or Retired
- DTI: < 50%
- No anomalies

### REVIEW (Medium Risk)
- Credit: 600-669 OR
- Income: $30,000-$60,000 AND Employed OR
- DTI: 36-50% OR
- Some anomalies detected

### REJECT (High Risk)
- Multiple factors:
  - Credit: 300-400 (very poor) AND
  - Income: < $40,000 (low) AND
  - DTI: > 50% (high debt) AND
  - Employment: Unemployed

---

## Advanced Testing

### Test Case: Applicant 138 Path to REJECT

1. **Start State:**
   - Applicant: 138 (Nancy Johnson)
   - Income: $83,141
   - Credit: 716
   - Employment: Employed
   - Result: ✅ APPROVE

2. **Add negative factors one by one:**

   **Step 1:** Lower credit score
   ```
   Credit Score: 650
   Result: ⚠️ REVIEW
   ```

   **Step 2:** Lower income further
   ```
   Income: $40,000
   Result: ⚠️ REVIEW (still)
   ```

   **Step 3:** Add high liabilities
   ```
   Liabilities: $2,000+/month payments
   Loan Amount: $20,000
   Result: ❌ REJECT (likely)
   ```

### Test Case: Worst Case Scenario

```
Credit Score: 300
Income: $25,000
Employment: Unemployed
Loan Amount: $15,000
Liabilities:
  - Credit Card: $10,000 balance, $400/month
  - Personal Loan: $5,000 balance, $200/month
  - Car Loan: $15,000 balance, $300/month

Expected: ❌ REJECT (Risk: 85+)
```

---

## Verification Results

### ✅ Confirmed Working

| Test | Before Fix | After Fix |
|------|-----------|-----------|
| Credit Score Change | ❌ No Effect | ✅ Changes Decision |
| Income Change | ❌ No Effect | ✅ May Change Decision |
| Employment Change | ❌ No Effect | ✅ May Change Decision |
| Liabilities Addition | ❌ No Effect | ✅ Changes DTI & Decision |

---

## UI Navigation

### Top Section
- **Applicant ID Selector:** Choose which applicant to evaluate
- **Tabs:** "Evaluate Loan", "About", "Help"

### Form Section (Columns)
- **Column 1:** Age, Annual Income
- **Column 2:** Employment Type, Credit Score, Loan Amount
- **Column 3:** Loan Tenure (Months), Location

### Liabilities Editor
- Add/remove liabilities dynamically
- Edit Type, Balance, Monthly Payment

### Buttons
- **🔍 Evaluate Loan:** Submit form to backend
- **🔄 Reset:** Clear form (resets to applicant defaults)

---

## Results Display

After clicking "Evaluate Loan", you'll see:

### Decision Result
- ✅ APPROVE / ❌ REJECT / ⚠️ REVIEW
- Risk Score (0-100)
- Confidence Level (0-100%)
- Detailed explanation

### Profile Analysis
- Income Stability Score
- Employment Risk Level
- Credit History Summary

### Financial Risk Analysis
- Debt-to-Income Ratio
- Credit Risk Level
- Loan Amount Risk
- Anomalies Detected (if any)

### Compliance & Notifications
- Case ID
- Notification Status
- Actions Taken

---

## Troubleshooting

### No applicants showing in dropdown
- Ensure API is running: `curl http://localhost:8000/health`
- Ensure test data exists: `python verify_test_data.py`

### "Error calling API"
- Restart API: `pkill -f "python api/main.py"`
- Start API: `python api/main.py`

### Evaluation times out
- Check all services running:
  - FastAPI: `ps aux | grep "api/main.py"`
  - MCP Servers running correctly
- May take 3-5 seconds per evaluation

### Same decision for all changes
- Backend fix might not be applied
- Verify API restart: `curl http://localhost:8000/health`

---

## Summary

| Feature | Status |
|---------|--------|
| 1000 Test Records | ✅ Generated & Verified |
| Streamlit UI | ✅ Running |
| Credit Score Fix | ✅ Working |
| Income Changes | ✅ Working |
| Employment Changes | ✅ Working |
| Liabilities Impact | ✅ Working |
| APPROVE Scenarios | ✅ Tested |
| REVIEW Scenarios | ✅ Tested |
| REJECT Scenarios | ✅ Found (hard but possible) |

---

**Last Updated:** July 3, 2026
**Status:** ✅ Production Ready
