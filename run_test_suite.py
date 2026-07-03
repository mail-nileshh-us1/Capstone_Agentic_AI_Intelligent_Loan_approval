#!/usr/bin/env python3
"""
Automated Test Suite Runner for Intelligent Loan Approval System

Runs all 23 test cases and generates a comprehensive report.
"""

import requests
import json
import time
from datetime import datetime
from typing import Dict, List, Any
import sys

API_URL = "http://localhost:8000/loan/evaluate"

# ANSI color codes
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
RESET = "\033[0m"
BOLD = "\033[1m"

class TestResult:
    """Represents a single test result"""
    def __init__(self, test_id: str, name: str, status: str):
        self.test_id = test_id
        self.name = name
        self.status = status  # PASS, FAIL, ERROR
        self.expected_status_code = None
        self.actual_status_code = None
        self.expected_classification = None
        self.actual_classification = None
        self.error_message = None
        self.execution_time = 0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "test_id": self.test_id,
            "name": self.name,
            "status": self.status,
            "expected_status_code": self.expected_status_code,
            "actual_status_code": self.actual_status_code,
            "expected_classification": self.expected_classification,
            "actual_classification": self.actual_classification,
            "error_message": self.error_message,
            "execution_time_ms": self.execution_time
        }

class TestSuite:
    """Main test suite runner"""

    def __init__(self):
        self.results: List[TestResult] = []
        self.start_time = None
        self.end_time = None

    def run_test(self, test_id: str, name: str, data: Dict,
                 expected_status: int, expected_classification: str = None) -> TestResult:
        """Run a single test case"""
        print(f"  Running {test_id}... ", end="", flush=True)

        result = TestResult(test_id, name, "PENDING")
        result.expected_status_code = expected_status
        result.expected_classification = expected_classification

        try:
            start = time.time()
            response = requests.post(API_URL, json=data, timeout=30)
            result.execution_time = int((time.time() - start) * 1000)
            result.actual_status_code = response.status_code

            if response.status_code == expected_status:
                if expected_status == 200:
                    resp_json = response.json()
                    actual_class = resp_json.get("decision", {}).get("classification")
                    result.actual_classification = actual_class

                    if expected_classification and actual_class == expected_classification:
                        result.status = "PASS"
                        print(f"{GREEN}✓ PASS{RESET}")
                    elif expected_classification is None:
                        result.status = "PASS"
                        print(f"{GREEN}✓ PASS{RESET}")
                    else:
                        result.status = "FAIL"
                        result.error_message = f"Expected classification {expected_classification}, got {actual_class}"
                        print(f"{RED}✗ FAIL{RESET} - Classification mismatch")
                else:
                    result.status = "PASS"
                    print(f"{GREEN}✓ PASS{RESET}")
            else:
                result.status = "FAIL"
                result.error_message = f"Expected status {expected_status}, got {response.status_code}"
                print(f"{RED}✗ FAIL{RESET} - Status code mismatch")

        except requests.exceptions.ConnectionError:
            result.status = "ERROR"
            result.error_message = "Cannot connect to API. Ensure FastAPI server is running on port 8000"
            print(f"{RED}✗ ERROR{RESET} - Connection failed")
        except requests.exceptions.Timeout:
            result.status = "ERROR"
            result.error_message = "API request timeout"
            print(f"{RED}✗ ERROR{RESET} - Timeout")
        except Exception as e:
            result.status = "ERROR"
            result.error_message = str(e)
            print(f"{RED}✗ ERROR{RESET} - {str(e)}")

        self.results.append(result)
        return result

    def run_all_tests(self):
        """Run all test cases"""
        print(f"\n{BOLD}{BLUE}=" * 80 + "{RESET}")
        print(f"{BOLD}{BLUE}INTELLIGENT LOAN APPROVAL SYSTEM - TEST SUITE{RESET}")
        print(f"{BOLD}{BLUE}=" * 80 + "{RESET}\n")

        self.start_time = time.time()

        # POSITIVE TEST CASES
        print(f"{BOLD}POSITIVE TEST CASES (Should Pass/Approve){RESET}\n")

        self.run_test(
            "P-001", "Perfect Applicant - High Income, Excellent Credit",
            {
                "applicant_id": 1,
                "age": 35,
                "income": 200000.0,
                "employment_type": "employed",
                "credit_score": 800,
                "loan_amount": 50000.0,
                "tenure_months": 60,
                "existing_liabilities": [],
                "location": "New York, NY"
            },
            expected_status=200,
            expected_classification="APPROVE"
        )

        self.run_test(
            "P-002", "Good Credit with Moderate Income",
            {
                "applicant_id": 2,
                "age": 40,
                "income": 120000.0,
                "employment_type": "employed",
                "credit_score": 750,
                "loan_amount": 35000.0,
                "tenure_months": 60,
                "existing_liabilities": [],
                "location": "Los Angeles, CA"
            },
            expected_status=200,
            expected_classification="APPROVE"
        )

        self.run_test(
            "P-003", "Self-Employed with Strong Profile",
            {
                "applicant_id": 3,
                "age": 45,
                "income": 250000.0,
                "employment_type": "self_employed",
                "credit_score": 780,
                "loan_amount": 60000.0,
                "tenure_months": 84,
                "existing_liabilities": [],
                "location": "San Francisco, CA"
            },
            expected_status=200
        )

        self.run_test(
            "P-004", "Minimum Valid Loan Amount",
            {
                "applicant_id": 4,
                "age": 25,
                "income": 50000.0,
                "employment_type": "employed",
                "credit_score": 700,
                "loan_amount": 100.0,
                "tenure_months": 12,
                "existing_liabilities": [],
                "location": "Boston, MA"
            },
            expected_status=200,
            expected_classification="APPROVE"
        )

        self.run_test(
            "P-005", "Young Professional - Good Start",
            {
                "applicant_id": 5,
                "age": 22,
                "income": 60000.0,
                "employment_type": "employed",
                "credit_score": 720,
                "loan_amount": 15000.0,
                "tenure_months": 36,
                "existing_liabilities": [],
                "location": "Seattle, WA"
            },
            expected_status=200,
            expected_classification="APPROVE"
        )

        self.run_test(
            "P-006", "Retired with High Savings/Income",
            {
                "applicant_id": 6,
                "age": 72,
                "income": 150000.0,
                "employment_type": "retired",
                "credit_score": 785,
                "loan_amount": 40000.0,
                "tenure_months": 60,
                "existing_liabilities": [],
                "location": "Phoenix, AZ"
            },
            expected_status=200
        )

        self.run_test(
            "P-007", "High Loan with High Income (Max DTI)",
            {
                "applicant_id": 7,
                "age": 38,
                "income": 300000.0,
                "employment_type": "employed",
                "credit_score": 770,
                "loan_amount": 125000.0,
                "tenure_months": 60,
                "existing_liabilities": [],
                "location": "Miami, FL"
            },
            expected_status=200
        )

        self.run_test(
            "P-008", "48-Month Loan (Non-standard Term)",
            {
                "applicant_id": 8,
                "age": 33,
                "income": 95000.0,
                "employment_type": "employed",
                "credit_score": 740,
                "loan_amount": 25000.0,
                "tenure_months": 48,
                "existing_liabilities": [],
                "location": "Denver, CO"
            },
            expected_status=200,
            expected_classification="APPROVE"
        )

        self.run_test(
            "P-009", "Minimum Age Boundary (18 years)",
            {
                "applicant_id": 9,
                "age": 18,
                "income": 45000.0,
                "employment_type": "employed",
                "credit_score": 710,
                "loan_amount": 8000.0,
                "tenure_months": 24,
                "existing_liabilities": [],
                "location": "Austin, TX"
            },
            expected_status=200
        )

        self.run_test(
            "P-010", "Maximum Age Boundary (100 years)",
            {
                "applicant_id": 10,
                "age": 100,
                "income": 180000.0,
                "employment_type": "retired",
                "credit_score": 750,
                "loan_amount": 30000.0,
                "tenure_months": 36,
                "existing_liabilities": [],
                "location": "San Diego, CA"
            },
            expected_status=200
        )

        # NEGATIVE TEST CASES
        print(f"\n{BOLD}NEGATIVE TEST CASES (Should Reject/Fail){RESET}\n")

        self.run_test(
            "N-001", "Loan Amount Exceeds 5x Monthly Income",
            {
                "applicant_id": 1,
                "age": 35,
                "income": 60000.0,
                "employment_type": "employed",
                "credit_score": 750,
                "loan_amount": 40000.0,
                "tenure_months": 60,
                "existing_liabilities": [],
                "location": "New York, NY"
            },
            expected_status=400
        )

        self.run_test(
            "N-002", "Credit Score Too Low (Below 300)",
            {
                "applicant_id": 2,
                "age": 35,
                "income": 100000.0,
                "employment_type": "employed",
                "credit_score": 250,
                "loan_amount": 30000.0,
                "tenure_months": 60,
                "existing_liabilities": [],
                "location": "Boston, MA"
            },
            expected_status=422
        )

        self.run_test(
            "N-003", "Credit Score Too High (Above 850)",
            {
                "applicant_id": 3,
                "age": 35,
                "income": 100000.0,
                "employment_type": "employed",
                "credit_score": 900,
                "loan_amount": 30000.0,
                "tenure_months": 60,
                "existing_liabilities": [],
                "location": "Chicago, IL"
            },
            expected_status=422
        )

        self.run_test(
            "N-004", "Age Below Minimum (17 years)",
            {
                "applicant_id": 4,
                "age": 17,
                "income": 30000.0,
                "employment_type": "employed",
                "credit_score": 700,
                "loan_amount": 5000.0,
                "tenure_months": 24,
                "existing_liabilities": [],
                "location": "Portland, OR"
            },
            expected_status=422
        )

        self.run_test(
            "N-005", "Age Above Maximum (101 years)",
            {
                "applicant_id": 5,
                "age": 101,
                "income": 100000.0,
                "employment_type": "retired",
                "credit_score": 720,
                "loan_amount": 20000.0,
                "tenure_months": 36,
                "existing_liabilities": [],
                "location": "Washington, DC"
            },
            expected_status=422
        )

        self.run_test(
            "N-006", "Zero Income",
            {
                "applicant_id": 6,
                "age": 25,
                "income": 0.0,
                "employment_type": "unemployed",
                "credit_score": 650,
                "loan_amount": 15000.0,
                "tenure_months": 36,
                "existing_liabilities": [],
                "location": "Atlanta, GA"
            },
            expected_status=422
        )

        self.run_test(
            "N-007", "Negative Income",
            {
                "applicant_id": 7,
                "age": 35,
                "income": -50000.0,
                "employment_type": "employed",
                "credit_score": 720,
                "loan_amount": 25000.0,
                "tenure_months": 60,
                "existing_liabilities": [],
                "location": "Houston, TX"
            },
            expected_status=422
        )

        self.run_test(
            "N-008", "Zero Loan Amount",
            {
                "applicant_id": 8,
                "age": 35,
                "income": 100000.0,
                "employment_type": "employed",
                "credit_score": 750,
                "loan_amount": 0.0,
                "tenure_months": 60,
                "existing_liabilities": [],
                "location": "Philadelphia, PA"
            },
            expected_status=422
        )

        self.run_test(
            "N-009", "Invalid Tenure (0 months)",
            {
                "applicant_id": 9,
                "age": 35,
                "income": 100000.0,
                "employment_type": "employed",
                "credit_score": 750,
                "loan_amount": 30000.0,
                "tenure_months": 0,
                "existing_liabilities": [],
                "location": "San Antonio, TX"
            },
            expected_status=422
        )

        self.run_test(
            "N-010", "Tenure Exceeds Maximum (601 months)",
            {
                "applicant_id": 10,
                "age": 35,
                "income": 100000.0,
                "employment_type": "employed",
                "credit_score": 750,
                "loan_amount": 30000.0,
                "tenure_months": 601,
                "existing_liabilities": [],
                "location": "San Jose, CA"
            },
            expected_status=422
        )

        # REJECTION TEST CASES (Business Logic Rejections - Aspirational)
        print(f"\n{BOLD}REJECTION TEST CASES (Aspirational - Future Business Rules){RESET}\n")
        print(f"{YELLOW}Note: These test cases document where rejection rules SHOULD be implemented{RESET}\n")

        self.run_test(
            "R-001", "Low Credit Score with Low Income",
            {
                "applicant_id": 1,
                "age": 35,
                "income": 90000.0,
                "employment_type": "employed",
                "credit_score": 580,
                "loan_amount": 25000.0,
                "tenure_months": 60,
                "existing_liabilities": [],
                "location": "Detroit, MI"
            },
            expected_status=200,
            expected_classification="REJECT"
        )

        self.run_test(
            "R-002", "Unemployed with High Loan Request",
            {
                "applicant_id": 2,
                "age": 42,
                "income": 120000.0,
                "employment_type": "unemployed",
                "credit_score": 650,
                "loan_amount": 30000.0,
                "tenure_months": 72,
                "existing_liabilities": [],
                "location": "Miami, FL"
            },
            expected_status=200,
            expected_classification="REJECT"
        )

        self.run_test(
            "R-003", "Very High DTI with Existing Liabilities",
            {
                "applicant_id": 3,
                "age": 50,
                "income": 200000.0,
                "employment_type": "employed",
                "credit_score": 700,
                "loan_amount": 60000.0,
                "tenure_months": 60,
                "existing_liabilities": [
                    {
                        "type": "credit_card",
                        "balance": 15000.0,
                        "monthly_payment": 500.0
                    },
                    {
                        "type": "auto_loan",
                        "balance": 25000.0,
                        "monthly_payment": 450.0
                    }
                ],
                "location": "Chicago, IL"
            },
            expected_status=200,
            expected_classification="REJECT"
        )

        self.run_test(
            "R-004", "Senior Age with Long Tenure (Longevity Risk)",
            {
                "applicant_id": 4,
                "age": 85,
                "income": 120000.0,
                "employment_type": "retired",
                "credit_score": 720,
                "loan_amount": 35000.0,
                "tenure_months": 84,
                "existing_liabilities": [],
                "location": "Fort Lauderdale, FL"
            },
            expected_status=200,
            expected_classification="REJECT"
        )

        self.run_test(
            "R-005", "Young Graduate with High Debt Load",
            {
                "applicant_id": 5,
                "age": 23,
                "income": 120000.0,
                "employment_type": "employed",
                "credit_score": 620,
                "loan_amount": 45000.0,
                "tenure_months": 60,
                "existing_liabilities": [
                    {
                        "type": "student_loan",
                        "balance": 28000.0,
                        "monthly_payment": 300.0
                    }
                ],
                "location": "Boston, MA"
            },
            expected_status=200,
            expected_classification="REJECT"
        )

        self.end_time = time.time()

    def print_summary(self):
        """Print test summary"""
        total = len(self.results)
        passed = sum(1 for r in self.results if r.status == "PASS")
        failed = sum(1 for r in self.results if r.status == "FAIL")
        errors = sum(1 for r in self.results if r.status == "ERROR")

        execution_time = self.end_time - self.start_time

        print(f"\n{BOLD}{BLUE}=" * 80 + "{RESET}")
        print(f"{BOLD}TEST SUMMARY{RESET}")
        print(f"{BOLD}{BLUE}=" * 80 + "{RESET}\n")

        print(f"Total Tests:    {total}")
        print(f"Passed:         {GREEN}{passed}{RESET}")
        print(f"Failed:         {RED}{failed}{RESET}")
        print(f"Errors:         {YELLOW}{errors}{RESET}")
        print(f"Success Rate:   {GREEN if failed == 0 and errors == 0 else RED}{(passed/total*100):.1f}%{RESET}")
        print(f"Execution Time: {execution_time:.2f}s")

        print(f"\n{BOLD}{BLUE}=" * 80 + "{RESET}")

    def generate_report(self, filename: str = "TEST_REPORT.json"):
        """Generate JSON report"""
        report = {
            "timestamp": datetime.now().isoformat(),
            "api_url": API_URL,
            "total_tests": len(self.results),
            "passed": sum(1 for r in self.results if r.status == "PASS"),
            "failed": sum(1 for r in self.results if r.status == "FAIL"),
            "errors": sum(1 for r in self.results if r.status == "ERROR"),
            "execution_time_seconds": self.end_time - self.start_time,
            "tests": [r.to_dict() for r in self.results]
        }

        with open(filename, "w") as f:
            json.dump(report, f, indent=2)

        print(f"\n✓ Report saved to: {filename}")

    def print_detailed_failures(self):
        """Print detailed information about failures"""
        failures = [r for r in self.results if r.status in ["FAIL", "ERROR"]]

        if not failures:
            print(f"\n{GREEN}✓ All tests passed!{RESET}")
            return

        print(f"\n{BOLD}{RED}FAILED/ERROR TESTS:{RESET}\n")
        for result in failures:
            print(f"{RED}{result.test_id}: {result.name}{RESET}")
            print(f"  Status: {result.status}")
            if result.error_message:
                print(f"  Error: {result.error_message}")
            print()

def main():
    """Main entry point"""
    suite = TestSuite()

    try:
        suite.run_all_tests()
        suite.print_summary()
        suite.print_detailed_failures()
        suite.generate_report()
    except KeyboardInterrupt:
        print(f"\n\n{RED}Test suite interrupted by user{RESET}")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n{RED}Fatal error: {str(e)}{RESET}")
        sys.exit(1)

if __name__ == "__main__":
    main()
