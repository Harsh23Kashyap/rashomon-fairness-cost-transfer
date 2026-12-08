# Claims

Every sentence and number meant for the site or the email. Machine copy with evidence pointers: claims.json.

| ID | Claim | Label | Evidence |
|---|---|---|---|
| C1 | Across 17 re-estimates, the fairest model's cost ratio minus the uniform samples' ratio averaged 0.246, 95% interval 0.122 to 0.370. | actual local execution | results/extension-1/summary.json (mean_delta, delta_ci95); results/extension-validation.json (recomputed) |
| C2 | The interval's half-width is 0.124, above the 0.10 precision floor set before the run, so the primary result is inconclusive. | separately implemented local validation | results/extension-validation.json; PROTOCOL.md Analysis plan |
| C3 | The difference was positive in 14 of 17 seeds and negative in 3. | actual local execution | results/extension-1/summary.json rows |
| C4 | A two-sided binomial p of about 0.013 was computed by hand from these counts, not by the runner. | authored diagnostic | counts in results/extension-1/summary.json rows |
| C5 | Mean cost ratio: 1.276 for the fairest model, 1.030 for 950 uniform samples from the same set. | actual local execution | results/extension-1/summary.json (mean_ratio_opt, mean_ratio_unif) |
| C6 | The fairest model's flipped items gained more weight under re-estimation than the uniform samples' did in 17 of 17 seeds (threshold 13). | actual local execution | results/extension-1/summary.json (mech_seeds_opt_gt_unif) |
| C7 | The fairest model flips 44 of 1,000 predictions, has PPR disparity 0.0 and nominal loss 0.00242 at epsilon 0.004. | actual local execution | results/extension-1/summary.json (fairest_*) |
| C8 | Its excess loss stayed within epsilon 0.004 in 15 of 17 seeds. | actual local execution | results/extension-1/summary.json (opt_within_eps_seeds) |
| C9 | Changing only the cross-validation split changed 40 to 67 of 1,000 Bayes-optimal predictions. | actual local execution | results/extension-1/summary.json rows (f_disagree) |
| C10 | With sex as a model feature, the reimplementation met 6 of 6 baseline tolerance items: accuracy 74.4% (paper 73.7%), Bayes-optimal disparity 0.121 (paper about 0.136). | actual local execution | results/baseline-dev-sexfeature/summary.json; BASELINE_FIDELITY.md |
| C11 | Without sex as a feature, 2 of 6 items failed (Bayes-optimal disparity 0.026). | actual local execution | results/baseline-dev/summary.json; BASELINE_FIDELITY.md |
| C12 | An independent validator passed 21 of 21 checks and rejected 7 of 7 planted corruptions. | separately implemented local validation | results/extension-validation.json |
| C13 | Two clean reruns matched the original run on 34 of 34 comparisons. | clean rerun | results/rerun.json |
| C14 | German Credit has 1,000 applicants, 310 of them women. | actual local execution | results/baseline-dev-sexfeature/summary.json (n, n_female) |
| C15 | Reaching the 0.10 precision floor needs more seeds under a protocol amendment; that run, Adult, Heritage Health, FPR and TPR are unrun. | unrun | PROTOCOL.md Unrun |

Wording rule: C1 is never shown without C2. The result does not contradict the paper; it measures a setup the paper does not use (scoring under a second estimate of p).
