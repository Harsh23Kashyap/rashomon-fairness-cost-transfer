# Gap

## Demonstrated

Dai, Ravishankar, Yuan, Neill and Black (arXiv 2501.15634v1) define the largest possible Rashomon set as every flip vector theta whose weighted accuracy loss against an estimated Bayes-optimal classifier is at most epsilon, with weights |2 p_i - 1| from 5-fold cross-validated logistic regression. On German Credit (N = 1,000), Adult (N = 46,443) and Heritage Health (N = 184,308) they show that an intentional knapsack search (Algorithm 1) drives PPR disparity to 0 by epsilon about 0.004 on German and Health, while models drawn uniformly from the same set (Algorithm 3, 950 Gibbs samples per epsilon) keep most of the disparity. Everything is measured against one fixed estimate of p; the set and its fairest member are defined by that estimate.

## Reproducible here

German Credit, PPR, Algorithms 1 and 3, reimplemented with numpy and scikit-learn (no code was released). On a development slice our pipeline matches the reported accuracy (74.4% against 73.7%), Bayes-optimal disparity (0.121 against about 0.136) and ordering once sex is a model feature; see BASELINE_FIDELITY.md. Adult and Health are not run in this package.

## Weakness

The fairest model is built from the lowest-weight items, those with p_i closest to 0.5, because they are the cheapest flips. Those are also the items whose estimate is least stable: on our development slice, changing only the random 5-fold split changes 49 to 62 of 1,000 Bayes-optimal predictions (10 of 10 split seeds). If the cheap flips are cheap partly by estimation noise, the stated accuracy cost epsilon understates what the fair model costs against any other equally valid estimate. The paper treats p as fixed and does not measure this.

## Prior work

The paper itself names dependence on the estimated Bayes-optimal model as a limitation (Section 4.4) and reports results with XGBoost estimates of p in place of logistic ones (Appendix F, skimmed only); in what we read it does not take the fairest model found under one estimate and score its cost under another. The selection effect is the winner's curse familiar from selecting on noisy estimates. Not searched further at quick depth (see IDEAS.md).

## Outcomes

- Useful: the fairest model's cost ratio under re-estimation is above that of uniform samples from the same set, with the 95% interval of the difference excluding 0, so the intentional search's accuracy cost is understated by a measurable factor.
- Tie: the two ratios agree within 0.10, so re-estimation noise hits the intentional search no harder than a random member of the set.
- Failure: the ratio difference is negative beyond the margin, or the run does not complete under the sealed protocol.
