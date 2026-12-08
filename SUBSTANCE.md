# Substance

## What an expert learns

On German Credit at epsilon 0.004, the fairest Rashomon-set model's flips gain weight under a re-estimated p in 17 of 17 seeds, and its cost ratio exceeds uniform samples' by 0.246 (95% interval 0.122 to 0.370), but the interval is too wide to meet the 0.10 precision floor, so whether the accuracy budget is understated stays inconclusive.

## Strongest objection

Re-estimating p by changing only the fold split measures split noise in one logistic model, not uncertainty about the true Bayes-optimal classifier; the reference and the 17 re-estimates share the same data, features and model family, so the true understatement could be larger or smaller. The pipeline also uses sex as a model feature, which the paper does not state, and the cost ratio divides by a nominal loss of only 0.00242, so small absolute changes become large ratios.

## Auditor verdict

Accept. All 15 claims trace to saved records (one count corrected at audit: the validator ran 21 of 21 checks, not 18 of 18). The primary result is stated as inconclusive with its half-width, beside the uniform-sample control, and the strongest objection above is stated on the site and in FINDINGS.md.
