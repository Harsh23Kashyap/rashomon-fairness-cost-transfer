"""Development-slice baseline: Bayes-optimal, fairest and uniform PPR disparity on German Credit."""
import json
import os
import sys
import time

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PKG)
from src import paths  # noqa: E402  (AMENDMENT-1)

paths.add_toolkit()
from prt.integrity import open_new, sha256_file  # noqa: E402
from src import rashomon as r  # noqa: E402

paths.apply(r)

SEX = "--sex-feature" in sys.argv
OUT = os.path.join(PKG, "results", "baseline-dev-sexfeature" if SEX else "baseline-dev", "summary.json")
EPS = [0.002, 0.004, 0.010]

data = os.path.join(r.CACHE, "german.data")
assert sha256_file(data) == r.GERMAN_SHA256, "german.data hash mismatch"
X, y, g = r.load_german(data, sex_feature=SEX)
p = r.estimate_p(X, y, seed=0)
f = (p > 0.5).astype(int)
out = {
    "sex_feature": SEX, "n": int(len(y)), "n_female": int(g.sum()), "n_male": int((1 - g).sum()),
    "high_risk_rate_female": float(y[g == 1].mean()), "high_risk_rate_male": float(y[g == 0].mean()),
    "cv_accuracy": float((f == y).mean()), "bayes_opt_ppr_disparity": r.ppr_disparity(f, g),
    "gibbs": {"sweeps": 2000, "burn_in": 200, "thin": 10, "seed": 0}, "per_eps": [],
}
for eps in EPS:
    t0 = time.time()
    th = r.fairest_ppr(p, g, eps)
    samples = r.gibbs_uniform(p, eps, sweeps=2000, burn_in=200, thin=10, seed=0)
    d = np.array([r.ppr_disparity(f ^ s, g) for s in samples])
    w = np.abs(2 * p - 1)
    out["per_eps"].append({
        "eps": eps, "optimal_disparity": r.ppr_disparity(f ^ th, g),
        "optimal_loss": float(th @ w / len(w)), "optimal_flips": int(th.sum()),
        "uniform_n": int(len(d)), "uniform_mean": float(d.mean()),
        "uniform_p2_5": float(np.percentile(d, 2.5)), "uniform_p97_5": float(np.percentile(d, 97.5)),
        "uniform_mean_flips": float(samples.sum(1).mean()), "seconds": round(time.time() - t0, 2),
    })
with open_new(OUT, "x") as fh:
    json.dump(out, fh, indent=1)
print(json.dumps(out, indent=1))
