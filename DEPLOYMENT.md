# Intelligent Loan Approval System - Deployment Guide

## Bedrock VDI Environment Setup

This guide provides step-by-step instructions to deploy the Intelligent Loan Approval System on Bedrock VDI.

---

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Virtual Environment Setup](#virtual-environment-setup)
3. [Package Installation](#package-installation)
4. [MySQL Connectivity Test](#mysql-connectivity-test)
5. [Environment Configuration](#environment-configuration)
6. [Database Initialization](#database-initialization)
7. [MCP Server Startup](#mcp-server-startup)
8. [FastAPI Startup](#fastapi-startup)
9. [Streamlit Startup](#streamlit-startup)
10. [Health Checks](#health-checks)
11. [Troubleshooting](#troubleshooting)

---

## Prerequisites

Before deployment, ensure the following are available on Bedrock VDI:

- Python 3.12+
- pip (Python package manager)
- MySQL 8.0+ server running and accessible
- Git (for cloning/updating code)
- Anthropic API key

### Verify Python Installation

```bash
python3 --version
pip3 --version
```

Expected output:
```
Python 3.12.x
pip 24.x.x from ...
```

---

## Virtual Environment Setup

### Step 1: Navigate to Project Directory

```bash
cd /path/to/Loan\ Approval\ System
```

### Step 2: Create Virtual Environment

```bash
python3 -m venv venv
```

### Step 3: Activate Virtual Environment

**On Linux/Mac:**
```bash
source venv/bin/activate
```

**On Windows:**
```bash
venv\Scripts\activate
```

### Step 4: Verify Activation

You should see `(venv)` prefix in your terminal prompt.

```bash
which python  # Should point to venv/bin/python
```

---

## Package Installation

### Step 1: Upgrade pip

```bash
pip install --upgrade pip setuptools wheel
```

### Step 2: Install Project Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Verify Installation

```bash
pip list | grep -E "fastapi|streamlit|langchain|anthropic|sqlalchemy"
```

Expected packages:
- fastapi (0.104.1+)
- uvicorn (0.24.0+)
- streamlit (1.28.1+)
- langchain (0.1.5+)
- langgraph (0.0.41+)
- anthropic (0.21.0+)
- sqlalchemy (2.0.23+)
- pydantic (2.5.0+)

---

## MySQL Connectivity Test

### Step 1: Create `.env` File

Copy `.env.template` to `.env` and populate with your environment variables:

```bash
cp .env.template .env
```

Edit `.env` with your Bedrock MySQL credentials:

```env
# MySQL Database Configuration
MYSQL_HOST=your-bedrock-vdi-host
MYSQL_PORT=3306
MYSQL_DATABASE=ApplicantDB
MYSQL_USERNAME=your_username
MYSQL_PASSWORD=your_password

# Anthropic API Configuration
ANTHROPIC_API_KEY=your-anthropic-api-key

# FastAPI Server Configuration
FASTAPI_HOST=0.0.0.0
FASTAPI_PORT=8000
```

### Step 2: Test MySQL Connection

Create a test script `test_mysql.py`:

```python
import os
from dotenv import load_dotenv
import mysql.connector

load_dotenv()

try:
    connection = mysql.connector.connect(
        host=os.getenv("MYSQL_HOST"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
        user=os.getenv("MYSQL_USERNAME"),
        password=os.getenv("MYSQL_PASSWORD"),
    )
    
    if connection.is_connected():
        print("✓ MySQL Connection Successful")
        cursor = connection.cursor()
        cursor.execute("SELECT VERSION()")
        version = cursor.fetchone()
        print(f"✓ MySQL Server Version: {version[0]}")
        cursor.close()
        connection.close()
    else:
        print("✗ MySQL Connection Failed")
except Exception as e:
    print(f"✗ Error: {str(e)}")
```

Run the test:

```bash
python test_mysql.py
```

Expected output:
```
✓ MySQL Connection Successful
✓ MySQL Server Version: 8.0.x
```

### Step 3: Create Databases

```bash
mysql -h your-host -u your_username -p << 'EOF'
CREATE DATABASE IF NOT EXISTS ApplicantDB;
CREATE DATABASE IF NOT EXISTS RiskRulesDB;
