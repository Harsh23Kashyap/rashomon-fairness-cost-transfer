# Baseline fidelity

Sections Reported, Ours and Tolerance were written on 2026-12-05 before any baseline code ran. Verdict was filled after the run.

## Reported

Source: arXiv 2501.15634v1, Figure 1 (left panel, German Credit, PPR disparity against epsilon) and Appendix D. The paper prints no table, so curve values are read off the plot and are approximate.

- Cross-validated accuracy of the logistic Bayes-optimal estimate on German Credit: 73.7% (Appendix D).
- PPR disparity of the Bayes-optimal model: about 0.136.
- Fairest model in the largest Rashomon set (Algorithm 1): disparity 0 by epsilon about 0.004.
- Uniform samples from the set (Algorithm 3): mean about 0.144 at epsilon 0.001, falling to about 0.11 at epsilon 0.02; 2.5 to 97.5 percentile band about 0.075 to 0.15 at epsilon 0.02.
- Ordering: optimal search is far below the whole uniform band at every epsilon above 0.004.
- Group sizes: 690 men, 310 women; high-risk rate 35.2% for women, 27.7% for men.

No outputs, logs or checkpoints were released, so this baseline is a fresh run of our own reimplementation, not a replay.

## Ours

- Data: UCI Statlog German Credit (german.data, sha256 b21f3d81db8071257d5ff1deaeba1fd4303b62712e6fcc9715c7a86202cb5871), not the Kaggle file the paper used. Gender from attribute 9: A92 is female, A91, A93 and A94 are male (A95 does not occur). Outcome 1 = class 2 (bad credit, high risk).
- Features: the Kaggle file's columns derived from UCI: age (binary, at least 25), job (3 levels: A171 and A172 merged as unskilled, A173, A174), housing, savings, checking account, purpose, credit amount (5 quantile bins), duration (5 quantile bins), one-hot. Sex is not a model feature. The paper's exact binning edges are not given.
- p_i: 5-fold cross-validated L2 logistic regression (lbfgs, C = 1, max_iter 2000), folds shuffled with seed 0. The paper does not state these settings.
- Development slice: epsilon in {0.002, 0.004, 0.010}; Gibbs sampler with 2,000 sweeps, burn-in 200, keep every 10th (180 samples per epsilon), seed 0. The paper uses 10,000 sweeps, burn-in 500 and 950 samples.
- PPR only; the linear-model baseline, FPR, TPR, Adult and Health are not run in this stage.

## Tolerance

Fixed before running:

1. Cross-validated accuracy within 2.5 points of 73.7% (71.2% to 76.2%).
2. Bayes-optimal PPR disparity within 0.04 of 0.136 (0.096 to 0.176).
3. Optimal disparity at most 0.005 at epsilon 0.004, or at the latest by epsilon 0.006 (checked at 0.010 on this slice).
4. Uniform mean at epsilon 0.010 between 0.09 and 0.16.
5. Ordering: optimal disparity below the uniform 2.5th percentile at epsilon 0.004 and 0.010.
6. Group counts exactly 690 and 310.

Items 1, 2, 4 and 6 failing on a one-off basis is recorded as a preprocessing discrepancy; item 5 failing means the reproduction does not hold.

## Verdict

Label: actual local execution, development slice only, 2026-12-05. Receipts: results/baseline-dev/receipt.json.gz and results/baseline-dev-sexfeature/receipt.json.gz; outputs in the summary.json beside each.

Run 1, as specified above (sex not a feature):

| Item | Tolerance | Ours | Pass |
|---|---|---|---|
| 1 CV accuracy | 71.2% to 76.2% | 73.5% | yes |
| 2 Bayes-optimal disparity | 0.096 to 0.176 | 0.026 | no |
| 3 Optimal disparity at eps 0.004 | at most 0.005 | 0.00005 | yes |
| 4 Uniform mean at eps 0.010 | 0.09 to 0.16 | 0.024 | no |
| 5 Optimal below uniform 2.5th pct at 0.004 and 0.010 | below | 0.00005 vs 0.0031 and 0.0016 | yes |
| 6 Group counts | 690 and 310 | 690 and 310 | yes |

Items 2 and 4 failed: without sex as an input the logistic model is nearly gender neutral in its predictions (disparity 0.026 against 0.075 in the labels), so there is little disparity to remove and the effect the paper reports cannot show.

Discrepancy decision: the Kaggle German file the paper used has a Sex column, and the paper's Bayes-optimal disparity (about 0.136) is larger than the label disparity, which a model without sex would rarely produce. We reran once with sex added as one binary feature, every other setting unchanged, tolerances unchanged:

| Item | Tolerance | Ours, sex as feature | Pass |
|---|---|---|---|
| 1 CV accuracy | 71.2% to 76.2% | 74.4% | yes |
| 2 Bayes-optimal disparity | 0.096 to 0.176 | 0.121 | yes |
| 3 Optimal disparity at eps 0.004 | at most 0.005 | 0.000 | yes |
| 4 Uniform mean at eps 0.010 | 0.09 to 0.16 | 0.098 (band 0.071 to 0.130, 180 samples) | yes |
| 5 Optimal below uniform 2.5th pct | below | 0.000 vs 0.082 and 0.071 | yes |
| 6 Group counts | 690 and 310 | 690 and 310 | yes |

Verdict: within tolerance on all six items with sex as a model feature; this variant is the pipeline carried forward. That the paper included sex as a feature is our inference from the numbers, not something the paper states.

After this run, the tie-break in fairest_ppr was changed so that among zero-disparity flip sets the cheapest one is chosen. Disparities above are unaffected; the number of flips at eps 0.010 in the sex-feature run (82) came from the old tie-break and is 44 with the new one, the same set as at eps 0.004.
