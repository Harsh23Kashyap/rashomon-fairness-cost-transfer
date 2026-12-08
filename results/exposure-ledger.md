# Exposure ledger

The data are one fixed set of 1,000 German Credit rows used by every run. What separates development from evaluation is the random seed of the 5-fold split used to re-estimate p (the independent unit of the extension).

| Date | What was computed | Seeds used | Purpose |
|---|---|---|---|
| 2026-12-05 | Baseline, p from split seed 0, Gibbs seed 0, eps 0.002, 0.004, 0.010, with and without sex feature | split seed 0 | baseline fidelity |
| 2026-12-05 | Transfer ratio for fairest and uniform models at eps 0.004, Gibbs seed 1 (2,000 sweeps) | re-estimation seeds 1001 to 1010 | discriminating-power check |

Evaluation seeds 1 to 17 and Gibbs seed 2 have not been used by any computation before the seal.
