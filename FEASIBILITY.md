# Feasibility

Checked 2026-12-05 on the package laptop (Apple silicon, CPU only).

## Tools

- uv 0.11.31 (Homebrew), CPython 3.13.14 selected by uv.
- numpy 2.3.5, scikit-learn 1.7.2, scipy 1.16.3, pytest 8.4.2; full resolution in environment/uv.lock (13 packages).
- Install commands used: `cd environment && uv lock && uv sync`.

## Inputs

| Input | Source | sha256 |
|---|---|---|
| statlog+german+credit+data.zip | https://archive.ics.uci.edu/static/public/144/statlog+german+credit+data.zip | e12d9d5def6845c0622634a1cd2ab87fa470668c4298f1ec52a4e403376a435b |
| german.data (from the zip) | same | b21f3d81db8071257d5ff1deaeba1fd4303b62712e6fcc9715c7a86202cb5871 |

Stored in the shared cache at cache/datasets/uci/144-statlog-german (30 KB). The runner checks the german.data hash before use.

## Preflight

- `environment/.venv/bin/python -m pytest -q tests`: 8 passed in 4.75 s (actual local execution).
- Timing: 5-fold logistic estimate 0.03 s; 100 Gibbs sweeps at N = 1,000 take 0.02 s, so the sealed run (10,000 sweeps plus 17 re-estimates) is expected well under one minute.
- Baseline development slice: 3.3 s wall clock per variant.

## Not feasible here

Heritage Health (needs competition data and its feature script). Adult is feasible but out of this time box.
