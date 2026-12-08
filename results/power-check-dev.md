# Discriminating-power check (development slice)

Actual local execution, 2026-12-05, printed to the terminal; no receipt was kept for this calculation. Sex as a feature, p from split seed 0, eps 0.004, fairest model 44 flips (disparity 0.000, nominal loss 0.00242), 180 uniform samples (Gibbs seed 1, 2,000 sweeps, burn-in 200, thin 10).

| Re-estimation seed | ratio, fairest | ratio, uniform mean | predictions changed (of 1,000) |
|---|---|---|---|
| 1001 | 1.410 | 1.101 | 59 |
| 1002 | 1.593 | 1.100 | 53 |
| 1003 | 1.046 | 1.047 | 62 |
| 1004 | 1.139 | 1.051 | 49 |
| 1005 | 1.051 | 1.122 | 56 |
| 1006 | 1.161 | 0.851 | 62 |
| 1007 | 1.308 | 0.962 | 53 |
| 1008 | 1.260 | 1.041 | 61 |
| 1009 | 1.272 | 1.159 | 53 |
| 1010 | 0.937 | 0.995 | 54 |

Over 10 seeds: fairest mean 1.218 (SD 0.193), uniform mean 1.043 (SD 0.089), paired difference mean 0.175 (SD 0.190).

Cohort size: with SD 0.19 and t at 16 degrees of freedom (2.12), 17 seeds give a 95% half-width of 2.12 x 0.19 / sqrt(17) = 0.098, the smallest count at or under the 0.10 floor (16 seeds give 0.101). The paper's ordering is resolved on the baseline slice with a wide margin (fairest 0.000 against a uniform 2.5th percentile of 0.082 at eps 0.004), so no design change was needed.
