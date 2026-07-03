CREATE DATABASE IF NOT EXISTS RiskRulesDB;
USE RiskRulesDB;

CREATE TABLE credit_score_rules (
    rule_id INT AUTO_INCREMENT PRIMARY KEY,
    min_score INT NOT NULL,
    max_score INT NOT NULL,
    risk_level ENUM('low', 'medium', 'high') NOT NULL,
    approval_recommendation ENUM('approve', 'review', 'reject') NOT NULL,
    interest_rate_adjustment DECIMAL(5, 2),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    created_by VARCHAR(100),
    updated_by VARCHAR(100),
    UNIQUE KEY unique_credit_range (min_score, max_score),
    INDEX idx_risk_level (risk_level),
    INDEX idx_is_active (is_active)
);

CREATE TABLE dti_rules (
    rule_id INT AUTO_INCREMENT PRIMARY KEY,
    min_dti DECIMAL(5, 2) NOT NULL,
    max_dti DECIMAL(5, 2) NOT NULL,
    risk_level ENUM('low', 'medium', 'high') NOT NULL,
    approval_recommendation ENUM('approve', 'review', 'reject') NOT NULL,
    loan_amount_limit DECIMAL(12, 2),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    created_by VARCHAR(100),
    updated_by VARCHAR(100),
    UNIQUE KEY unique_dti_range (min_dti, max_dti),
    INDEX idx_risk_level (risk_level),
    INDEX idx_is_active (is_active)
);

CREATE TABLE loan_amount_rules (
    rule_id INT AUTO_INCREMENT PRIMARY KEY,
    min_amount DECIMAL(12, 2) NOT NULL,
    max_amount DECIMAL(12, 2) NOT NULL,
    loan_type ENUM('personal', 'home', 'auto', 'business', 'education') NOT NULL,
    min_credit_score_required INT,
    max_dti_allowed DECIMAL(5, 2),
    approval_recommendation ENUM('approve', 'review', 'reject') NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    created_by VARCHAR(100),
    updated_by VARCHAR(100),
    UNIQUE KEY unique_amount_loan_type (min_amount, max_amount, loan_type),
    INDEX idx_loan_type (loan_type),
    INDEX idx_is_active (is_active)
);

CREATE TABLE anomaly_rules (
    rule_id INT AUTO_INCREMENT PRIMARY KEY,
    rule_name VARCHAR(255) NOT NULL UNIQUE,
    rule_type ENUM('pattern', 'threshold', 'behavioral') NOT NULL,
    description TEXT,
    threshold_value DECIMAL(12, 2),
    risk_level ENUM('low', 'medium', 'high', 'critical') NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    created_by VARCHAR(100),
    updated_by VARCHAR(100),
    INDEX idx_rule_type (rule_type),
    INDEX idx_risk_level (risk_level),
    INDEX idx_is_active (is_active)
);

CREATE TABLE risk_assessment_audit (
    assessment_id INT AUTO_INCREMENT PRIMARY KEY,
    applicant_id INT NOT NULL,
    loan_application_id INT NOT NULL,
    credit_score_rule_id INT,
    dti_rule_id INT,
    loan_amount_rule_id INT,
    anomaly_rule_id INT,
    credit_score INT,
    debt_to_income_ratio DECIMAL(5, 2),
    loan_amount DECIMAL(12, 2),
    overall_risk_level ENUM('low', 'medium', 'high', 'critical') NOT NULL,
    recommendation ENUM('approve', 'review', 'reject') NOT NULL,
    assessment_data JSON,
    assessed_by VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    created_by VARCHAR(100),
    updated_by VARCHAR(100),
    FOREIGN KEY (credit_score_rule_id) REFERENCES credit_score_rules(rule_id) ON DELETE SET NULL,
    FOREIGN KEY (dti_rule_id) REFERENCES dti_rules(rule_id) ON DELETE SET NULL,
    FOREIGN KEY (loan_amount_rule_id) REFERENCES loan_amount_rules(rule_id) ON DELETE SET NULL,
    FOREIGN KEY (anomaly_rule_id) REFERENCES anomaly_rules(rule_id) ON DELETE SET NULL,
    INDEX idx_applicant_id (applicant_id),
    INDEX idx_loan_application_id (loan_application_id),
    INDEX idx_overall_risk_level (overall_risk_level),
    INDEX idx_recommendation (recommendation),
    INDEX idx_created_at (created_at)
);
