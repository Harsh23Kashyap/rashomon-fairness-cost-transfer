# Findings: does the fairest Rashomon-set model cost more than its budget says?

Paper: Dai, Ravishankar, Yuan, Neill and Black, "Be Intentional About Fairness!" (arXiv 2501.15634v1, EAAMO 2025). Data: UCI Statlog German Credit, N = 1,000 (310 women). Metric: positive prediction rate (PPR) disparity between women and men. Epsilon 0.004.

## Primary result: inconclusive

We took the fairest model that Algorithm 1 finds in the largest Rashomon set at epsilon 0.004 and scored its accuracy cost against 17 re-estimates of the Bayes-optimal probabilities, each from a different 5-fold split seed (1 to 17). For each seed we divided the model's excess loss under the re-estimate by its nominal loss, then subtracted the same ratio averaged over 950 uniform Gibbs samples from the same set.

- Mean paired difference over 17 of 17 seeds: 0.246, 95% interval 0.122 to 0.370.
- The interval excludes 0, but its half-width is 0.124, above the 0.10 precision floor fixed before the run. Under the sealed analysis plan that makes the primary result inconclusive. The development slice (10 seeds) gave an SD of 0.19; the run's spread was larger, so 17 seeds were too few.
- Sign reading (allowed because 17 of 17 seeds have a nonzero difference): 14 of 17 seeds positive, 3 negative. A two-sided binomial p of about 0.013 was computed by hand from these counts, not by the runner.

Label: actual local execution, separately implemented local validation, clean rerun.

## The control beside it

The control is the paper's own comparison: models sampled uniformly from the same set at the same epsilon, built from the same reference estimate. Mean cost ratio across 17 seeds: 1.276 for the fairest model, 1.030 for the uniform samples. A ratio of 1 means the model costs under the re-estimate what it was budgeted to cost.

## Mechanism

The hypothesis was that Algorithm 1 picks the flips with the smallest estimated weight |2p - 1|, and those weights move up under a fresh estimate. The mean weight change over flipped items was higher for the fairest model than for the uniform samples in 17 of 17 seeds (sealed threshold 13 of 17). Mechanism supported.

## Secondary measures

- The fairest model flips 44 of 1,000 predictions, has PPR disparity 0.0 and nominal loss 0.00242.
- Its excess loss under the re-estimate stayed within epsilon 0.004 in 15 of 17 seeds; it went over at seeds 5 and 8.
- Changing only the cross-validation split changed 40 to 67 of 1,000 Bayes-optimal predictions across the 17 seeds.

## Baseline fidelity

No code was released with the paper, so Algorithms 1 and 3 were reimplemented with numpy and scikit-learn. On a development slice (2,000 Gibbs sweeps, not the paper's 10,000), with sex as one model feature, all 6 of 6 tolerance items passed: cross-validated accuracy 74.4% (paper 73.7%), Bayes-optimal disparity 0.121 (paper about 0.136), optimal disparity 0.000 at epsilon 0.004, uniform mean disparity 0.098 at epsilon 0.010. Without sex as a feature 2 of 6 items failed (Bayes-optimal disparity 0.026). That the paper used sex as a feature is our inference from its numbers; the paper does not say so.

## What failed

- The precision target: half-width 0.124 against a 0.10 floor.
- The first baseline variant, without sex as a feature, missed 2 of 6 tolerance items and was replaced by the sex-feature variant before the protocol was sealed.

## Checks

- An independent validator (standard library only, does not import the producer code) passed 21 of 21 checks and rejected 7 of 7 planted corruptions.
- Two clean reruns matched the original run on 34 of 34 comparisons, every per-seed row exact.
- Not checked: the runner does not save the probability estimates, the fairest flip set or the Gibbs samples, so per-seed ratios were checked for internal identities only, not recomputed from the data.

## Limits

One dataset, one fairness metric (PPR), one epsilon (0.004), one estimator family (L2 logistic regression), and re-estimation only by changing the fold split. The result says nothing about Adult, Heritage Health, FPR or TPR, other epsilons, or re-estimation with a different model class. This is a difference in setup from the paper, which scores every model against one fixed estimate; it does not contradict any number the paper reports.

## Unrun

- More evaluation seeds to reach the 0.10 precision floor. This needs a protocol amendment and a new output directory; no command exists yet.
- The baseline at the paper's full Gibbs settings, and the paper's linear-model baseline.
- Adult, Heritage Health, FPR and TPR.
