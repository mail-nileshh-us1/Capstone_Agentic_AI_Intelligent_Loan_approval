CREATE DATABASE IF NOT EXISTS ApplicantDB;
USE ApplicantDB;

CREATE TABLE applicants (
    applicant_id INT AUTO_INCREMENT PRIMARY KEY,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    phone VARCHAR(20),
    date_of_birth DATE NOT NULL,
    street_address VARCHAR(255),
    city VARCHAR(100),
    state VARCHAR(50),
    zip_code VARCHAR(20),
    country VARCHAR(100),
    annual_income DECIMAL(12, 2),
    employment_status ENUM('employed', 'self_employed', 'unemployed', 'retired') NOT NULL,
    employer_name VARCHAR(255),
    job_title VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    created_by VARCHAR(100),
    updated_by VARCHAR(100),
    INDEX idx_email (email),
    INDEX idx_applicant_name (last_name, first_name),
    INDEX idx_created_at (created_at)
);

CREATE TABLE credit_history (
    credit_history_id INT AUTO_INCREMENT PRIMARY KEY,
    applicant_id INT NOT NULL,
    credit_score INT,
    report_date DATE NOT NULL,
    credit_bureau VARCHAR(100),
    inquiry_count INT DEFAULT 0,
    accounts_count INT DEFAULT 0,
    delinquency_status VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    created_by VARCHAR(100),
    updated_by VARCHAR(100),
    FOREIGN KEY (applicant_id) REFERENCES applicants(applicant_id) ON DELETE CASCADE,
    INDEX idx_applicant_id (applicant_id),
    INDEX idx_report_date (report_date),
    INDEX idx_credit_score (credit_score)
);

CREATE TABLE liabilities (
    liability_id INT AUTO_INCREMENT PRIMARY KEY,
    applicant_id INT NOT NULL,
    liability_type ENUM('credit_card', 'auto_loan', 'mortgage', 'personal_loan', 'student_loan', 'other') NOT NULL,
    creditor_name VARCHAR(255),
    current_balance DECIMAL(12, 2),
    monthly_payment DECIMAL(10, 2),
    interest_rate DECIMAL(5, 2),
    status ENUM('active', 'closed', 'paid_off', 'delinquent') DEFAULT 'active',
    opened_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    created_by VARCHAR(100),
    updated_by VARCHAR(100),
    FOREIGN KEY (applicant_id) REFERENCES applicants(applicant_id) ON DELETE CASCADE,
    INDEX idx_applicant_id (applicant_id),
    INDEX idx_liability_type (liability_type),
    INDEX idx_status (status)
);

CREATE TABLE loan_applications (
    loan_application_id INT AUTO_INCREMENT PRIMARY KEY,
    applicant_id INT NOT NULL,
    application_date DATE NOT NULL,
    loan_amount DECIMAL(12, 2) NOT NULL,
    loan_term_months INT NOT NULL,
    loan_type ENUM('personal', 'home', 'auto', 'business', 'education') NOT NULL,
    requested_rate DECIMAL(5, 2),
    approved_amount DECIMAL(12, 2),
    approved_rate DECIMAL(5, 2),
    status ENUM('submitted', 'under_review', 'approved', 'rejected', 'closed') DEFAULT 'submitted',
    rejection_reason VARCHAR(500),
    approved_date DATE,
    funding_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    created_by VARCHAR(100),
    updated_by VARCHAR(100),
    FOREIGN KEY (applicant_id) REFERENCES applicants(applicant_id) ON DELETE CASCADE,
    INDEX idx_applicant_id (applicant_id),
    INDEX idx_application_date (application_date),
    INDEX idx_loan_type (loan_type),
    INDEX idx_status (status),
    INDEX idx_approved_date (approved_date)
);
