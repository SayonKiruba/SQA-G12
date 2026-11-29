# Phase 05 - Test Execution Guide

## 1. Navigate to Phase05

Open the terminal in PyCharm. From the repository root, run:

```bash
cd Phase05
```

## 2. Install Dependencies

Install Pytest and the coverage plugin:

```bash
python -m pip install pytest pytest-cov
```

## 3. Execute All Test Cases

```bash
python -m pytest -v
```

## 4. Run All Tests with Statement Coverage (Recommended)

```bash
python -m pytest --cov=Backend --cov-report=term-missing -v
```

This command displays the individual test results, statement coverage percentages, and any uncovered lines of code. It also executes all tests, so Step 3 can be skipped if this command is used.

## 5. Execute the Path Coverage Tests Separately

The selected method for full path coverage is `UserStore.adjust_credit()`. Run test cases US-16 through US-19:

```bash
python -m pytest tests/test_users_backend.py -k "us_16 or us_17 or us_18 or us_19" -v
```

## 6. Generate a Visual Coverage Report (Optional)

```bash
python -m pytest --cov=Backend --cov-report=html -v
```

Open `htmlcov/index.html` in a web browser to view the coverage report.

---

## Quick Execution Commands

```bash
cd Phase05
python -m pip install pytest pytest-cov
python -m pytest --cov=Backend --cov-report=term-missing -v
```
