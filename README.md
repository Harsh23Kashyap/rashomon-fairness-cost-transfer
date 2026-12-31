# Accuracy cost of the fairest Rashomon-set model under a re-estimated p

[Study website](https://harsh23kashyap.github.io/rashomon-fairness-cost-transfer/)

An independent reproduction and extension of Dai, Ravishankar, Yuan, Neill and Black, "Be Intentional About Fairness!: Fairness, Size, and Multiplicity in the Rashomon Set" (arXiv 2501.15634v1, EAAMO 2025), on UCI Statlog German Credit (1,000 applicants, 310 of them women).

## The question

The paper's Algorithm 1 finds the model with the lowest positive prediction rate (PPR) disparity inside the largest Rashomon set at a loss budget epsilon, with every model's loss measured against one fixed estimate p of the Bayes-optimal probabilities. We asked: if p is re-estimated, does the fairest model at epsilon 0.004 lose more accuracy than its budget says, compared with models sampled uniformly from the same set?

## The finding, with its control

- Across 17 re-estimates (5-fold split seeds 1 to 17), the fairest model's cost ratio minus the uniform samples' ratio averaged 0.246, 95% interval 0.122 to 0.370.
- The interval's half-width is 0.124, above the 0.10 precision floor set before the run, so the primary result is inconclusive.
- Control: 950 uniform Gibbs samples from the same set. Mean cost ratio 1.276 for the fairest model, 1.030 for the uniform samples (1 means the model costs what it was budgeted to cost).
- The difference was positive in 14 of 17 seeds and negative in 3.
- Mechanism: the fairest model's flipped items gained more weight under re-estimation than the uniform samples' did in 17 of 17 seeds (sealed threshold 13).
- The fairest model flips 44 of 1,000 predictions, has PPR disparity 0.0 and nominal loss 0.00242; its excess loss stayed within epsilon 0.004 in 15 of 17 seeds.

Full write-up: FINDINGS.md. Every number above is in CLAIMS.md and claims.json with its evidence file.

## What was reproduced, extended and built

- Reproduced: no code was released with the paper, so Algorithm 1 (PPR knapsack) and Algorithm 3 (Gibbs sampler) were reimplemented with numpy and scikit-learn in `src/rashomon.py`. With sex as a model feature, 6 of 6 baseline tolerance items passed on a development slice (accuracy 74.4% against the paper's 73.7%; Bayes-optimal disparity 0.121 against about 0.136). Without sex as a feature, 2 of 6 failed. That the paper used sex as a feature is our inference from its numbers. See BASELINE_FIDELITY.md.
- Extended and measured: the re-estimation test above, sealed in PROTOCOL.md before it ran (results/freeze.json).
- Application: `website/` shows the paper's question and method, our reproduction and the extension, with one chart of the 17 paired seeds. You can inspect a seed, compare two seeds and export the comparison as JSON; `website/tools/check_export.py` checks an export.

## How to run

From this folder, with Python 3.13 and uv:

```
cd environment && uv sync --frozen && cd ..
environment/.venv/bin/python -m pytest -q tests
```

The tests and runs read German Credit from `GERMAN_DATA_DIR`, else `../../cache/datasets/uci/144-statlog-german` relative to the package (src/paths.py, AMENDMENT-1.md); environment/README.md gives the download URL and sha256.

- Extension run: `environment/.venv/bin/python scripts/receipt_a1.py results/<new>.receipt.json.gz -- environment/.venv/bin/python scripts/run_extension_a1.py results/<new>` (about 3 s of compute on a laptop CPU).
- Independent validator: `python3 validate/validate_extension.py results/extension-1 "$(mktemp -d)/validation.json"` (a fresh output path, so the saved record stays untouched).
- Clean rerun: run the extension into a new folder and compare its summary.json with results/extension-1/summary.json; results/rerun.json records the two reruns already done.
- Site: `cd website && npm ci && npm run build && npm run check && npm run preview` (preview binds 127.0.0.1).

## Evidence labels

- actual local execution: the baseline, the extension run and every number in it.
- locally frozen: PROTOCOL.md, code and lockfile, sealed before the extension ran.
- separately implemented local validation: 21 of 21 validator checks passed, 7 of 7 planted corruptions rejected.
- clean rerun: two reruns matched the original on 34 of 34 comparisons.
- locally QA checked: the site, 40 of 40 QA checks on the last run.
- unrun: more seeds to reach the 0.10 floor, the full-setting baseline, Adult, Heritage Health, FPR and TPR.
- awaiting deployment: the hosted site.

## Limits

One dataset, one fairness metric (PPR), one epsilon (0.004), one estimator family (L2 logistic regression), and re-estimation only by changing the fold split, which measures split noise in one model rather than uncertainty about the true Bayes-optimal classifier. The ratio divides by a nominal loss of 0.00242, so small absolute changes become large ratios. The validator checks per-seed identities but cannot recompute the ratios, because the runner does not save p, the fairest flip set or the Gibbs samples. The paper scores every model against one fixed estimate; this study measures a different setup and does not contradict any number the paper reports.

## Licenses and credits

Our code is MIT (LICENSE). The paper is CC BY 4.0 (arXiv); German Credit is CC BY 4.0 (UCI). Details in DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

Built by Harsh Kashyap.

An independent study of "Be Intentional About Fairness!: Fairness, Size, and Multiplicity in the Rashomon Set"; not affiliated with or endorsed by its authors.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
