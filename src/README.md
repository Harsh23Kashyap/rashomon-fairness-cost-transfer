# src

`rashomon.py`: the reimplementation of the paper's Algorithm 1 (fairest model by PPR knapsack) and Algorithm 3 (uniform Gibbs sampler over the Rashomon set), plus German Credit loading and the 5-fold logistic estimate of p. It reads german.data from the folder named by CACHE; environment/README.md gives the download and sha256. This file is sealed in results/freeze.json, so edits need a protocol amendment.

`paths.py` (AMENDMENT-1.md): resolves the data folder (`GERMAN_DATA_DIR`) and toolkit folder (`PRT_TOOLKIT`), with package-relative defaults, and points rashomon.py's CACHE and load_german default at that data folder without editing the sealed file.

Tests: `environment/.venv/bin/python -m pytest -q tests` from the package folder.
