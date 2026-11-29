# Phase 05 Pytest suite

Copy the `tests` folder into the directory that contains your eight backend Python source files. Open that directory in PyCharm and use its terminal (with your project's Python interpreter selected).

Install dependencies:

```sh
python -m pip install pytest pytest-cov
```

Run all tests:

```sh
python -m pytest tests -v
```

Measure statement coverage:

```sh
python -m pytest tests --cov=users_backend --cov=transaction_manager --cov=file_manager --cov=transaction_backend --cov=main --cov=error_logger --cov=models --cov=record_format --cov-report=term-missing
```

Run the four path tests only:

```sh
python -m pytest tests/test_users_backend.py -v -k "test_us_16 or test_us_17 or test_us_18 or test_us_19"
```

All 95 IDs match the supplied Phase05 Test Case Table.pdf. The tests use temporary files and do not change the original backend source. `adjust_credit` path analysis is intraprocedural, with normal finite Decimal inputs and Python short-circuit OR evaluation; the four paths are missing user, negative balance, excessive balance and valid balance. Coverage.py statement coverage is not proof of path coverage.

Verification on the uploaded Phase 04 backend: 95 passed, 266/266 measured statements covered (100%). Results may differ if your local source differs. BE-08 to BE-10 test the existing dispatcher placeholder for sell/buy/refund rather than completed business operations. TM-10 tests listing/ownership changes, not balance transfers. The suite does not certify that every original requirement is implemented; additional specification-based tests would be needed to reveal those known gaps. No backend fixes were made.
