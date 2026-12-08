# Protocol: cost transfer of the fairest Rashomon-set model under re-estimation

## Status at registration

UNRUN; locally frozen on 2026-12-05 by results/freeze.json. Only the baseline and development-slice calculations listed in results/exposure-ledger.md have been run.

## Question

On German Credit, when the fairest PPR model in the largest Rashomon set at epsilon 0.004 is scored against an equally valid re-estimate of the Bayes-optimal probabilities, is its excess accuracy loss, relative to its nominal loss, larger than that of uniformly sampled members of the same set?

## Hypothesis

Algorithm 1 selects the flips with the smallest estimated weight |2 p_i - 1|, so their weights regress upward under an independent estimate, and the fairest model's cost ratio exceeds the uniform samples' ratio. Expected direction: positive paired difference.

## Data

UCI Statlog German Credit, german.data sha256 b21f3d81db8071257d5ff1deaeba1fd4303b62712e6fcc9715c7a86202cb5871, N = 1,000 (310 women). Features as in BASELINE_FIDELITY.md, with sex as one binary feature (the baseline variant that met tolerance). Outcome: bad credit.

## Evaluation cohort

The independent unit is a re-estimation of p by 5-fold stratified cross-validated logistic regression with a different fold-shuffle seed. Evaluation cohort: split seeds 1 to 17 (17 units), fixed now. Development slice used before the seal: split seeds 1001 to 1010 and Gibbs seeds 0 and 1. The reference fit uses split seed 0.

## Methods

1. p0 from split seed 0; f0 = 1{p0 > 0.5}, w0 = |2 p0 - 1|.
2. Fairest model theta* = Algorithm 1 at epsilon 0.004 (ties in disparity go to the cheaper set).
3. Uniform control: Algorithm 3 at epsilon 0.004, 10,000 sweeps, burn-in 500, keep every 10th, Gibbs seed 2 (950 samples), the paper's settings.
4. For each evaluation seed s: p_s, f_s, w_s. For a model theta, ratio_s(theta) = [L(f0 XOR theta; f_s, w_s) minus L(f0; f_s, w_s)] / L(f0 XOR theta; f0, w0), with L the weighted disagreement loss divided by N.
5. Mechanism check per seed: mean of (w_s minus w0) over flipped items, for theta* and averaged over uniform samples.

Code: src/rashomon.py, scripts/run_extension.py; tests in tests/test_rashomon.py.

## Control

Uniform samples from the same set at the same epsilon, built from the same p0: equally informed about the set and its budget, without the low-weight selection. This is the paper's own comparison model.

## Primary endpoint

Mean over the 17 seeds of delta_s = ratio_s(theta*) minus mean over uniform samples of ratio_s(u). Numerical target for "useful": mean delta above 0 with the 95% interval excluding 0. Development slice estimate: 0.175.

## Analysis plan

- Unit: split seed (17), paired within seed; no further clustering.
- Interval: mean delta plus or minus t(0.975, 16) = 2.12 times SD / sqrt(17).
- Precision floor: half-width at most 0.10. With the development SD of 0.19 this needs 17 seeds (results/power-check-dev.md). Minimum detectable effect at 80% power, two-sided 5%: about (1.96 + 0.84) x 0.19 / sqrt(17) = 0.13.
- Discordant-pair floor: a sign-test reading (seeds with delta above 0 against below 0) is reported only if at least 10 of the 17 seeds have delta different from 0 by more than 1e-9; otherwise only the t interval is reported.
- Tie: whole interval inside [-0.10, 0.10].
- Reverse: interval entirely below 0.
- Inconclusive: any other interval, or half-width above 0.10 in the run.
- Mechanism supported: mech_opt above mech_unif in at least 13 of 17 seeds (one-sided sign test p below 0.025).
- Seeds: fixed in the runner; nothing else is random.

## Secondary measures

- Seeds (of 17) where theta*'s excess loss stays within epsilon 0.004.
- Bayes-optimal PPR disparity under each re-estimate, and predictions changed against f0.
- Mean ratios for theta* and for uniform samples separately.

## Costs

Expected under one minute of CPU on this laptop (preflight in FEASIBILITY.md); the runner is still launched through prt heavy.

## Rerun tolerance

The run is deterministic given the seeds and pinned environment. A clean rerun must reproduce mean delta within 1e-9 and every per-seed row exactly; any larger difference is a failed rerun to investigate.

## Failure handling

If the seal check fails or the output directory exists, the runner stops without writing. A crash or wrong result is kept with its log; a correction goes in AMENDMENT-1.md and a new output directory. The primary endpoint and cohort are not changed after the seal.

## Validation scope

One dataset (German Credit), one metric (PPR), one epsilon (0.004), one estimator family (L2 logistic regression) and re-estimation only by fold split. A result says nothing about Adult, Health, FPR or TPR, other epsilons, or re-estimation by a different model class.

## Unrun

- The sealed extension: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/receipt.py ./results/extension-1.receipt.json.gz -- ./environment/.venv/bin/python ./scripts/run_extension.py ./results/extension-1`
- Baseline at full Gibbs settings and the paper's linear-model baseline.
- Adult, Health, FPR and TPR.
