# AMENDMENT-1: data and toolkit locations without laptop paths

Date: 2026-12-05. Status: engineering amendment. No research setting changes.

## Problem
The final verification found that the Codex steps for the unit tests, the validator and the fresh rerun read german.data and the toolkit from absolute paths on the office laptop:

- src/rashomon.py: `CACHE` (sealed)
- scripts/run_extension.py: toolkit `sys.path` entry (sealed)
- scripts/receipt.py: toolkit `sys.path` entry (sealed)
- validate/validate_extension.py: `DATA` (not sealed)
- scripts/baseline_dev.py: data through `r.CACHE` (not sealed)

On any other machine those steps fail.

## Change
The three sealed files in results/freeze.json are not edited, and the original seal still passes. New files resolve both locations from environment variables, with a package-relative default:

- `GERMAN_DATA_DIR`: folder that holds german.data. Default `../../cache/datasets/uci/144-statlog-german` from the package folder.
- `PRT_TOOLKIT`: toolkit folder. Default `../../toolkit` from the package folder.

Files added or changed:

- src/paths.py (new): resolves both locations; `apply()` sets `CACHE` and the default path argument of `load_german` in the sealed module. No other attribute of src/rashomon.py is touched.
- scripts/run_extension_a1.py (new): loads the toolkit from `PRT_TOOLKIT`, applies src/paths.py, then calls `main()` of the sealed scripts/run_extension.py unchanged. The sealed runner still checks results/freeze.json and still refuses an existing output folder. It loads the toolkit before the sealed file runs, so the sealed absolute `sys.path` entry is never used for the import.
- scripts/receipt_a1.py (new): copy of scripts/receipt.py with the toolkit found through src/paths.py.
- tests/conftest.py (new): applies src/paths.py before the sealed tests import src/rashomon.py.
- validate/validate_extension.py: `DATA` now comes from `GERMAN_DATA_DIR` or the package-relative default. Checks and thresholds are unchanged.
- scripts/baseline_dev.py: uses src/paths.py for the toolkit and data. Its saved outputs in results/baseline-dev*/ are not rerun or changed.

The four new files are sealed in results/freeze-amendment-1.json.

## What does not change
The question, cohort, seeds (1 to 17), epsilon 0.004, Gibbs settings, primary endpoint, analysis plan, precision floor and every saved result. results/extension-1, results/rerun-1, results/rerun-2 and their records are not edited. The primary result stays INCONCLUSIVE.

## Checks run for this amendment
From a copy of the package at `<tmp>/packages/rashomon-fairness-cost-transfer` beside a copy of the toolkit at `<tmp>/toolkit`, with `GERMAN_DATA_DIR` set to the downloaded data folder:

- The toolkit import resolved to the copied toolkit, not the laptop path.
- Unit tests: 8 passed.
- Validator on results/extension-1 into a temporary file: exit 0, no failed checks, no unrejected corruptions, primary endpoint 0.24614743805563896, verdict INCONCLUSIVE.
- Fresh run through scripts/run_extension_a1.py: see the stage log in CONTINUATION.md for the outcome (summary.json sha256 compared with results/extension-1/summary.json).
