# Ideas

## Candidates

1. Cost transfer under re-estimation: take the fairest PPR model found with p from one 5-fold split and measure its excess accuracy loss against p from other splits, compared with uniform samples from the same set. Cheap (seconds per split) and tied to how Algorithm 1 picks items.
2. Disparity transfer under re-estimation: does the Bayes-optimal disparity, and so the size of the gap the paper reports, move across split seeds? Cheap, but descriptive rather than mechanism-linked.
3. Reachability by a linear class: how close the best L2 logistic model in the set gets to the fairest flip vector (the paper's linear baseline, extended with a fairness-penalised fit). Larger; needs a constrained fit per epsilon.
4. Adult at full scale with a vectorised Gibbs sweep, testing whether the slow fall of optimal disparity with epsilon holds under our preprocessing. Mainly a reproduction, not a new question.

## Novelty check

Not searched (quick depth). The closest work met in the reading is the paper's own Appendix F, which reports results with XGBoost estimates of p (skimmed only); as far as we read, it does not score one estimate's fairest model under another estimate.

## Chosen hypothesis

Candidate 1. Mechanism: Algorithm 1 flips the items with the smallest |2 p_i - 1|; items selected for small estimated weight tend to have larger weight under an independent estimate (selection on noise), while uniform samples flip items without regard to weight. Prediction: at epsilon 0.004 on German Credit, the excess loss of the fairest model against a re-estimated reference, divided by its nominal loss, exceeds the same ratio for uniform samples, and the flipped items' mean weight change is larger for the fairest model than for uniform samples in most split seeds.

Outcomes that can be told apart: difference above 0 with the 95% interval excluding 0 (understated cost, mechanism supported if the weight-change check agrees); interval inside plus or minus 0.10 (tie); interval below 0 (reverse); otherwise inconclusive.
