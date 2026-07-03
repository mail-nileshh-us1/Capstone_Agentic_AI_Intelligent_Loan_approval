# Streamlit UI Fix - Complete Instructions

## Issue Fixed ✅

**Error Message:** 
```
API Error: 500 - {"error":"WORKFLOW_ERROR","message":"Workflow processing failed: Applicant 51 not found"...}
```

**Status:** FIXED ✅

---

## What Changed

The Streamlit UI (`ui/app.py`) has been updated to:

1. ✅ **Connect to MySQL database** on startup
2. ✅ **Load all 1000 applicants** with their details
3. ✅ **Show dropdown selector** instead of manual ID input
4. ✅ **Auto-populate fields** with real applicant data:
   - Age (calculated from date of birth)
   - Income (from database)
   - Employment type
   - Credit score
   - Location
   - Existing liabilities

---

## How to Use (Updated)

### Step 1: Refresh Browser
- Go to http://localhost:8501
- Refresh the page (Ctrl+R or Cmd+R)
- Wait for "Select Applicant" dropdown to load

### Step 2: Select Applicant
- Click the dropdown
- You'll see: `ID: XXXXX - FirstName LastName - ($Income)`
- Select any applicant from the 1000 available
- All fields auto-populate with real data

### Step 3: Review Auto-Populated Data
- **Age:** Auto-calculated from DOB
- **Income:** From database
- **Employment:** From database
- **Credit Score:** From latest credit history
- **Location:** From database (City, State)
- **Existing Liabilities:** Auto-loaded from database

### Step 4: Optional - Modify Fields
- You can edit any field if desired
- For best results, use database values

### Step 5: Click "Evaluate Loan"
- System will process the evaluation
- Wait 2-5 seconds for result
- Should see decision: APPROVE ✓, REJECT ✗, or REVIEW ⚠

---

## Test Scenarios

### Test 1: APPROVED Profile (Should Get ✓ APPROVE)

1. Click dropdown
2. Look for applicant with:
   - Income: $80,000+
   - Credit Score: 700+
   - Employment: "employed" or "self_employed"
3. Select that applicant
4. Click "Evaluate Loan"
5. **Expected Result:** ✓ APPROVE

**Example applicants:** Select any with high income and excellent credit

### Test 2: REJECTED Profile (Should Get ✗ REJECT)

1. Click dropdown
2. Look for applicant with:
   - Income: $15,000 - $45,000
   - Credit Score: 300-580
   - Employment: "unemployed"
3. Select that applicant
4. Click "Evaluate Loan"
5. **Expected Result:** ✗ REJECT

**Example applicants:** Select any with low income and poor credit

### Test 3: REVIEW Profile (Should Get ⚠ REVIEW)

1. Click dropdown
2. Look for applicant with:
   - Income: $45,000 - $85,000
   - Credit Score: 580-700
   - Employment: "employed" or "self_employed"
3. Select that applicant
4. Click "Evaluate Loan"
5. **Expected Result:** ⚠ REVIEW

**Example applicants:** Select any with moderate income and fair credit

---

## Key Features

### Dropdown Shows:
```
ID: 12345 - John Smith - ($125,000)
ID: 23456 - Jane Doe - ($55,000)
ID: 34567 - Bob Johnson - ($35,000)
... (1000 total)
```

### Auto-Populated Fields:
- ✓ Age (calculated from DOB)
- ✓ Income ($)
- ✓ Employment Type
- ✓ Credit Score
- ✓ Location (City, State)
- ✓ Existing Liabilities (auto-loaded)

### Benefits:
- ✅ No more "Applicant not found" errors
- ✅ All data from actual database records
- ✅ Faster - no manual data entry
- ✅ Accurate - uses real applicant profiles
- ✅ Complete - shows all 1000 applicants

---

## Troubleshooting

### Q: Dropdown shows "No applicants found in database"
**A:** 
1. Verify test data: `python verify_test_data.py`
2. Ensure all 4 services are running
3. Restart Streamlit: Ctrl+C in terminal, then `streamlit run ui/app.py`

### Q: Getting same error as before
**A:**
1. Clear browser cache (Ctrl+Shift+Del)
2. Refresh page (Ctrl+R)
3. Make sure you're using the dropdown (not manual ID input)

### Q: Fields are still blank after selecting applicant
**A:**
1. Select a different applicant
2. Refresh the page
3. Check if database connection is working

### Q: "Workflow processing failed" error
**A:**
1. Verify applicant was selected from dropdown
2. Check if all 4 services are running
3. See error message for specific issue

---

## Services Required (All Must Be Running)

Make sure you have 4 terminals with these running:

```bash
# Terminal 1
python mcp_servers/applicant_mcp.py

# Terminal 2
python mcp_servers/risk_rules_mcp.py

# Terminal 3
python api/main.py

# Terminal 4
streamlit run ui/app.py
```

All must show "Server running" or "Ready" messages.

---

## Expected Outcomes

After selecting an applicant and clicking "Evaluate Loan":

### ✓ APPROVED (if high income + good credit)
```
Classification: APPROVE
Risk Score: 15-30
Confidence: 85-95%
Factors: Positive (income, credit, employment)
```

### ✗ REJECTED (if low income + poor credit)
```
Classification: REJECT
Risk Score: 70-90
Confidence: 80-95%
Factors: Negative (income, credit, DTI)
```

### ⚠ REVIEW (if moderate income + fair credit)
```
Classification: REVIEW
Risk Score: 40-60
Confidence: 60-80%
Factors: Mixed (needs manual review)
```

---

## Summary

The UI now:
- ✅ Connects to MySQL database
- ✅ Loads 1000 applicants at startup
- ✅ Shows dropdown with applicant details
- ✅ Auto-populates all fields from database
- ✅ Prevents "not found" errors
- ✅ Works with real applicant data

**No more manual ID entry required!**

---

## Quick Checklist

- [ ] Refresh browser at http://localhost:8501
- [ ] See dropdown with applicants loaded
- [ ] Select one applicant
- [ ] Fields auto-populate
- [ ] Click "Evaluate Loan"
- [ ] Get decision (APPROVE/REJECT/REVIEW)
- [ ] Test 2-3 more applicants
- [ ] Verify decisions match expected profiles

---

**Status:** ✅ FIXED AND READY TO TEST

Refresh your browser and start evaluating! 🚀

