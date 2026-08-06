# Text Analysis Backend - Project Verification Guide

## 1. Activate Virtual Environment

``` powershell
.\venv\Scripts\Activate.ps1
```

or

``` powershell
venv\Scripts\activate
```

------------------------------------------------------------------------

## 2. Install Dependencies

``` bash
pip install -r requirements.txt
```

------------------------------------------------------------------------

## 3. Verify Python Syntax

``` bash
python -m compileall app
```

Expected: No syntax errors.

------------------------------------------------------------------------

## 4. Format Code

``` bash
black .
```

------------------------------------------------------------------------

## 5. Sort Imports

``` bash
isort .
```

------------------------------------------------------------------------

## 6. Run Flake8

``` bash
flake8 app tests
```

Expected: No output.

------------------------------------------------------------------------

## 7. Run All Tests

``` bash
pytest -v
```

------------------------------------------------------------------------

## 8. Run Coverage (Optional)

``` bash
pytest --cov=app --cov-report=term-missing
```

------------------------------------------------------------------------

## 9. Start FastAPI

``` bash
uvicorn app.main:app --reload
```

Open:

-   http://127.0.0.1:8000/docs
-   http://127.0.0.1:8000/health
-   http://127.0.0.1:8000/ready
-   http://127.0.0.1:8000/metrics

------------------------------------------------------------------------

## 10. Create Batch

Headers

``` text
X-Tenant-ID: tenant-001
Idempotency-Key: key-001
```

Body

``` json
{
  "texts": [
    "Hello World",
    "FastAPI"
  ]
}
```

------------------------------------------------------------------------

## 11. Get Batch

``` text
GET /batches/{batch_id}
```

------------------------------------------------------------------------

## 12. Verify Database (SQLite)

``` sql
.tables
SELECT * FROM batches;
SELECT * FROM batch_items;
SELECT * FROM idempotency;
.exit
```

------------------------------------------------------------------------

## 13. Useful Commands

Run Server

``` bash
uvicorn app.main:app --reload
```

Run All Tests

``` bash
pytest -v
```

Run API Tests

``` bash
pytest tests/test_batch_api.py
```

Run Repository Tests

``` bash
pytest tests/test_batch_repository.py
```

Run Service Tests

``` bash
pytest tests/test_batch_service.py
```

Coverage

``` bash
pytest --cov=app --cov-report=term-missing
```

Freeze Requirements

``` bash
pip freeze > requirements.txt
```

------------------------------------------------------------------------

## Verification Checklist

-   [ ] Virtual environment activated
-   [ ] Dependencies installed
-   [ ] Python compilation passed
-   [ ] Black passed
-   [ ] isort passed
-   [ ] Flake8 passed
-   [ ] All tests passed
-   [ ] FastAPI server started
-   [ ] Swagger working
-   [ ] Health endpoint working
-   [ ] Ready endpoint working
-   [ ] Metrics endpoint working
-   [ ] Create Batch working
-   [ ] Get Batch working
-   [ ] Database verified
-   [ ] Logs verified

------------------------------------------------------------------------

## Project Ready Criteria

The project is ready when:

-   All tests pass
-   No Flake8 errors
-   Black and isort succeed
-   FastAPI starts successfully
-   All APIs work
-   Database operations succeed
-   No unexpected log errors
