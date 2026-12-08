# tests

`test_rashomon.py`: 8 tests for src/rashomon.py: the fairest model against brute force within the budget, Gibbs samples staying in the set, a transfer ratio of 1 without re-estimation noise, German Credit counts, and the runner refusing an existing output folder. tests/conftest.py (AMENDMENT-1.md) points the sealed module at `GERMAN_DATA_DIR`, else `../../cache/datasets/uci/144-statlog-german` relative to the package.

Run: `environment/.venv/bin/python -m pytest -q tests` from the package folder (8 passed, about 13 s here).
