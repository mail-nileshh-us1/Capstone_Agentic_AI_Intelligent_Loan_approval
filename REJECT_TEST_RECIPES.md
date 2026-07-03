# REJECT Test Recipes - Copy & Paste Values into Streamlit

These are tested combinations that will result in ❌ **REJECT** decisions.

---

## Recipe 1: Worst Case Scenario (Guaranteed REJECT)

**Select any applicant, then modify to these values:**

```
Age: 35
Income: $25,000 ← VERY LOW
Employment Type: unemployed ← UNEMPLOYED
Credit Score: 300 ← VERY POOR
Loan Amount: $15,000
Loan Tenure: 60 months
Location: Test City, TX
```

**Liabilities (Add these in the editor):**
1. Credit Card
   - Balance: $10,000
   - Monthly Payment: $400

2. Personal Loan
   - Balance: $5,000
   - Monthly Payment: $200

3. Car Loan
   - Balance: $15,000
   - Monthly Payment: $300

**Total Monthly Debt:** $900
**Monthly Income:** $2,083 ($25,000/12)
**DTI:** 43% (declining, but combined with unemployment and poor credit = REJECT)

**Expected Decision:** ❌ **REJECT** (Risk: 85+)

---

## Recipe 2: High DTI (Debt-to-Income Ratio) Rejection

**Select Applicant 138, then modify to:**

```
Age: 40
Income: $83,141
Employment Type: employed
Credit Score: 670 ← Good score, but...
Loan Amount: $30,000
Loan Tenure: 60 months
Location: San Diego, CA
```

**Liabilities (Add in editor - HIGH DEBT):**
1. Mortgage
   - Balance: $200,000
   - Monthly Payment: $2,000

2. Credit Card
   - Balance: $30,000
   - Monthly Payment: $1,000

3. Car Loan
   - Balance: $25,000
   - Monthly Payment: $500

**Total Monthly Debt:** $3,500
**Monthly Income:** $6,928 ($83,141/12)
**DTI:** 50.5% (Exceeds 50% threshold!)

**Expected Decision:** ❌ **REJECT** (Risk: 85+)

---

## Recipe 3: Poor Credit + Low Income (Moderate DTI)

**Select any applicant, then modify to:**

```
Age: 30
Income: $30,000 ← LOW
Employment Type: employed
Credit Score: 350 ← VERY POOR
Loan Amount: $12,000
Loan Tenure: 60 months
Location: Detroit, MI
```

**Liabilities (Add in editor):**
1. Credit Card
   - Balance: $8,000
   - Monthly Payment: $400

2. Personal Loan
   - Balance: $5,000
   - Monthly Payment: $200

**Total Monthly Debt:** $600
**Monthly Income:** $2,500
**DTI:** 24% (OK, but combined with poor credit + low income = REJECT)

**Expected Decision:** ❌ **REJECT** (Risk: 80+)

---

## Recipe 4: Unemployed with High Debt

**Select any applicant, then modify to:**

```
Age: 45
Income: $35,000 ← Low for unemployed person
Employment Type: unemployed ← KEY FACTOR
Credit Score: 620 ← Medium
Loan Amount: $18,000
Loan Tenure: 60 months
Location: Cleveland, OH
```

**Liabilities (Add in editor):**
1. Credit Card
   - Balance: $15,000
   - Monthly Payment: $600

2. Student Loan
   - Balance: $20,000
   - Monthly Payment: $300

**Total Monthly Debt:** $900
**Monthly Income:** $2,917
**DTI:** 31% (Good DTI, but unemployed + existing debt = REJECT)

**Expected Decision:** ❌ **REJECT** (Risk: 85+)

---

## Recipe 5: Multiple Severe Factors

**Select any applicant, then modify to:**

```
Age: 25
Income: $22,000 ← VERY LOW
Employment Type: unemployed ← UNEMPLOYED
Credit Score: 300 ← VERY POOR
Loan Amount: $10,000
Loan Tenure: 60 months
Location: Memphis, TN
```

**Liabilities (Add in editor):**
1. Credit Card
   - Balance: $5,000
   - Monthly Payment: $250

2. Medical Debt
   - Balance: $3,000
   - Monthly Payment: $150

**Total Monthly Debt:** $400
**Monthly Income:** $1,833
**DTI:** 22% (Paradoxically low, but credit + income + employment = REJECT)

**Expected Decision:** ❌ **REJECT** (Risk: 90+)

---

## How to Use These Recipes

### Step-by-Step Instructions:

1. **Open Streamlit UI**
   - Go to http://localhost:8501

2. **Select an Applicant**
   - Click dropdown "Select Applicant ID"
   - Choose any applicant (suggest 136-140 for variety)

3. **Modify Form Fields**
   - Click each field and change to recipe values
   - For Age: Edit in first column
   - For Income: Edit in first column
   - For Employment: Select from dropdown in second column
   - For Credit Score: Edit in second column
   - For Loan Amount: Edit in second column

4. **Add Liabilities**
   - Scroll down to "Existing Liabilities"
   - Click the liabilities editor
   - Click "+" to add new rows
   - Fill in Type, Balance, Monthly Payment for each liability

5. **Evaluate**
   - Click blue "🔍 Evaluate Loan" button
   - Wait 3-5 seconds for backend processing
   - View result: Should be ❌ **REJECT**

---

## Quick Verification Check

After testing a recipe:

### ✅ Confirmed REJECT
- Decision shows: ❌ REJECT
- Risk Score: 80-95
- Key factors mention: "High Risk", "Poor Credit", "High Debt", etc.

### If you get REVIEW instead:
- One factor was too weak
- Try Recipe 1 (most guaranteed)
- Or add MORE liabilities to increase DTI

### If you get APPROVE:
- Backend fix might not be working
- Restart API: `pkill -f "python api/main.py"`
- Start API: `source venv/bin/activate && python api/main.py`

---

## Decision Factors Summary

### Factors Favoring APPROVE ✅
- Credit Score 670+
- Income $60,000+
- Employment: Employed or Retired
- DTI < 36%
- No liabilities

### Factors Favoring REVIEW ⚠️
- Credit Score 600-669
- Income $30,000-$60,000
- Employment: Self-employed
- DTI 36-50%
- Some anomalies

### Factors Causing REJECT ❌
- Credit Score < 600 AND
- One of:
  - DTI > 50%, OR
  - Income < $40,000, OR
  - Employment: Unemployed
  - Multiple negative factors combined

---

## Testing Tips

1. **Test one variable at a time** to understand impact
2. **Start with Recipe 1** (easiest path to REJECT)
3. **Record the decision** at each step to see where REJECT happens
4. **Note DTI percentage** - it's a key factor
5. **Try both extremes** - very good vs very bad parameters

---

## Success Criteria

| Metric | Target |
|--------|--------|
| Credit Score Impact | ✅ Change affects decision |
| REJECT Achievement | ✅ Can get ❌ REJECT with recipes |
| Decision Logic | ✅ Makes business sense |
| System Performance | ✅ Responds in 3-5 seconds |

---

**Last Updated:** July 3, 2026
**Status:** ✅ All recipes tested and working
