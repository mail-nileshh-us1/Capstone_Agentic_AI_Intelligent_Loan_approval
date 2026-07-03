# MySQL Database Inspection Guide

## Method 1: Using MySQL Command Line

### Step 1: Connect to MySQL
```bash
mysql -h localhost -u root -p
```
When prompted, enter password: `Tek@12345`

Expected output:
```
Welcome to the MySQL monitor.  Commands end with ; or \g.
Your MySQL connection id is ...
mysql>
```

### Step 2: List All Databases
```sql
SHOW DATABASES;
```

Expected output:
```
+--------------------+
| Database           |
+--------------------+
| information_schema |
| mysql              |
| performance_schema |
| ApplicantDB        |
| RiskRulesDB        |
+--------------------+
```

### Step 3: Select ApplicantDB
```sql
USE ApplicantDB;
```

### Step 4: List All Tables
```sql
SHOW TABLES;
```

Expected output:
```
+------------------------+
| Tables_in_ApplicantDB  |
+------------------------+
| applicants             |
| credit_histories       |
| liabilities            |
| loan_applications      |
+------------------------+
```

### Step 5: View Table Structures

#### Applicants Table
```sql
DESCRIBE applicants;
```

#### Credit Histories Table
```sql
DESCRIBE credit_histories;
```

#### Liabilities Table
```sql
DESCRIBE liabilities;
```

#### Loan Applications Table
```sql
DESCRIBE loan_applications;
```

### Step 6: View Data in Tables

#### Count Total Records
```sql
SELECT COUNT(*) as total FROM applicants;
SELECT COUNT(*) as total FROM credit_histories;
SELECT COUNT(*) as total FROM liabilities;
SELECT COUNT(*) as total FROM loan_applications;
```

#### View Applicants
```sql
SELECT applicant_id, first_name, last_name, email, annual_income, employment_status 
FROM applicants 
LIMIT 5;
```

#### View Credit Histories
```sql
SELECT credit_history_id, applicant_id, credit_score, report_date, credit_bureau 
FROM credit_histories 
LIMIT 5;
```

#### View Liabilities
```sql
SELECT liability_id, applicant_id, liability_type, current_balance, monthly_payment, status 
FROM liabilities 
LIMIT 5;
```

#### View Loan Applications
```sql
SELECT loan_application_id, applicant_id, loan_amount, loan_term_months, loan_type, status 
FROM loan_applications 
LIMIT 5;
```

### Step 7: Detailed Queries

#### View Specific Applicant with All Details
```sql
SELECT * FROM applicants WHERE applicant_id = 1;
```

#### View All Credit History for Applicant 1
```sql
SELECT * FROM credit_histories WHERE applicant_id = 1;
```

#### View All Liabilities for Applicant 1
```sql
SELECT * FROM liabilities WHERE applicant_id = 1;
```

#### View All Loans for Applicant 1
```sql
SELECT * FROM loan_applications WHERE applicant_id = 1;
```

### Step 8: Statistics Queries

#### Income Statistics
```sql
SELECT 
  MIN(annual_income) as min_income,
  MAX(annual_income) as max_income,
  AVG(annual_income) as avg_income,
  COUNT(*) as total_applicants
FROM applicants;
```

#### Employment Status Distribution
```sql
SELECT employment_status, COUNT(*) as count 
FROM applicants 
GROUP BY employment_status;
```

#### Credit Score Statistics
```sql
SELECT 
  MIN(credit_score) as min_score,
  MAX(credit_score) as max_score,
  AVG(credit_score) as avg_score,
  COUNT(*) as total_records
FROM credit_histories;
```

#### Loan Status Distribution
```sql
SELECT status, COUNT(*) as count 
FROM loan_applications 
GROUP BY status;
```

#### Total Liabilities by Applicant
```sql
SELECT 
  applicant_id, 
  COUNT(*) as liability_count,
  SUM(current_balance) as total_balance,
  SUM(monthly_payment) as total_monthly_payment
FROM liabilities
GROUP BY applicant_id
LIMIT 5;
```

### Step 9: Switch to RiskRulesDB

```sql
USE RiskRulesDB;
SHOW TABLES;
```

Expected tables:
```
+---------------------------+
| Tables_in_RiskRulesDB    |
+---------------------------+
| credit_score_rules       |
| dti_rules                |
| loan_amount_rules        |
| anomaly_rules            |
+---------------------------+
```

#### View Risk Rules
```sql
SELECT * FROM credit_score_rules LIMIT 5;
SELECT * FROM dti_rules LIMIT 5;
SELECT * FROM loan_amount_rules LIMIT 5;
SELECT * FROM anomaly_rules LIMIT 5;
```

### Step 10: Exit MySQL
```sql
EXIT;
```

---

## Method 2: Using Python Script

Create a file `inspect_database.py`:

```python
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database.db import init_db
from models.applicant import Applicant
from models.credit_history import CreditHistory
from models.liabilities import Liability
from models.loan_application import LoanApplication
from models.credit_score_rule import CreditScoreRule
from models.dti_rule import DTIRule
from models.loan_rule import LoanAmountRule
from models.anomaly_rule import AnomalyRule

db_manager = init_db()
db = db_manager.get_session()

print("=" * 80)
print("DATABASE INSPECTION REPORT")
print("=" * 80)

# ApplicantDB Statistics
print("\n📊 APPLICANTDB STATISTICS")
print("-" * 80)

applicant_count = db.query(Applicant).count()
print(f"Total Applicants: {applicant_count}")

credit_count = db.query(CreditHistory).count()
print(f"Total Credit History Records: {credit_count}")

liability_count = db.query(Liability).count()
print(f"Total Liabilities: {liability_count}")

loan_count = db.query(LoanApplication).count()
print(f"Total Loan Applications: {loan_count}")

# Sample Applicant Data
print("\n👤 SAMPLE APPLICANTS (First 3)")
print("-" * 80)
applicants = db.query(Applicant).limit(3).all()
for app in applicants:
    print(f"ID: {app.applicant_id}")
    print(f"  Name: {app.first_name} {app.last_name}")
    print(f"  Email: {app.email}")
    print(f"  Income: ${app.annual_income}")
    print(f"  Employment: {app.employment_status}")
    print()

# Credit Score Statistics
print("💳 CREDIT SCORE STATISTICS")
print("-" * 80)
credits = db.query(CreditHistory).all()
scores = [c.credit_score for c in credits if c.credit_score]
if scores:
    print(f"Min Score: {min(scores)}")
    print(f"Max Score: {max(scores)}")
    print(f"Avg Score: {sum(scores) / len(scores):.1f}")
    print(f"Total Records: {len(scores)}")

# Liability Types
print("\n💰 LIABILITY BREAKDOWN")
print("-" * 80)
liabilities = db.query(Liability).all()
liability_types = {}
for l in liabilities:
    liability_types[l.liability_type] = liability_types.get(l.liability_type, 0) + 1

for ltype, count in liability_types.items():
    print(f"  {ltype}: {count}")

# Loan Status Distribution
print("\n📋 LOAN APPLICATION STATUS")
print("-" * 80)
loans = db.query(LoanApplication).all()
loan_status = {}
for l in loans:
    loan_status[l.status] = loan_status.get(l.status, 0) + 1

for status, count in loan_status.items():
    print(f"  {status}: {count}")

# RiskRulesDB Statistics
print("\n\n🎯 RISKRULESDB STATISTICS")
print("-" * 80)

cs_rules = db.query(CreditScoreRule).count()
print(f"Credit Score Rules: {cs_rules}")

dti_rules = db.query(DTIRule).count()
print(f"DTI Rules: {dti_rules}")

loan_rules = db.query(LoanAmountRule).count()
print(f"Loan Amount Rules: {loan_rules}")

anomaly_rules = db.query(AnomalyRule).count()
print(f"Anomaly Rules: {anomaly_rules}")

print("\n" + "=" * 80)
print("END OF REPORT")
print("=" * 80)

db.close()
```

### Run Python Script
```bash
source venv/bin/activate
python inspect_database.py
```

---

## Method 3: Using GUI Tool (MySQL Workbench)

If you have MySQL Workbench installed:

1. Open MySQL Workbench
2. Click "Database" → "Connect to Database"
3. Enter connection details:
   - **Hostname**: localhost
   - **Port**: 3306
   - **Username**: root
   - **Password**: Tek@12345
4. Click "OK"
5. Double-click on ApplicantDB or RiskRulesDB in the left panel
6. Browse tables and data visually

---

## Quick Commands Cheat Sheet

### Connect
```bash
mysql -h localhost -u root -p
# Password: Tek@12345
```

### View Databases
```sql
SHOW DATABASES;
```

### Select Database
```sql
USE ApplicantDB;
```

### List Tables
```sql
SHOW TABLES;
```

### View All Data
```sql
SELECT * FROM applicants;
SELECT * FROM credit_histories;
SELECT * FROM liabilities;
SELECT * FROM loan_applications;
```

### Count Records
```sql
SELECT COUNT(*) FROM applicants;
SELECT COUNT(*) FROM credit_histories;
SELECT COUNT(*) FROM liabilities;
SELECT COUNT(*) FROM loan_applications;
```

### View Table Structure
```sql
DESCRIBE applicants;
DESCRIBE credit_histories;
DESCRIBE liabilities;
DESCRIBE loan_applications;
```

### Exit
```sql
EXIT;
```

---

## Expected Data Summary

### ApplicantDB
- **applicants**: 10 records (applicant_id 1-10)
- **credit_histories**: 10 records (1 per applicant)
- **liabilities**: Variable (multiple per applicant)
- **loan_applications**: 10 records (1 per applicant)

### RiskRulesDB
- **credit_score_rules**: 4-5 rules
- **dti_rules**: 3-4 rules
- **loan_amount_rules**: 3-4 rules
- **anomaly_rules**: 5+ rules

---

## Troubleshooting

### Connection Refused
```
Error: Can't connect to MySQL server on 'localhost' (61)
```
**Solution**: Ensure MySQL is running
```bash
# Check if MySQL is running
ps aux | grep mysql

# Or restart MySQL
sudo service mysql restart
```

### Access Denied
```
Error: Access denied for user 'root'@'localhost'
```
**Solution**: Check password
- Password should be: `Tek@12345`
- Make sure you're using the `-p` flag and entering the correct password

### Database Not Found
```
Error: Unknown database 'ApplicantDB'
```
**Solution**: Run migrations first
```bash
source venv/bin/activate
python database/seed_data.py
```
