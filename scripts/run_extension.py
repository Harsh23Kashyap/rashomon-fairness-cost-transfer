"""Sealed extension run: does the fairest model's accuracy cost survive re-estimating p?

Usage: run_extension.py <out_dir>. Refuses to start if the seal is broken or out_dir exists.
"""
import json
import os
import sys
import time

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PKG)
sys.path.insert(0, "../../toolkit")
from prt.integrity import append_progress, check_seal, open_new, sha256_file  # noqa: E402
from src import rashomon as r  # noqa: E402

EPS = 0.004
BASE_SEED = 0
GIBBS = {"sweeps": 10000, "burn_in": 500, "thin": 10, "seed": 2}
EVAL_SEEDS = list(range(1, 18))


def main(out_dir):
    problems = check_seal(PKG)
    if problems:
        sys.exit(f"seal check failed: {problems}")
    if os.path.exists(out_dir):
        sys.exit(f"refusing to overwrite {out_dir}")
    os.makedirs(out_dir)
    progress = os.path.join(out_dir, "progress.jsonl")
    data = os.path.join(r.CACHE, "german.data")
    if sha256_file(data) != r.GERMAN_SHA256:
        sys.exit("german.data hash mismatch")
    X, y, g = r.load_german(data, sex_feature=True)
    p0 = r.estimate_p(X, y, BASE_SEED)
    f0, w0 = (p0 > 0.5).astype(int), np.abs(2 * p0 - 1)
    theta = r.fairest_ppr(p0, g, EPS)
    t0 = time.time()
    U = r.gibbs_uniform(p0, EPS, **GIBBS)
    append_progress(progress, {"step": "gibbs", "samples": int(len(U)), "seconds": round(time.time() - t0, 2)})
    rows = []
    for s in EVAL_SEEDS:
        ps = r.estimate_p(X, y, s)
        ws = np.abs(2 * ps - 1)
        ro = r.transfer_ratio(theta, p0, ps)
        ru_all = np.array([r.transfer_ratio(u, p0, ps) for u in U])
        ru = float(np.nanmean(ru_all))
        opt_idx = theta == 1
        mech_opt = float(np.mean(ws[opt_idx] - w0[opt_idx]))
        mech_unif = float(np.mean([np.mean(ws[u == 1] - w0[u == 1]) for u in U if u.sum() > 0]))
        fs = (ps > 0.5).astype(int)
        excess_opt = r.loss(f0 ^ theta, fs, ws) - r.loss(f0, fs, ws)
        row = {
            "seed": s, "ratio_opt": ro, "ratio_unif": ru, "delta": ro - ru,
            "mech_opt_dw": mech_opt, "mech_unif_dw": mech_unif,
            "opt_excess_within_eps": bool(excess_opt <= EPS),
            "bayes_opt_s_disparity": r.ppr_disparity(fs, g), "f_disagree": int(np.sum(fs != f0)),
        }
        rows.append(row)
        append_progress(progress, row)
    d = np.array([x["delta"] for x in rows])
    half = 2.12 * d.std(ddof=1) / np.sqrt(len(d))
    summary = {
        "eps": EPS, "base_seed": BASE_SEED, "gibbs": GIBBS, "eval_seeds": EVAL_SEEDS,
        "fairest_flips": int(theta.sum()), "fairest_disparity": r.ppr_disparity(f0 ^ theta, g),
        "fairest_nominal_loss": float(theta @ w0 / len(w0)), "bayes_opt_disparity": r.ppr_disparity(f0, g),
        "mean_ratio_opt": float(np.mean([x["ratio_opt"] for x in rows])),
        "mean_ratio_unif": float(np.mean([x["ratio_unif"] for x in rows])),
        "mean_delta": float(d.mean()), "delta_ci95": [float(d.mean() - half), float(d.mean() + half)],
        "mech_seeds_opt_gt_unif": int(sum(x["mech_opt_dw"] > x["mech_unif_dw"] for x in rows)),
        "opt_within_eps_seeds": int(sum(x["opt_excess_within_eps"] for x in rows)),
        "rows": rows,
    }
    with open_new(os.path.join(out_dir, "summary.json"), "x") as fh:
        json.dump(summary, fh, indent=1)
    print(json.dumps({k: v for k, v in summary.items() if k != "rows"}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
